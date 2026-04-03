# 📂 File Management Toolkit

A specialized suite of Bash utilities engineered for high-performance file organization and disk space optimization. This toolkit provides a streamlined, command-line interface for managing messy directories and eliminating redundant data with cryptographic precision.

---

## ⚡ Core Utilities

### 🔍 Duplicate Cleaner (`remove_duplicates.sh`)
An advanced, multi-stage cleanup engine designed to recover storage space by identifying and purging identical files.

* **Intelligent Scanning**: Efficiently traverses a target directory of your choice, whether selected from a home-directory list or a manual path.
* **Dual-Layer Verification**:
    * **Phase 1**: Rapidly filters files by size to identify potential candidates.
    * **Phase 2**: Conducts parallelized **SHA-256 hashing**—utilizing your system's full CPU core count—to confirm content identity with zero false positives.
* **Safety Protocol**: Operates on a "Confirm-Before-Delete" basis and generates comprehensive reports (`duplicate_report.txt` and `hash_table_report.txt`) for a full audit trail of recovered bytes.

### 🛠 Whitespace Sanitizer (`rename_whitespace.sh`)
A utility focused on system compatibility, converting cumbersome file names into terminal-friendly formats.

* **Recursive Renaming**: Deep-scans directories to locate files and folders containing spaces.
* **Standardization**: Automatically transforms spaces into underscores (`_`), ensuring your files remain compatible with scripts and web servers.
* **Depth-First Logic**: Employs a depth-first search strategy to rename subdirectories safely without losing the path to nested files.

---

## 🛠 Deployment

### 1. Initialization
Clone the repository and enter the environment:
```bash
git clone https://github.com/ssd-Ind/file_management.git
cd file_management
```

### 2. Authorization
Grant execution permissions to the toolkit:
```bash
chmod +x remove_duplicates.sh rename_whitespace.sh
```

### 3. Execution
Launch the desired module directly from your terminal:
```bash
./remove_duplicates.sh
```

---

## ⚠️ Operation Warning
> **Caution**: These tools perform bulk file operations. It is strongly recommended to verify your targets and maintain a current backup before initiating mass deletion or renaming sequences.
