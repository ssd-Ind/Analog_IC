#!/bin/bash

# Ask user for directory
read -rp "Enter directory path: " dir

# Rename directories
find "$dir" -depth -type d -name "* *" -print0 | while IFS= read -r -d '' d; do
    new="$(dirname "$d")/$(basename "$d" | tr ' ' '_')"
    mv -v "$d" "$new"
done

# Rename files
find "$dir" -type f -name "* *" -print0 | while IFS= read -r -d '' f; do
    new="$(dirname "$f")/$(basename "$f" | tr ' ' '_')"
    mv -v "$f" "$new"
done
