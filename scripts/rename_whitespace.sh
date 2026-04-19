#!/bin/bash

# Enhanced Directory and File Renamer
# Renames files and directories by replacing spaces with underscores

set -euo pipefail  # Exit on error, undefined variables, and pipe failures

# Color codes for output
readonly RED='\033[0;31m'
readonly GREEN='\033[0;32m'
readonly YELLOW='\033[1;33m'
readonly BLUE='\033[0;34m'
readonly NC='\033[0m' # No Color

# Configuration
RECURSIVE=true
DRY_RUN=false
REPLACEMENT_CHAR="_"
VERBOSE=false
SKIP_HIDDEN=false
BACKUP=false

# Statistics
declare -i dirs_renamed=0
declare -i files_renamed=0
declare -i errors=0

#######################################
# Print colored message
# Arguments:
#   $1 - Color code
#   $2 - Message
#######################################
print_colored() {
    echo -e "${1}${2}${NC}"
}

#######################################
# Display usage information
#######################################
usage() {
    cat << EOF
Usage: $(basename "$0") [OPTIONS] [DIRECTORY]

Rename files and directories by replacing spaces with a specified character.

OPTIONS:
    -h, --help              Show this help message
    -d, --dry-run           Preview changes without renaming
    -r, --replacement CHAR  Character to replace spaces (default: _)
    -n, --non-recursive     Only process current directory
    -v, --verbose           Show detailed output
    -s, --skip-hidden       Skip hidden files and directories
    -b, --backup            Create backup list before renaming
    -i, --interactive       Ask confirmation for each rename

EXAMPLES:
    $(basename "$0") /path/to/dir
    $(basename "$0") -d -r "-" ~/Documents
    $(basename "$0") --dry-run --verbose .

EOF
    exit 0
}

#######################################
# Validate directory path
# Arguments:
#   $1 - Directory path
# Returns:
#   0 if valid, 1 otherwise
#######################################
validate_directory() {
    local dir="$1"
    
    if [[ -z "$dir" ]]; then
        print_colored "$RED" "Error: Directory path cannot be empty"
        return 1
    fi
    
    if [[ ! -e "$dir" ]]; then
        print_colored "$RED" "Error: Path does not exist: $dir"
        return 1
    fi
    
    if [[ ! -d "$dir" ]]; then
        print_colored "$RED" "Error: Path is not a directory: $dir"
        return 1
    fi
    
    if [[ ! -r "$dir" ]]; then
        print_colored "$RED" "Error: Directory is not readable: $dir"
        return 1
    fi
    
    return 0
}

#######################################
# Sanitize filename
# Arguments:
#   $1 - Filename
# Returns:
#   Sanitized filename
#######################################
sanitize_name() {
    local name="$1"
    local sanitized
    
    # Replace spaces with replacement character
    sanitized="${name// /$REPLACEMENT_CHAR}"
    
    # Optional: Remove multiple consecutive replacement characters
    while [[ "$sanitized" =~ $REPLACEMENT_CHAR$REPLACEMENT_CHAR ]]; do
        sanitized="${sanitized//$REPLACEMENT_CHAR$REPLACEMENT_CHAR/$REPLACEMENT_CHAR}"
    done
    
    # Optional: Trim replacement character from start and end
    sanitized="${sanitized#"$REPLACEMENT_CHAR"}"
    sanitized="${sanitized%"$REPLACEMENT_CHAR"}"
    
    echo "$sanitized"
}

#######################################
# Rename a single item
# Arguments:
#   $1 - Full path to item
#   $2 - Type (file/directory)
# Returns:
#   0 on success, 1 on error
#######################################
rename_item() {
    local item="$1"
    local type="$2"
    local dir_path new_name new_path
    
    dir_path="$(dirname "$item")"
    local base_name
    base_name="$(basename "$item")"
    
    # Skip if no spaces in name
    if [[ "$base_name" != *" "* ]]; then
        return 0
    fi
    
    new_name="$(sanitize_name "$base_name")"
    new_path="$dir_path/$new_name"
    
    # Check if target already exists
    if [[ -e "$new_path" && "$item" != "$new_path" ]]; then
        print_colored "$YELLOW" "Warning: Target already exists, skipping: $new_path"
        ((errors++))
        return 1
    fi
    
    # Skip if name unchanged
    if [[ "$item" == "$new_path" ]]; then
        return 0
    fi
    
    if [[ "$DRY_RUN" == true ]]; then
        print_colored "$BLUE" "[DRY RUN] $item → $new_path"
    else
        if [[ "$INTERACTIVE" == true ]]; then
            read -rp "Rename '$base_name' to '$new_name'? [y/N] " response
            if [[ ! "$response" =~ ^[Yy]$ ]]; then
                return 0
            fi
        fi
        
        if mv -n "$item" "$new_path" 2>/dev/null; then
            if [[ "$VERBOSE" == true ]]; then
                print_colored "$GREEN" "✓ Renamed: $item → $new_path"
            fi
            
            if [[ "$type" == "directory" ]]; then
                ((dirs_renamed++))
            else
                ((files_renamed++))
            fi
        else
            print_colored "$RED" "✗ Failed to rename: $item"
            ((errors++))
            return 1
        fi
    fi
    
    return 0
}

#######################################
# Create backup list of changes
# Arguments:
#   $1 - Directory path
#######################################
create_backup() {
    local dir="$1"
    local backup_file
    backup_file="rename_backup_$(date +%Y%m%d_%H%M%S).txt"
    
    print_colored "$YELLOW" "Creating backup list: $backup_file"
    
    {
        echo "# Backup created on $(date)"
        echo "# Directory: $dir"
        echo "# Replacement character: $REPLACEMENT_CHAR"
        echo ""
        
        find "$dir" ${RECURSIVE:+-type d -o -type f} \
            ${SKIP_HIDDEN:+-not -path '*/\.*'} \
            -name "* *" -print0 2>/dev/null | \
        while IFS= read -r -d '' item; do
            echo "$item"
        done
    } > "$backup_file"
    
    print_colored "$GREEN" "Backup saved to: $backup_file"
}

#######################################
# Process directory
# Arguments:
#   $1 - Directory path
#######################################
process_directory() {
    local dir="$1"
    local find_opts=()
    
    # Build find options
    if [[ "$RECURSIVE" == false ]]; then
        find_opts+=(-maxdepth 1)
    fi
    
    if [[ "$SKIP_HIDDEN" == true ]]; then
        find_opts+=(-not -path '*/\.*')
    fi
    
    # Create backup if requested
    if [[ "$BACKUP" == true ]]; then
        create_backup "$dir"
    fi
    
    print_colored "$BLUE" "Scanning directory: $dir"
    echo ""
    
    # Rename directories first (depth-first to avoid path issues)
    while IFS= read -r -d '' d; do
        rename_item "$d" "directory"
    done < <(find "$dir" "${find_opts[@]}" -depth -type d -name "* *" -print0 2>/dev/null)
    
    # Then rename files
    while IFS= read -r -d '' f; do
        rename_item "$f" "file"
    done < <(find "$dir" "${find_opts[@]}" -type f -name "* *" -print0 2>/dev/null)
}

#######################################
# Display summary
#######################################
show_summary() {
    echo ""
    print_colored "$BLUE" "========================================="
    print_colored "$BLUE" "Summary"
    print_colored "$BLUE" "========================================="
    
    if [[ "$DRY_RUN" == true ]]; then
        print_colored "$YELLOW" "Mode: DRY RUN (no changes made)"
    fi
    
    print_colored "$GREEN" "Directories renamed: $dirs_renamed"
    print_colored "$GREEN" "Files renamed: $files_renamed"
    
    if [[ $errors -gt 0 ]]; then
        print_colored "$RED" "Errors encountered: $errors"
    fi
    
    local total=$((dirs_renamed + files_renamed))
    print_colored "$BLUE" "Total items renamed: $total"
}

#######################################
# Main function
#######################################
main() {
    local dir=""
    local INTERACTIVE=false
    
    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                usage
                ;;
            -d|--dry-run)
                DRY_RUN=true
                shift
                ;;
            -r|--replacement)
                REPLACEMENT_CHAR="$2"
                shift 2
                ;;
            -n|--non-recursive)
                RECURSIVE=false
                shift
                ;;
            -v|--verbose)
                VERBOSE=true
                shift
                ;;
            -s|--skip-hidden)
                SKIP_HIDDEN=true
                shift
                ;;
            -b|--backup)
                BACKUP=true
                shift
                ;;
            -i|--interactive)
                INTERACTIVE=true
                shift
                ;;
            -*)
                print_colored "$RED" "Unknown option: $1"
                usage
                ;;
            *)
                dir="$1"
                shift
                ;;
        esac
    done
    
    # If no directory provided, ask user
    if [[ -z "$dir" ]]; then
        read -rp "Enter directory path: " dir
    fi
    
    # Expand tilde and resolve path
    dir="${dir/#\~/$HOME}"
    dir="$(realpath "$dir" 2>/dev/null || echo "$dir")"
    
    # Validate directory
    if ! validate_directory "$dir"; then
        exit 1
    fi
    
    # Process directory
    process_directory "$dir"
    
    # Show summary
    show_summary
    
    # Exit with error code if there were errors
    [[ $errors -eq 0 ]] && exit 0 || exit 1
}

# Run main function
main "$@"
