import os
import shutil
from pathlib import Path

def organize_files(directory):
    """
    Organize files in the given directory by moving them into subfolders based on file type.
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

    # Walk through the directory
    for root, dirs, files in os.walk(directory):
        for file in files:
            file_path = Path(root) / file
            ext = file_path.suffix.lower()

            # Determine category
            category = ext_to_category.get(ext, 'Others')

            # Create category folder if it doesn't exist
            category_path = Path(directory) / category
            category_path.mkdir(exist_ok=True)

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
            except Exception as e:
                print(f"Error moving {file_path}: {e}")

def main():
    import sys
    if len(sys.argv) != 2:
        print("Usage: python organize_files.py <directory>")
        sys.exit(1)
    target_dir = sys.argv[1]
    if not os.path.isdir(target_dir):
        print(f"Error: {target_dir} is not a valid directory")
        sys.exit(1)
    organize_files(target_dir)

if __name__ == "__main__":
    main()