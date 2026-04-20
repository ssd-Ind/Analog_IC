# 📂 File Management Toolkit

A high-performance suite of utilities designed to optimize storage and standardize file naming conventions. This project combines the speed of Shell scripting with the advanced logic of Python to provide a comprehensive file management environment.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.x](https://img.shields.io/badge/python-3.x-blue.svg)](https://www.python.org/downloads/)
[![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20WSL-lightgrey)]()

## 🛠 Tools Included

### 🐍 Python Utilities

* **`duplicate_cleaner.py`** – A robust Python script that leverages cryptographic hashing to identify and purge duplicate files. It offers superior error handling and detailed post‑operation reporting.
* **`file_utility.py`** – A unified command‑line tool combining duplicate detection and smart renaming with Unicode/transliteration support. Offers dry‑run, undo logs, trash‑based deletion, and parallel hashing.
* **`organize_files.py`** – A simple Python script to organize cluttered files by moving them into categorized subfolders based on file types.

### 🐚 Shell Utilities

* **`remove_duplicates.sh`** – A native Bash script optimized for Unix‑based systems. It uses parallel processing to scan directories and remove redundant data.
* **`rename_whitespace.sh`** – A specialized utility that recursively sanitizes file and folder names by replacing whitespaces with underscores (`_`) for better terminal and web compatibility.

### 🌐 Web Interface

* **`index.html`** – A standalone, browser‑based UI that demonstrates the toolkit’s capabilities with live examples and interactive code previews. No server required – just open it in any modern browser.

---

## ✨ Features

* **Cryptographic Precision** – Uses SHA‑256/MD5 hashing to ensure files are identical by content, not just by name.
* **Parallel Execution** – Detects system CPU cores to accelerate file hashing operations.
* **Recursive Sanitization** – Deep‑scans directory trees to standardize naming across entire projects.
* **Safety First** – Includes confirmation prompts and detailed audit logs (`duplicate_report.txt`) to prevent accidental data loss.
* **Unified CLI** – `file_utility.py` provides a single entry point with subcommands (`dupes`, `rename`) and consistent flags.
* **Dry‑Run & Undo** – Preview changes before applying them; keep a JSON log to revert renames if needed.
* **Cross‑Platform** – Works on Linux, macOS, and Windows (via WSL) with graceful fallbacks for missing dependencies.

---

## 🚀 Installation

### Prerequisites

* **Python 3.x** – Required for the Python scripts. [Download Python](https://www.python.org/downloads/).
* **Unix‑based System** (Linux, macOS, or WSL) – for the `.sh` shell scripts.

### Optional Dependencies

The `file_utility.py` script can use the following packages for enhanced features (they are optional – the script will fall back gracefully):

* `rich` – for colorful, formatted console output.
* `send2trash` – to move deleted files to the system trash instead of permanent removal.

Install them with pip:

```bash
pip install rich send2trash
```

### Setup

Clone the repository and enter the project directory:

```bash
git clone https://github.com/ssd-Ind/file_management.git
cd file_management
```

Make the shell scripts executable:

```bash
chmod +x scripts/remove_duplicates.sh scripts/rename_whitespace.sh
```

---

## 📖 Usage

### 1. Duplicate Cleaner (Python)

Ideal for cross‑platform use and detailed reporting:

```bash
python src/duplicate_cleaner.py /path/to/directory
```

**Options:**
* `--dry-run` – scan and report without deleting.
* `--min-size` – ignore files smaller than this size (e.g., `--min-size 1K`).
* `--report` – generate a CSV/JSON report of duplicates.

### 2. Unified File Utility (Python)

The `file_utility.py` script provides two subcommands:

```bash
# Find and remove duplicates
python src/file_utility.py dupes /path/to/directory

# Sanitize filenames (replace spaces, normalize Unicode)
python src/file_utility.py rename /path/to/directory

# Dry‑run (preview changes)
python src/file_utility.py rename /path/to/directory --dry-run

# Undo the last rename operation
python src/file_utility.py rename --undo
```

Run `python src/file_utility.py --help` for a full list of options.

### 3. Remove Duplicates (Shell)

Optimized for speed on Linux/macOS environments:

```bash
./scripts/remove_duplicates.sh /path/to/directory
```

### 4. Rename Whitespace (Shell)

Standardize your filenames instantly:

```bash
./scripts/rename_whitespace.sh /path/to/directory
```

### 5. File Organizer (Python)

Organize cluttered files by type:

```bash
python src/organize_files.py /path/to/directory
```

---

## 💡 Examples

**Clean up a Documents folder:**

```bash
python src/duplicate_cleaner.py ~/Documents
```

**Optimize a Photo library with the shell script:**

```bash
./scripts/remove_duplicates.sh ~/Pictures/Export
```

**Sanitize a Music library for web‑server hosting:**

```bash
./scripts/rename_whitespace.sh ~/Music/Library
```

**Use the unified utility to preview duplicate detection:**

```bash
python src/file_utility.py dupes ~/Downloads --dry-run --min-size 100K
```

**Rename files with Unicode support and keep an undo log:**

```bash
python src/file_utility.py rename ~/Documents/Projects --undo-log rename_log.json
```

**Organize a Downloads folder:**

```bash
python src/organize_files.py ~/Downloads
```

---

## 🗂️ Project Structure

```
file_management/
├── src/
│   ├── duplicate_cleaner.py      # Advanced duplicate finder/remover (Python)
│   ├── file_utility.py           # Unified CLI tool (dupes + rename)
│   └── organize_files.py         # File organizer by type (Python)
├── scripts/
│   ├── remove_duplicates.sh      # Fast duplicate removal (Bash)
│   └── rename_whitespace.sh      # Whitespace‑to‑underscore renamer (Bash)
├── web/
│   └── index.html                # Interactive web UI (standalone)
├── docs/                         # Additional documentation (placeholder)
├── README.md                     # This file
└── LICENSE                       # MIT License
```

---

## 🤝 Contributing

Contributions are welcome! If you have ideas for new features or optimizations:

1. Fork the repository.
2. Create your feature branch (`git checkout -b feature/amazing-feature`).
3. Commit your changes (`git commit -m 'Add some amazing feature'`).
4. Push to the branch (`git push origin feature/amazing-feature`).
5. Open a Pull Request with a detailed description of your changes.

Please ensure your code follows the existing style and includes appropriate tests if applicable.

---

## ⚠️ Troubleshooting

* **Permission denied** – Make sure the shell scripts are executable (`chmod +x *.sh`).
* **Python script errors** – Verify you have Python 3 installed (`python --version`).
* **Dry‑run shows no changes** – Check that the target directory contains files matching the criteria (size, extension, etc.).
* **Undo log not found** – The undo feature requires a JSON log file; specify it with `--undo-log` or use the default `rename_undo.json`.

For other issues, please open a GitHub issue with the error message and steps to reproduce.

---

## 📄 License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

* Built with ❤️ for developers and system administrators who need reliable file‑management automation.
* Inspired by everyday frustrations with duplicate files and messy filenames.
* Thanks to the open‑source community for libraries like `rich`, `send2trash`, and the countless tools that make projects like this possible.

# File Organizer

A simple Python script to organize cluttered files in a directory by moving them into categorized subfolders based on file types.

## Features

- Automatically categorizes files into folders like Images, Documents, Videos, Audio, etc.
- Handles duplicates by renaming them (e.g., file_1.ext, file_2.ext).
- Works recursively through subdirectories.
- No external dependencies required.

## Installation

1. Clone this repository or download the `organize_files.py` script.
2. Ensure you have Python 3.x installed.

## Usage

Run the script from the command line:

```bash
python organize_files.py <directory_path>
```

Replace `<directory_path>` with the path to the directory you want to organize.

### Example

```bash
python organize_files.py /path/to/cluttered/folder
```

This will create subfolders in the specified directory and move files accordingly.

## Categories

The script organizes files into the following categories:

- **Images**: .jpg, .jpeg, .png, .gif, .bmp, .tiff, .svg
- **Videos**: .mp4, .avi, .mkv, .mov, .wmv, .flv
- **Documents**: .pdf, .doc, .docx, .txt, .rtf, .odt
- **Spreadsheets**: .xls, .xlsx, .csv
- **Presentations**: .ppt, .pptx
- **Archives**: .zip, .rar, .7z, .tar, .gz
- **Audio**: .mp3, .wav, .flac, .aac
- **Code**: .py, .js, .html, .css, .java, .cpp, .c
- **Executables**: .exe, .msi, .dmg
- **Others**: Any unrecognized file types

## Warning

- The script moves files permanently. Make sure to back up important data before running.
- It does not delete files, only reorganizes them.

## Contributing

Feel free to submit issues or pull requests for improvements.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.