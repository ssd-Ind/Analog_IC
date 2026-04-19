#!/bin/bash

############################################
# Advanced Duplicate Cleaner v2.0
############################################

set -euo pipefail

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color
BOLD='\033[1m'

HOME_DIR="$HOME"
CONFIG_FILE="$HOME/.dup_cleaner.conf"

############################################
# Functions
############################################

print_header() {
    clear
    echo -e "${CYAN}╔════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║${NC}    ${BOLD}Advanced Duplicate Cleaner v2.0${NC}      ${CYAN}║${NC}"
    echo -e "${CYAN}╔════════════════════════════════════════════╗${NC}"
    echo
}

print_menu() {
    echo -e "${YELLOW}Main Menu:${NC}"
    echo -e "  ${GREEN}1)${NC} Quick scan (current duplicates)"
    echo -e "  ${GREEN}2)${NC} Advanced scan (with filters)"
    echo -e "  ${GREEN}3)${NC} Resume previous scan"
    echo -e "  ${GREEN}4)${NC} View statistics"
    echo -e "  ${GREEN}5)${NC} Settings"
    echo -e "  ${GREEN}0)${NC} Exit"
    echo
}

select_directory() {
    echo -e "${YELLOW}Select a folder:${NC}"
    echo
    
    local dirs=()
    local i=1
    
    for d in "$HOME_DIR"/*/ ; do
        if [ -d "$d" ]; then
            name=$(basename "$d")
            echo -e "  ${GREEN}$i)${NC} $name"
            dirs[$i]="$d"
            ((i++))
        fi
    done
    
    echo
    echo -e "  ${GREEN}M)${NC} Enter full path manually"
    echo -e "  ${GREEN}C)${NC} Current directory ($(pwd))"
    echo -e "  ${GREEN}B)${NC} Back to menu"
    echo
    
    read -p "Choose option: " choice
    
    case "$choice" in
        [Mm])
            read -p "Enter full directory path: " TARGET_DIR
            ;;
        [Cc])
            TARGET_DIR="$(pwd)"
            ;;
        [Bb])
            return 1
            ;;
        *)
            TARGET_DIR="${dirs[$choice]:-}"
            ;;
    esac
    
    if [ ! -d "$TARGET_DIR" ]; then
        echo -e "${RED}Invalid directory.${NC}"
        sleep 2
        return 1
    fi
    
    return 0
}

configure_filters() {
    echo -e "${YELLOW}Configure Scan Filters:${NC}"
    echo
    
    # Minimum file size
    read -p "Minimum file size in KB (default: 1): " MIN_SIZE_KB
    MIN_SIZE_KB=${MIN_SIZE_KB:-1}
    MIN_SIZE=$((MIN_SIZE_KB * 1024))
    
    # Maximum file size
    read -p "Maximum file size in MB (0 for no limit): " MAX_SIZE_MB
    MAX_SIZE_MB=${MAX_SIZE_MB:-0}
    if [ "$MAX_SIZE_MB" -gt 0 ]; then
        MAX_SIZE=$((MAX_SIZE_MB * 1024 * 1024))
    else
        MAX_SIZE=0
    fi
    
    # Exclude patterns
    echo
    echo "Exclude patterns (comma-separated, e.g., .git,node_modules,*.tmp):"
    read -p "Patterns (leave empty for none): " EXCLUDE_PATTERNS
    
    # File extensions
    echo
    read -p "Specific extensions only? (e.g., jpg,png,pdf - leave empty for all): " EXTENSIONS
    
    # Save configuration
    cat > "$CONFIG_FILE" <<EOF
MIN_SIZE=$MIN_SIZE
MAX_SIZE=$MAX_SIZE
EXCLUDE_PATTERNS="$EXCLUDE_PATTERNS"
EXTENSIONS="$EXTENSIONS"
EOF
    
    echo -e "${GREEN}Configuration saved!${NC}"
    sleep 1
}

load_config() {
    if [ -f "$CONFIG_FILE" ]; then
        source "$CONFIG_FILE"
    else
        MIN_SIZE=1024
        MAX_SIZE=0
        EXCLUDE_PATTERNS=""
        EXTENSIONS=""
    fi
}

build_find_command() {
    local find_cmd="find \"$TARGET_DIR\" -type f"
    
    # Size filters
    if [ "$MIN_SIZE" -gt 0 ]; then
        find_cmd="$find_cmd -size +${MIN_SIZE}c"
    fi
    
    if [ "$MAX_SIZE" -gt 0 ]; then
        find_cmd="$find_cmd -size -${MAX_SIZE}c"
    fi
    
    # Exclude patterns
    if [ -n "$EXCLUDE_PATTERNS" ]; then
        IFS=',' read -ra PATTERNS <<< "$EXCLUDE_PATTERNS"
        for pattern in "${PATTERNS[@]}"; do
            find_cmd="$find_cmd ! -path \"*/$pattern/*\" ! -name \"$pattern\""
        done
    fi
    
    # Extensions filter
    if [ -n "$EXTENSIONS" ]; then
        IFS=',' read -ra EXTS <<< "$EXTENSIONS"
        find_cmd="$find_cmd \\("
        local first=1
        for ext in "${EXTS[@]}"; do
            if [ $first -eq 1 ]; then
                find_cmd="$find_cmd -name \"*.$ext\""
                first=0
            else
                find_cmd="$find_cmd -o -name \"*.$ext\""
            fi
        done
        find_cmd="$find_cmd \\)"
    fi
    
    find_cmd="$find_cmd -print0"
    echo "$find_cmd"
}

show_progress() {
    local current=$1
    local total=$2
    local width=50
    local percentage=$((current * 100 / total))
    local filled=$((width * current / total))
    
    printf "\r${CYAN}["
    printf "%${filled}s" | tr ' ' '='
    printf "%$((width - filled))s" | tr ' ' ' '
    printf "]${NC} %3d%% (%d/%d)" "$percentage" "$current" "$total"
}

scan_duplicates() {
    local scan_mode=$1
    
    if [ "$scan_mode" = "quick" ]; then
        load_config
    else
        configure_filters
    fi
    
    # Temporary workspace
    TMP_DIR="/tmp/dup_cleaner_$$"
    SIZE_DB="$TMP_DIR/size_db.txt"
    HASH_DB="$TMP_DIR/hash_db.txt"
    DUP_GROUPS="$TMP_DIR/dup_groups.txt"
    
    REPORT="duplicate_report_$(date +%Y%m%d_%H%M%S).txt"
    HASH_REPORT="hash_table_$(date +%Y%m%d_%H%M%S).txt"
    
    mkdir -p "$TMP_DIR"
    
    echo
    echo -e "${CYAN}Scanning directory: ${BOLD}$TARGET_DIR${NC}"
    echo
    
    ############################################
    # STEP 1 — COLLECT FILE SIZES
    ############################################
    
    echo -e "${YELLOW}Step 1:${NC} Collecting file sizes..."
    
    local find_cmd=$(build_find_command)
    eval "$find_cmd" | while IFS= read -r -d '' file; do
        if [ -f "$file" ]; then
            size=$(stat -f%z "$file" 2>/dev/null || stat -c%s "$file" 2>/dev/null)
            echo "$size|$file"
        fi
    done > "$SIZE_DB"
    
    TOTAL_FILES=$(wc -l < "$SIZE_DB" | tr -d ' ')
    
    if [ "$TOTAL_FILES" -eq 0 ]; then
        echo -e "${RED}No files found matching criteria.${NC}"
        rm -rf "$TMP_DIR"
        read -p "Press Enter to continue..."
        return
    fi
    
    echo -e "${GREEN}✓${NC} Found $TOTAL_FILES files"
    
    ############################################
    # STEP 2 — FILTER DUPLICATE SIZES
    ############################################
    
    echo -e "${YELLOW}Step 2:${NC} Filtering possible duplicates by size..."
    
    cut -d "|" -f1 "$SIZE_DB" | sort -n | uniq -d > "$TMP_DIR/dup_sizes.txt"
    
    grep -F -f "$TMP_DIR/dup_sizes.txt" "$SIZE_DB" > "$TMP_DIR/candidates.txt" || true
    
    CANDIDATE_COUNT=$(wc -l < "$TMP_DIR/candidates.txt" | tr -d ' ')
    
    if [ "$CANDIDATE_COUNT" -eq 0 ]; then
        echo -e "${GREEN}No duplicates found!${NC}"
        rm -rf "$TMP_DIR"
        read -p "Press Enter to continue..."
        return
    fi
    
    echo -e "${GREEN}✓${NC} Found $CANDIDATE_COUNT potential duplicate files"
    
    ############################################
    # STEP 3 — PARALLEL HASHING
    ############################################
    
    echo -e "${YELLOW}Step 3:${NC} Computing file hashes..."
    
    CORES=$(sysctl -n hw.ncpu 2>/dev/null || nproc 2>/dev/null || echo 4)
    
    local count=0
    > "$HASH_DB"
    
    while IFS= read -r line; do
        file=$(echo "$line" | cut -d"|" -f2)
        ((count++))
        show_progress "$count" "$CANDIDATE_COUNT"
    done < "$TMP_DIR/candidates.txt"
    
    echo
    
    cut -d "|" -f2 "$TMP_DIR/candidates.txt" | \
    xargs -P "$CORES" -I{} sh -c '
        file="{}"
        if [ -f "$file" ]; then
            hash=$(shasum -a 256 "$file" 2>/dev/null | awk "{print \$1}")
            echo "$hash|$file"
        fi
    ' > "$HASH_DB"
    
    echo -e "${GREEN}✓${NC} Hashing complete"
    
    # Save hash report
    cp "$HASH_DB" "$HASH_REPORT"
    
    ############################################
    # STEP 4 — FIND DUPLICATES & GROUP
    ############################################
    
    echo -e "${YELLOW}Step 4:${NC} Identifying duplicate groups..."
    
    sort "$HASH_DB" | awk -F"|" '
    {
        hash=$1
        file=$2
        
        if(hash==prev_hash){
            if(!printed_first){
                print files[hash]
                printed_first=1
            }
            print file
            dup_count++
        } else {
            if(prev_hash != ""){
                if(printed_first){
                    print "---"
                }
            }
            printed_first=0
            files[hash]=file
            prev_hash=hash
        }
    }
    END {
        if(printed_first){
            print "---"
        }
    }
    ' > "$DUP_GROUPS"
    
    # Count duplicates (files to be removed)
    DUP_COUNT=$(grep -v "^---$" "$DUP_GROUPS" | awk 'BEGIN{first=1} 
        /^---$/{first=1; next} 
        {if(first){first=0} else {count++}} 
        END{print count}')
    
    if [ -z "$DUP_COUNT" ] || [ "$DUP_COUNT" -eq 0 ]; then
        echo -e "${GREEN}No duplicates found!${NC}"
        rm -rf "$TMP_DIR"
        read -p "Press Enter to continue..."
        return
    fi
    
    echo -e "${GREEN}✓${NC} Found duplicate groups"
    
    ############################################
    # DISPLAY DUPLICATES
    ############################################
    
    display_duplicates
    
    ############################################
    # DELETION OPTIONS
    ############################################
    
    deletion_menu
}

display_duplicates() {
    echo
    echo -e "${CYAN}═══════════════════════════════════════════${NC}"
    echo -e "${BOLD}Duplicate Groups Found:${NC}"
    echo -e "${CYAN}═══════════════════════════════════════════${NC}"
    echo
    
    local group_num=0
    local in_group=0
    local first_in_group=1
    
    while IFS= read -r line; do
        if [ "$line" = "---" ]; then
            echo
            in_group=0
            first_in_group=1
        else
            if [ $first_in_group -eq 1 ]; then
                ((group_num++))
                echo -e "${YELLOW}Group $group_num:${NC}"
                echo -e "  ${GREEN}[KEEP]${NC} $line"
                first_in_group=0
            else
                echo -e "  ${RED}[DUP ]${NC} $line"
            fi
        fi
    done < "$DUP_GROUPS"
    
    echo
    echo -e "${CYAN}═══════════════════════════════════════════${NC}"
    echo -e "${BOLD}Summary:${NC}"
    echo -e "  Total files scanned: ${GREEN}$TOTAL_FILES${NC}"
    echo -e "  Duplicate files: ${RED}$DUP_COUNT${NC}"
    echo -e "  Groups: ${YELLOW}$group_num${NC}"
    echo -e "${CYAN}═══════════════════════════════════════════${NC}"
    echo
}

deletion_menu() {
    while true; do
        echo -e "${YELLOW}Deletion Options:${NC}"
        echo -e "  ${GREEN}1)${NC} Delete all duplicates (keep first in each group)"
        echo -e "  ${GREEN}2)${NC} Keep newest files"
        echo -e "  ${GREEN}3)${NC} Keep oldest files"
        echo -e "  ${GREEN}4)${NC} Interactive selection"
        echo -e "  ${GREEN}5)${NC} Export list and exit"
        echo -e "  ${GREEN}0)${NC} Cancel"
        echo
        read -p "Choose option: " del_choice
        
        case "$del_choice" in
            1)
                delete_duplicates "first"
                break
                ;;
            2)
                delete_duplicates "newest"
                break
                ;;
            3)
                delete_duplicates "oldest"
                break
                ;;
            4)
                interactive_deletion
                break
                ;;
            5)
                export_list
                break
                ;;
            0)
                echo -e "${YELLOW}Operation cancelled.${NC}"
                rm -rf "$TMP_DIR"
                read -p "Press Enter to continue..."
                break
                ;;
            *)
                echo -e "${RED}Invalid option${NC}"
                ;;
        esac
    done
}

delete_duplicates() {
    local strategy=$1
    
    echo
    read -p "Are you sure? This cannot be undone! (yes/no): " confirm
    
    if [ "$confirm" != "yes" ]; then
        echo -e "${YELLOW}Operation cancelled.${NC}"
        rm -rf "$TMP_DIR"
        read -p "Press Enter to continue..."
        return
    fi
    
    echo
    echo -e "${YELLOW}Deleting duplicates...${NC}"
    
    SPACE_RECOVERED=0
    FILES_DELETED=0
    
    # Create deletion list based on strategy
    case "$strategy" in
        "first")
            grep -v "^---$" "$DUP_GROUPS" | awk 'BEGIN{first=1} 
                {if(first){first=0} else {print}} 
                /^---$/{first=1}' > "$TMP_DIR/to_delete.txt"
            ;;
        "newest"|"oldest")
            # Group files and sort by modification time
            > "$TMP_DIR/to_delete.txt"
            local current_group=""
            local first_in_group=1
            
            while IFS= read -r line; do
                if [ "$line" = "---" ]; then
                    if [ -n "$current_group" ]; then
                        if [ "$strategy" = "newest" ]; then
                            echo "$current_group" | sort -t'|' -k1 -n | head -n -1 | cut -d'|' -f2 >> "$TMP_DIR/to_delete.txt"
                        else
                            echo "$current_group" | sort -t'|' -k1 -n | tail -n +2 | cut -d'|' -f2 >> "$TMP_DIR/to_delete.txt"
                        fi
                    fi
                    current_group=""
                    first_in_group=1
                else
                    mtime=$(stat -f%m "$line" 2>/dev/null || stat -c%Y "$line" 2>/dev/null)
                    current_group="$current_group$mtime|$line"$'\n'
                fi
            done < "$DUP_GROUPS"
            ;;
    esac
    
    # Delete files
    while IFS= read -r file; do
        if [ -f "$file" ]; then
            size=$(stat -f%z "$file" 2>/dev/null || stat -c%s "$file" 2>/dev/null)
            SPACE_RECOVERED=$((SPACE_RECOVERED + size))
            
            echo -e "  ${RED}✗${NC} $file"
            rm "$file"
            ((FILES_DELETED++))
        fi
    done < "$TMP_DIR/to_delete.txt"
    
    generate_report
}

interactive_deletion() {
    echo
    echo -e "${YELLOW}Interactive Deletion Mode${NC}"
    echo -e "For each group, select which file to ${GREEN}KEEP${NC} (others will be deleted)"
    echo
    
    > "$TMP_DIR/to_delete.txt"
    
    local group_num=0
    local group_files=()
    local in_group=0
    
    while IFS= read -r line; do
        if [ "$line" = "---" ]; then
            if [ ${#group_files[@]} -gt 0 ]; then
                ((group_num++))
                echo
                echo -e "${YELLOW}Group $group_num:${NC}"
                
                local i=1
                for file in "${group_files[@]}"; do
                    echo -e "  ${GREEN}$i)${NC} $file"
                    ((i++))
                done
                
                while true; do
                    read -p "Keep which file? (1-${#group_files[@]}): " keep_choice
                    if [[ "$keep_choice" =~ ^[0-9]+$ ]] && [ "$keep_choice" -ge 1 ] && [ "$keep_choice" -le ${#group_files[@]} ]; then
                        break
                    fi
                    echo -e "${RED}Invalid choice${NC}"
                done
                
                local j=1
                for file in "${group_files[@]}"; do
                    if [ $j -ne "$keep_choice" ]; then
                        echo "$file" >> "$TMP_DIR/to_delete.txt"
                    fi
                    ((j++))
                done
            fi
            group_files=()
        else
            group_files+=("$line")
        fi
    done < "$DUP_GROUPS"
    
    echo
    read -p "Proceed with deletion? (yes/no): " confirm
    
    if [ "$confirm" != "yes" ]; then
        echo -e "${YELLOW}Operation cancelled.${NC}"
        rm -rf "$TMP_DIR"
        read -p "Press Enter to continue..."
        return
    fi
    
    SPACE_RECOVERED=0
    FILES_DELETED=0
    
    while IFS= read -r file; do
        if [ -f "$file" ]; then
            size=$(stat -f%z "$file" 2>/dev/null || stat -c%s "$file" 2>/dev/null)
            SPACE_RECOVERED=$((SPACE_RECOVERED + size))
            
            echo -e "  ${RED}✗${NC} $file"
            rm "$file"
            ((FILES_DELETED++))
        fi
    done < "$TMP_DIR/to_delete.txt"
    
    generate_report
}

export_list() {
    local export_file="duplicates_$(date +%Y%m%d_%H%M%S).txt"
    cp "$DUP_GROUPS" "$export_file"
    
    echo
    echo -e "${GREEN}✓${NC} Duplicate list exported to: $export_file"
    echo -e "${GREEN}✓${NC} Hash table saved to: $HASH_REPORT"
    
    rm -rf "$TMP_DIR"
    read -p "Press Enter to continue..."
}

generate_report() {
    local space_mb=$((SPACE_RECOVERED / 1024 / 1024))
    
    echo
    echo -e "${GREEN}═══════════════════════════════════════════${NC}"
    echo -e "${BOLD}Cleanup Complete!${NC}"
    echo -e "${GREEN}═══════════════════════════════════════════${NC}"
    echo -e "  Files deleted: ${RED}$FILES_DELETED${NC}"
    echo -e "  Space recovered: ${GREEN}$space_mb MB${NC} ($SPACE_RECOVERED bytes)"
    echo -e "${GREEN}═══════════════════════════════════════════${NC}"
    echo
    
    {
        echo "Duplicate Cleanup Report"
        echo "========================"
        echo "Date: $(date)"
        echo "Directory: $TARGET_DIR"
        echo
        echo "Statistics:"
        echo "  Total files scanned: $TOTAL_FILES"
        echo "  Files deleted: $FILES_DELETED"
        echo "  Space recovered: $space_mb MB ($SPACE_RECOVERED bytes)"
        echo
        echo "Deleted files:"
        cat "$TMP_DIR/to_delete.txt"
    } > "$REPORT"
    
    echo -e "${GREEN}✓${NC} Report saved to: $REPORT"
    echo -e "${GREEN}✓${NC} Hash table saved to: $HASH_REPORT"
    
    rm -rf "$TMP_DIR"
    
    read -p "Press Enter to continue..."
}

view_statistics() {
    print_header
    echo -e "${YELLOW}Recent Reports:${NC}"
    echo
    
    if ls duplicate_report_*.txt 1> /dev/null 2>&1; then
        local i=1
        for report in duplicate_report_*.txt; do
            echo -e "${GREEN}$i)${NC} $report"
            ((i++))
        done
        
        echo
        read -p "View which report? (0 to go back): " report_choice
        
        if [ "$report_choice" != "0" ]; then
            local reports=(duplicate_report_*.txt)
            local selected="${reports[$((report_choice-1))]}"
            
            if [ -f "$selected" ]; then
                clear
                cat "$selected"
                echo
                read -p "Press Enter to continue..."
            fi
        fi
    else
        echo -e "${YELLOW}No reports found${NC}"
        echo
        read -p "Press Enter to continue..."
    fi
}

show_settings() {
    print_header
    load_config
    
    echo -e "${YELLOW}Current Settings:${NC}"
    echo
    echo -e "  Minimum file size: ${GREEN}$((MIN_SIZE / 1024))${NC} KB"
    echo -e "  Maximum file size: ${GREEN}$((MAX_SIZE / 1024 / 1024))${NC} MB (0 = no limit)"
    echo -e "  Exclude patterns: ${GREEN}${EXCLUDE_PATTERNS:-none}${NC}"
    echo -e "  Extensions filter: ${GREEN}${EXTENSIONS:-all}${NC}"
    echo
    echo -e "${YELLOW}Options:${NC}"
    echo -e "  ${GREEN}1)${NC} Reset to defaults"
    echo -e "  ${GREEN}0)${NC} Back"
    echo
    read -p "Choose option: " settings_choice
    
    case "$settings_choice" in
        1)
            rm -f "$CONFIG_FILE"
            echo -e "${GREEN}Settings reset to defaults${NC}"
            sleep 1
            ;;
    esac
}

############################################
# Main Loop
############################################

main() {
    while true; do
        print_header
        print_menu
        
        read -p "Choose option: " choice
        
        case "$choice" in
            1)
                print_header
                if select_directory; then
                    scan_duplicates "quick"
                fi
                ;;
            2)
                print_header
                if select_directory; then
                    scan_duplicates "advanced"
                fi
                ;;
            3)
                echo -e "${YELLOW}Resume feature not yet implemented${NC}"
                sleep 2
                ;;
            4)
                view_statistics
                ;;
            5)
                show_settings
                ;;
            0)
                echo
                echo -e "${GREEN}Goodbye!${NC}"
                exit 0
                ;;
            *)
                echo -e "${RED}Invalid option${NC}"
                sleep 1
                ;;
        esac
    done
}

main
