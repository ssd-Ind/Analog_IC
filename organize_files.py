import os
import shutil
import argparse
from pathlib import Path


def organize_files(directory, clean_empty=False):
    """
    Organize files in the given directory by moving them into subfolders based on file type.
    If clean_empty is True, remove empty directories (excluding category folders) after organizing.
    """
    # Define file type categories
    file_types = {
        'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.svg'],
        'Videos': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv'],
        'Documents': ['.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt'],
        'Spreadsheets': ['.xls', '.xlsx', '.csv'],
        'Presentations': ['.ppt', '.pptx'],
        'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz'],
        'Audio': ['.mp3', '.wav', '.flac', '.aac'],
        'Code': ['.py', '.js', '.html', '.css', '.java', '.cpp', '.c'],
        'Executables': ['.exe', '.msi', '.dmg'],
        'Others': []  # Catch-all for unrecognized types
    }

    # Create a reverse mapping: extension to category
    ext_to_category = {}
    for category, exts in file_types.items():
        for ext in exts:
            ext_to_category[ext.lower()] = category

    # Create all category folders upfront
    category_paths = {}
    for category in file_types.keys():
        category_path = Path(directory) / category
        category_path.mkdir(exist_ok=True)
        category_paths[category] = category_path

    # Track moved files for potential undo (future feature)
    moved_files = []

    # Walk through the directory bottom-up to avoid processing newly created folders
    for root, dirs, files in os.walk(directory, topdown=False):
        for file in files:
            file_path = Path(root) / file
            ext = file_path.suffix.lower()

            # Determine category
            category = ext_to_category.get(ext, 'Others')
            category_path = category_paths[category]

            # Skip if file is already in the correct category folder
            if file_path.parent == category_path:
                continue

            # Move the file
            dest_path = category_path / file
            if dest_path.exists():
                # Handle duplicates by adding a number
                counter = 1
                stem = file_path.stem
                while dest_path.exists():
                    new_name = f"{stem}_{counter}{ext}"
                    dest_path = category_path / new_name
                    counter += 1

            try:
                shutil.move(str(file_path), str(dest_path))
                print(f"Moved {file_path} to {dest_path}")
                moved_files.append((file_path, dest_path))
            except Exception as e:
                print(f"Error moving {file_path}: {e}")

    # Clean empty directories if requested
    if clean_empty:
        print("\nCleaning empty directories...")
        removed = clean_empty_directories(directory, set(category_paths.values()))
        print(f"Removed {removed} empty directories.")


def clean_empty_directories(root_dir, exclude_dirs):
    """
    Recursively remove empty directories within root_dir, excluding those in exclude_dirs.
    Returns number of directories removed.
    """
    root_path = Path(root_dir)
    removed_count = 0

    # Walk bottom-up
    for root, dirs, files in os.walk(root_path, topdown=False):
        current_dir = Path(root)
        # Skip excluded directories (category folders)
        if any(current_dir.is_relative_to(excluded) for excluded in exclude_dirs):
            continue

        # Skip the root directory itself
        if current_dir == root_path:
            continue

        # Check if directory is empty
        if not any(current_dir.iterdir()):
            try:
                current_dir.rmdir()
                print(f"Removed empty directory: {current_dir}")
                removed_count += 1
            except OSError as e:
                print(f"Failed to remove {current_dir}: {e}")

    return removed_count


def main():
    parser = argparse.ArgumentParser(
        description="Organize files in a directory by moving them into categorized subfolders."
    )
    parser.add_argument(
        "directory",
        help="Target directory to organize"
    )
    parser.add_argument(
        "--clean-empty",
        action="store_true",
        help="Remove empty directories after organizing (excluding category folders)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without actually moving files (not yet implemented)"
    )
    args = parser.parse_args()

    target_dir = args.directory
    if not os.path.isdir(target_dir):
        print(f"Error: {target_dir} is not a valid directory")
        sys.exit(1)

    if args.dry_run:
        print("Dry-run mode not yet implemented. Use --help for other options.")
        sys.exit(0)

    organize_files(target_dir, clean_empty=args.clean_empty)


if __name__ == "__main__":
    import sys
    main()