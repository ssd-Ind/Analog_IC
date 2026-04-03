
# 📂 File Management Toolkit

A high-performance suite of utilities designed to optimize storage and standardize file naming conventions. This project combines the speed of Shell scripting with the advanced logic of Python to provide a comprehensive file management environment.

## 🛠 Tools Included

### 🐍 Python Utility

  * **`duplicate_cleaner.py`**: A robust Python script that leverages cryptographic hashing to identify and purge duplicate files. It offers superior error handling and detailed post-operation reporting.

### 🐚 Shell Utilities

  * **`remove_duplicates.sh`**: A native Bash script optimized for Unix-based systems. It uses parallel processing to scan directories and remove redundant data.
  * **`rename_whitespace.sh`**: A specialized utility that recursively sanitizes file and folder names by replacing whitespaces with underscores (`_`) for better terminal and web compatibility.

-----

## ✨ Features

  * **Cryptographic Precision**: Uses SHA-256/MD5 hashing to ensure files are identical by content, not just by name.
  * **Parallel Execution**: Detects system CPU cores to accelerate file hashing operations.
  * **Recursive Sanitization**: Deep-scans directory trees to standardize naming across entire projects.
  * **Safety First**: Includes confirmation prompts and detailed audit logs (`duplicate_report.txt`) to prevent accidental data loss.

-----

## 🚀 Installation

### Prerequisites

  * **Python 3.x**: Required for the `duplicate_cleaner.py` script. [Download here](https://www.python.org/downloads/).
  * **Unix-based System**: (Linux, macOS, or WSL) for the `.sh` shell scripts.

### Setup

Clone the repository and enter the project directory:

```bash
git clone https://github.com/ssd-Ind/file_management.git
cd file_management
```

-----

## 📖 Usage

### 1\. Duplicate Cleaner (Python)

Ideal for cross-platform use and detailed reporting:

```bash
python duplicate_cleaner.py /path/to/directory
```

### 2\. Remove Duplicates (Shell)

Optimized for speed on Linux/macOS environments:

```bash
chmod +x remove_duplicates.sh
./remove_duplicates.sh /path/to/directory
```

### 3\. Rename Whitespace (Shell)

Standardize your filenames instantly:

```bash
chmod +x rename_whitespace.sh
./rename_whitespace.sh /path/to/directory
```

-----

## 💡 Examples

**Clean up a Documents folder:**

```bash
python duplicate_cleaner.py ~/Documents
```

**Optimize a Photo library:**

```bash
./remove_duplicates.sh ~/Pictures/Export
```

**Sanitize a Music library for web-server hosting:**

```bash
./rename_whitespace.sh ~/Music/Library
```

-----

## 🤝 Contributing

Contributions are welcome\! If you have ideas for new features or optimizations:

1.  Fork the repository.
2.  Create your feature branch.
3.  Submit a pull request with a detailed description of your changes.

## 📄 License

This project is licensed under the **MIT License**. See the [LICENSE](https://www.google.com/search?q=LICENSE) file for details.
