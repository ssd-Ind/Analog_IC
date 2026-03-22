#!/bin/bash

############################################
# Advanced Duplicate Cleaner
############################################

HOME_DIR="$HOME"

echo "--------------------------------------"
echo "Duplicate Cleaner"
echo "--------------------------------------"
echo
echo "Select a folder from Home directory:"
echo

# List directories in home
dirs=()
i=1

for d in "$HOME_DIR"/*/ ; do
    name=$(basename "$d")
    echo "$i) $name"
    dirs[$i]="$d"
    ((i++))
done

echo
echo "0) Enter full path manually"
echo

read -p "Choose option: " choice

if [ "$choice" = "0" ]; then
    read -p "Enter full directory path: " TARGET_DIR
else
    TARGET_DIR="${dirs[$choice]}"
fi

# Validate path
if [ ! -d "$TARGET_DIR" ]; then
    echo "Invalid directory."
    exit 1
fi

echo
echo "Scanning directory: $TARGET_DIR"
echo

############################################
# Temporary workspace
############################################

TMP_DIR="/tmp/dup_cleaner_$$"
SIZE_DB="$TMP_DIR/size_db.txt"
HASH_DB="$TMP_DIR/hash_db.txt"
DUP_FILE="$TMP_DIR/duplicates.txt"

REPORT="duplicate_report.txt"
HASH_REPORT="hash_table_report.txt"

CORES=$(sysctl -n hw.ncpu)

mkdir -p "$TMP_DIR"

############################################
# STEP 1 — COLLECT FILE SIZES
############################################

echo "Step 1: Collecting file sizes..."

find "$TARGET_DIR" -type f -print0 | while IFS= read -r -d '' file
do
    size=$(stat -f%z "$file")
    echo "$size|$file"
done > "$SIZE_DB"

TOTAL_FILES=$(wc -l < "$SIZE_DB")

############################################
# STEP 2 — FILTER DUPLICATE SIZES
############################################

echo "Step 2: Filtering possible duplicates..."

cut -d "|" -f1 "$SIZE_DB" | sort | uniq -d > "$TMP_DIR/dup_sizes.txt"

grep -F -f "$TMP_DIR/dup_sizes.txt" "$SIZE_DB" > "$TMP_DIR/candidates.txt"

CANDIDATE_COUNT=$(wc -l < "$TMP_DIR/candidates.txt")

############################################
# STEP 3 — PARALLEL HASHING
############################################

echo "Step 3: Hashing candidate files..."

cut -d "|" -f2 "$TMP_DIR/candidates.txt" | \
xargs -P "$CORES" -I{} sh -c '

file="{}"
hash=$(shasum -a 256 "$file" | awk "{print \$1}")
echo "$hash|$file"

' > "$HASH_DB"

HASHED_FILES=$(wc -l < "$HASH_DB")

############################################
# SAVE HASH REPORT
############################################

cp "$HASH_DB" "$HASH_REPORT"

############################################
# STEP 4 — FIND DUPLICATES
############################################

echo "Step 4: Detecting duplicates..."

sort "$HASH_DB" | awk -F"|" '

{
hash=$1
file=$2

if(hash==prev_hash){
print file
}else{
prev_hash=hash
}

}' > "$DUP_FILE"

DUP_COUNT=$(wc -l < "$DUP_FILE")

############################################
# CONFIRM BEFORE DELETE
############################################

echo
echo "Duplicate files found: $DUP_COUNT"
read -p "Delete duplicates? (y/n): " confirm

if [[ "$confirm" != "y" ]]; then
    echo "Operation cancelled."
    rm -rf "$TMP_DIR"
    exit 0
fi

############################################
# DELETE DUPLICATES
############################################

SPACE_RECOVERED=0

while read -r dup
do
    size=$(stat -f%z "$dup")
    SPACE_RECOVERED=$((SPACE_RECOVERED + size))

    echo "Deleting: $dup"
    rm "$dup"

done < "$DUP_FILE"

############################################
# REPORT
############################################

{
echo "Duplicate Cleanup Report"
echo "------------------------"
echo "Directory scanned: $TARGET_DIR"
echo
echo "Total files scanned: $TOTAL_FILES"
echo "Candidate duplicate files: $CANDIDATE_COUNT"
echo "Files hashed: $HASHED_FILES"
echo "Duplicate files removed: $DUP_COUNT"
echo
echo "Disk space recovered (bytes): $SPACE_RECOVERED"
echo
echo "Hash table saved to: $HASH_REPORT"
echo
echo "Duplicate files list:"
cat "$DUP_FILE"

} > "$REPORT"

rm -rf "$TMP_DIR"

echo
echo "Cleanup finished."
echo "Report saved to: $REPORT"
echo "Hash table saved to: $HASH_REPORT"
