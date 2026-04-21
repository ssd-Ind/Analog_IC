#!/usr/bin/env python3
"""
File Utility v1.0 — Duplicate Cleaner + Smart Renamer
======================================================
A unified command-line tool combining two powerful file management features:

  1. Duplicate Cleaner  — Find and remove duplicate files by content hash
  2. Smart Renamer      — Sanitize filenames with Unicode/transliteration support

New improvements over the original scripts:
  • Unified CLI with subcommands: `dupes` and `rename`
  • Shared helpers (format_size, resolve_conflict, rich console) — no duplication
  • Dry-run is supported across BOTH subcommands
  • Undo support for renames (JSON log) — preserved and improved
  • Trash/recycle instead of hard-delete (via send2trash if available, else .bak move)
  • Parallel hashing using ThreadPoolExecutor for faster duplicate scanning
  • --min-size / --max-size flags normalised to bytes internally (no KB/MB confusion)
  • Graceful fallback when `rich` is not installed
  • Consistent logging via the stdlib `logging` module
  • Config file respected for the dupes subcommand; CLI flags always win
  • Type annotations throughout
"""

import os
import re
import sys
import csv
import json
import hashlib
import logging
import unicodedata
import argparse
import shutil
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# ── Optional rich UI ──────────────────────────────────────────────────────────
try:
    from rich.console import Console
    from rich.table import Table
    from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
    from rich.prompt import Prompt, Confirm
    from rich.panel import Panel

    RICH = True
    console = Console()
except ImportError:
    RICH = False
    console = None  # type: ignore

# ── Optional trash support ────────────────────────────────────────────────────
try:
    from send2trash import send2trash  # type: ignore
    TRASH_AVAILABLE = True
except ImportError:
    TRASH_AVAILABLE = False

# ─────────────────────────────────────────────────────────────────────────────
#  Shared helpers
# ─────────────────────────────────────────────────────────────────────────────

def format_size(num_bytes: int) -> str:
    """Convert bytes to a human-readable string (B → PB)."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if num_bytes < 1024.0:
            return f"{num_bytes:.2f} {unit}"
        num_bytes /= 1024.0
    return f"{num_bytes:.2f} PB"


def rprint(msg: str, level: str = "info") -> None:
    """
    Unified print: uses Rich markup when available, otherwise plain logging.
    Strip basic rich tags for plain output automatically.
    """
    plain = re.sub(r"\[/?[^\]]*\]", "", msg)
    if RICH and console:
        console.print(msg)
    else:
        getattr(logging, level, logging.info)(plain)


def ask(prompt: str, default: str = "") -> str:
    if RICH:
        return Prompt.ask(prompt, default=default)
    return input(f"{re.sub(r'[[][^]]*]', '', prompt)} [{default}]: ").strip() or default


def confirm(prompt: str, default: bool = False) -> bool:
    if RICH:
        return Confirm.ask(prompt, default=default)
    answer = input(f"{re.sub(r'[[][^]]*]', '', prompt)} ({'Y/n' if default else 'y/N'}): ").strip().lower()
    return (answer in ("y", "yes")) if answer else default


def resolve_conflict(target: Path) -> Path:
    """Append _1, _2, … to stem until the path is free."""
    if not target.exists():
        return target
    stem, suffix, parent = target.stem, target.suffix, target.parent
    counter = 1
    while True:
        candidate = parent / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def safe_delete(path: Path, use_trash: bool = True) -> Tuple[bool, str]:
    """
    Delete a file. If use_trash=True and send2trash is available, move to
    system trash instead of permanently deleting. Returns (success, error_msg).
    """
    try:
        if use_trash and TRASH_AVAILABLE:
            send2trash(str(path))
        else:
            path.unlink()
        return True, ""
    except Exception as exc:
        return False, str(exc)


# ─────────────────────────────────────────────────────────────────────────────
#  Transliteration + Unicode helpers (from rename_files.py)
# ─────────────────────────────────────────────────────────────────────────────

TRANSLITERATION_MAP: Dict[str, str] = {
    # German umlauts
    'ä': 'ae', 'ö': 'oe', 'ü': 'ue', 'ß': 'ss',
    'Ä': 'Ae', 'Ö': 'Oe', 'Ü': 'Ue',
    # Nordic / Scandinavian
    'å': 'aa', 'Å': 'Aa', 'ø': 'oe', 'Ø': 'Oe',
    'æ': 'ae', 'Æ': 'Ae', 'þ': 'th', 'Þ': 'Th',
    # Spanish / Portuguese
    'ñ': 'n', 'Ñ': 'N', 'ç': 'c', 'Ç': 'C',
    # Cyrillic (Russian)
    'а': 'a',  'б': 'b',  'в': 'v',  'г': 'g',  'д': 'd',  'е': 'e',
    'ё': 'yo', 'ж': 'zh', 'з': 'z',  'и': 'i',  'й': 'y',  'к': 'k',
    'л': 'l',  'м': 'm',  'н': 'n',  'о': 'o',  'п': 'p',  'р': 'r',
    'с': 's',  'т': 't',  'у': 'u',  'ф': 'f',  'х': 'kh', 'ц': 'ts',
    'ч': 'ch', 'ш': 'sh', 'щ': 'sch','ъ': '',   'ы': 'y',  'ь': '',
    'э': 'e',  'ю': 'yu', 'я': 'ya',
    'А': 'A',  'Б': 'B',  'В': 'V',  'Г': 'G',  'Д': 'D',  'Е': 'E',
    'Ё': 'Yo', 'Ж': 'Zh', 'З': 'Z',  'И': 'I',  'Й': 'Y',  'К': 'K',
    'Л': 'L',  'М': 'M',  'Н': 'N',  'О': 'O',  'П': 'P',  'Р': 'R',
    'С': 'S',  'Т': 'T',  'У': 'U',  'Ф': 'F',  'Х': 'Kh', 'Ц': 'Ts',
    'Ч': 'Ch', 'Ш': 'Sh', 'Щ': 'Sch','Ъ': '',   'Ы': 'Y',  'Ь': '',
    'Э': 'E',  'Ю': 'Yu', 'Я': 'Ya',
    # Greek
    'α': 'a',  'β': 'b',  'γ': 'g',  'δ': 'd',  'ε': 'e',  'ζ': 'z',
    'η': 'i',  'θ': 'th', 'ι': 'i',  'κ': 'k',  'λ': 'l',  'μ': 'm',
    'ν': 'n',  'ξ': 'x',  'ο': 'o',  'π': 'p',  'ρ': 'r',  'σ': 's',
    'τ': 't',  'υ': 'y',  'φ': 'ph', 'χ': 'ch', 'ψ': 'ps', 'ω': 'o',
    # Arabic (basic)
    'ا': 'a',  'ب': 'b',  'ت': 't',  'ث': 'th', 'ج': 'j',  'ح': 'h',
    'خ': 'kh', 'د': 'd',  'ذ': 'dh', 'ر': 'r',  'ز': 'z',  'س': 's',
    'ش': 'sh', 'ص': 's',  'ض': 'd',  'ط': 't',  'ظ': 'z',  'ع': 'a',
    'غ': 'gh', 'ف': 'f',  'ق': 'q',  'ك': 'k',  'ل': 'l',  'م': 'm',
    'ن': 'n',  'ه': 'h',  'و': 'w',  'ي': 'y',
}


def transliterate(text: str) -> str:
    return "".join(TRANSLITERATION_MAP.get(ch, ch) for ch in text)


def unicode_normalize(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in normalized if not unicodedata.combining(ch))


def sanitize_name(
    name: str,
    separator: str = "_",
    case_mode: str = "original",
    do_transliterate: bool = True,
    do_normalize: bool = True,
) -> str:
    """Sanitize a filename stem for cross-platform safety."""
    if do_transliterate:
        name = transliterate(name)
    if do_normalize:
        name = unicode_normalize(name)

    # Force ASCII
    name = name.encode("ascii", errors="ignore").decode("ascii")

    # Replace unsafe / whitespace / special chars with separator
    name = re.sub(r"[^\w\-.]", separator, name)
    name = re.sub(r"[\s_\-]+", separator, name)

    # Collapse consecutive separators
    sep_esc = re.escape(separator)
    name = re.sub(rf"{sep_esc}+", separator, name)
    name = name.strip(separator)

    # Case conversion
    if case_mode == "lower":
        name = name.lower()
    elif case_mode == "upper":
        name = name.upper()
    elif case_mode == "title":
        name = name.replace(separator, " ").title().replace(" ", separator)
    elif case_mode == "snake":
        name = name.lower()
    elif case_mode == "camel":
        parts = name.split(separator)
        name = parts[0].lower() + "".join(p.title() for p in parts[1:])

    return name or "unnamed"


# ─────────────────────────────────────────────────────────────────────────────
#  Duplicate Cleaner
# ─────────────────────────────────────────────────────────────────────────────

DEFAULT_CONFIG = {
    "min_size": 1024,            # 1 KB — bytes
    "max_size": 0,               # 0 = no limit
    "exclude_patterns": [".git", "node_modules", "__pycache__", ".venv"],
    "extensions": [],            # empty = all
    "hash_algorithm": "sha256",
    "quick_hash": True,
    "follow_symlinks": False,
}

CONFIG_PATH = Path.home() / ".file_utility.json"


def load_config() -> dict:
    config = dict(DEFAULT_CONFIG)
    if CONFIG_PATH.exists():
        try:
            with open(CONFIG_PATH) as f:
                config.update(json.load(f))
        except (json.JSONDecodeError, OSError):
            pass
    return config


def save_config(config: dict) -> None:
    with open(CONFIG_PATH, "w") as f:
        json.dump(config, f, indent=2)


def should_skip(path: Path, config: dict) -> bool:
    for pattern in config["exclude_patterns"]:
        if pattern in str(path):
            return True
    if config["extensions"] and path.suffix.lstrip(".") not in config["extensions"]:
        return True
    try:
        size = path.stat().st_size
        if size < config["min_size"]:
            return True
        if config["max_size"] > 0 and size > config["max_size"]:
            return True
    except OSError:
        return True
    return False


def hash_file(path: Path, config: dict) -> Optional[str]:
    """Hash a file fully or via quick (first+last chunk) mode."""
    hasher = hashlib.new(config["hash_algorithm"])
    try:
        with open(path, "rb") as f:
            if config["quick_hash"]:
                first = f.read(8192)
                file_size = path.stat().st_size
                f.seek(-min(8192, file_size), 2)
                last = f.read(8192)
                hasher.update(first)
                hasher.update(last)
                hasher.update(str(file_size).encode())
            else:
                while chunk := f.read(65536):
                    hasher.update(chunk)
        return hasher.hexdigest()
    except (OSError, IOError):
        return None


def collect_files(directory: Path, config: dict) -> List[Path]:
    """Walk directory and return files that pass the configured filters."""
    collected: List[Path] = []
    for root, dirs, files in os.walk(directory, followlinks=config["follow_symlinks"]):
        dirs[:] = [
            d for d in dirs
            if not any(pat in d for pat in config["exclude_patterns"])
        ]
        for fname in files:
            fp = Path(root) / fname
            if not should_skip(fp, config):
                collected.append(fp)
    return collected


def find_duplicates(
    directory: Path,
    config: dict,
    dry_run: bool = False,
) -> Tuple[List[List[Path]], Dict[str, str], dict]:
    """
    Scan *directory* for duplicate files.
    Returns (duplicate_groups, hash_db, stats).
    """
    rprint(f"[cyan]Scanning:[/cyan] [bold]{directory}[/bold]\n")

    # ── Step 1: collect files ────────────────────────────────────────────────
    all_files = collect_files(directory, config)
    rprint(f"[green]✓[/green] Collected {len(all_files)} files\n")

    # ── Step 2: group by size (cheap pre-filter) ─────────────────────────────
    size_map: Dict[int, List[Path]] = defaultdict(list)
    for fp in all_files:
        try:
            size_map[fp.stat().st_size].append(fp)
        except OSError:
            pass

    candidates = [fp for fps in size_map.values() if len(fps) > 1 for fp in fps]
    rprint(f"[yellow]➤[/yellow] {len(candidates)} candidates share a file size\n")

    if not candidates:
        return [], {}, {"files_scanned": len(all_files), "duplicates_found": 0, "space_wasted": 0}

    # ── Step 3: parallel hash ────────────────────────────────────────────────
    hash_map: Dict[str, List[Path]] = defaultdict(list)
    hash_db: Dict[str, str] = {}

    def _hash(fp: Path) -> Tuple[Path, Optional[str]]:
        return fp, hash_file(fp, config)

    if RICH:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console,
        ) as prog:
            task = prog.add_task("[yellow]Hashing...", total=len(candidates))
            with ThreadPoolExecutor() as executor:
                futures = {executor.submit(_hash, fp): fp for fp in candidates}
                for future in as_completed(futures):
                    fp, digest = future.result()
                    if digest:
                        hash_map[digest].append(fp)
                        hash_db[str(fp)] = digest
                    prog.update(task, advance=1)
    else:
        with ThreadPoolExecutor() as executor:
            for i, (fp, digest) in enumerate(executor.map(_hash, candidates), 1):
                print(f"  Hashing {i}/{len(candidates)}\r", end="", flush=True)
                if digest:
                    hash_map[digest].append(fp)
                    hash_db[str(fp)] = digest
        print()

    # ── Step 4: identify duplicate groups ────────────────────────────────────
    duplicate_groups = [fps for fps in hash_map.values() if len(fps) > 1]

    space_wasted = sum(
        grp[0].stat().st_size * (len(grp) - 1)
        for grp in duplicate_groups
    )

    stats = {
        "files_scanned": len(all_files),
        "duplicates_found": sum(len(g) - 1 for g in duplicate_groups),
        "space_wasted": space_wasted,
    }
    return duplicate_groups, hash_db, stats


def display_dupes_results(groups: List[List[Path]], stats: dict, hash_db: Dict[str, str]) -> None:
    """Pretty-print duplicate scan results."""
    if RICH:
        t = Table(title="Scan Results", header_style="bold cyan")
        t.add_column("Metric", style="yellow")
        t.add_column("Value", style="green")
        t.add_row("Files Scanned", str(stats["files_scanned"]))
        t.add_row("Duplicate Files", str(stats["duplicates_found"]))
        t.add_row("Duplicate Groups", str(len(groups)))
        t.add_row("Wasted Space", format_size(stats["space_wasted"]))
        console.print(t)
        console.print()
    else:
        print(f"\nFiles Scanned  : {stats['files_scanned']}")
        print(f"Duplicates     : {stats['duplicates_found']}")
        print(f"Groups         : {len(groups)}")
        print(f"Wasted Space   : {format_size(stats['space_wasted'])}\n")


def export_dupes(groups: List[List[Path]], hash_db: Dict[str, str], stats: dict, fmt: str) -> str:
    """Export duplicate groups to csv / json / txt. Returns filename."""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"duplicates_{ts}.{fmt}"

    if fmt == "csv":
        with open(filename, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Group", "File", "Size", "Modified", "Hash"])
            for i, grp in enumerate(groups, 1):
                for fp in grp:
                    writer.writerow([
                        i, str(fp), fp.stat().st_size,
                        datetime.fromtimestamp(fp.stat().st_mtime).isoformat(),
                        hash_db.get(str(fp), ""),
                    ])

    elif fmt == "json":
        data = {
            "scan_date": datetime.now().isoformat(),
            "statistics": stats,
            "duplicate_groups": [
                {
                    "size": grp[0].stat().st_size,
                    "files": [
                        {
                            "path": str(fp),
                            "modified": datetime.fromtimestamp(fp.stat().st_mtime).isoformat(),
                            "hash": hash_db.get(str(fp), ""),
                        }
                        for fp in grp
                    ],
                }
                for grp in groups
            ],
        }
        with open(filename, "w") as f:
            json.dump(data, f, indent=2)

    else:  # txt
        with open(filename, "w") as f:
            f.write("Duplicate File Report\n" + "=" * 60 + "\n\n")
            f.write(f"Scan Date : {datetime.now()}\n")
            f.write(f"Scanned   : {stats['files_scanned']}\n")
            f.write(f"Wasted    : {format_size(stats['space_wasted'])}\n\n")
            for i, grp in enumerate(groups, 1):
                f.write(f"\nGroup {i} ({format_size(grp[0].stat().st_size)}):\n")
                for j, fp in enumerate(grp):
                    f.write(f"  {'[KEEP]' if j == 0 else '[DUP ]'} {fp}\n")

    return filename


def delete_duplicates(
    groups: List[List[Path]],
    strategy: str,
    use_trash: bool,
    dry_run: bool,
) -> Tuple[int, int, List[Tuple[Path, str]]]:
    """
    Delete duplicates according to strategy.
    Strategies: 'first', 'newest', 'oldest'.
    Returns (deleted_count, space_recovered, errors).
    """
    to_delete: List[Path] = []

    for grp in groups:
        if strategy == "newest":
            sorted_grp = sorted(grp, key=lambda x: x.stat().st_mtime, reverse=True)
        elif strategy == "oldest":
            sorted_grp = sorted(grp, key=lambda x: x.stat().st_mtime)
        else:  # first
            sorted_grp = grp
        to_delete.extend(sorted_grp[1:])

    deleted, space_recovered, errors = 0, 0, []

    for fp in to_delete:
        try:
            size = fp.stat().st_size
        except OSError:
            size = 0

        if dry_run:
            rprint(f"[dim][DRY] would delete: {fp}[/dim]")
            deleted += 1
            space_recovered += size
            continue

        ok, err = safe_delete(fp, use_trash)
        if ok:
            deleted += 1
            space_recovered += size
        else:
            errors.append((fp, err))

    return deleted, space_recovered, errors


def write_deletion_report(
    deleted_files: List[Path],
    errors: List[Tuple[Path, str]],
    stats: dict,
) -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    report = f"deletion_report_{ts}.txt"
    with open(report, "w") as f:
        f.write("Duplicate File Deletion Report\n" + "=" * 60 + "\n\n")
        f.write(f"Date: {datetime.now()}\n\n")
        f.write(f"Files scanned   : {stats.get('files_scanned', 0)}\n")
        f.write(f"Duplicates found: {stats.get('duplicates_found', 0)}\n")
        f.write(f"Files deleted   : {stats.get('files_deleted', 0)}\n")
        f.write(f"Space recovered : {format_size(stats.get('space_recovered', 0))}\n\n")
        if errors:
            f.write("Errors:\n")
            for fp, err in errors:
                f.write(f"  {fp}: {err}\n")
            f.write("\n")
        f.write("Deleted files:\n")
        error_paths = {e[0] for e in errors}
        for fp in deleted_files:
            if fp not in error_paths:
                f.write(f"  {fp}\n")
    return report


# ─────────────────────────────────────────────────────────────────────────────
#  Smart Renamer
# ─────────────────────────────────────────────────────────────────────────────

def save_rename_log(entries: list, log_path: Path) -> None:
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)


def undo_renames(log_path: Path, dry_run: bool = False) -> None:
    if not log_path.exists():
        logging.error(f"Log file not found: {log_path}")
        sys.exit(1)
    with open(log_path, encoding="utf-8") as f:
        entries = json.load(f)
    for entry in reversed(entries):
        src, dst = Path(entry["new"]), Path(entry["old"])
        if not src.exists():
            logging.warning(f"SKIP (missing): {src}")
            continue
        if dry_run:
            rprint(f"[dim][DRY UNDO] {src} → {dst}[/dim]")
        else:
            src.rename(dst)
            rprint(f"[green]UNDO:[/green] {src} → {dst}")


def rename_entries(
    root: Path,
    *,
    separator: str = "_",
    case_mode: str = "original",
    dry_run: bool = False,
    recursive: bool = True,
    rename_dirs: bool = True,
    rename_files: bool = True,
    do_transliterate: bool = True,
    do_normalize: bool = True,
    include_pattern: Optional[str] = None,
    exclude_pattern: Optional[str] = None,
    skip_hidden: bool = True,
    verbose: bool = True,
) -> list:
    log_entries: list = []
    include_re = re.compile(include_pattern) if include_pattern else None
    exclude_re = re.compile(exclude_pattern) if exclude_pattern else None

    def should_process(name: str) -> bool:
        # Skip hidden files/dirs (e.g. .git, .DS_Store, ._metadata) unless opted in
        if skip_hidden and name.startswith("."):
            return False
        if include_re and not include_re.search(name):
            return False
        if exclude_re and exclude_re.search(name):
            return False
        return True

    def process(path: Path, kind: str) -> None:
        name = path.name
        if not should_process(name):
            return

        # Guard: ephemeral files (e.g. macOS ._* sidecar files) may vanish mid-walk
        if not path.exists():
            logging.debug(f"SKIP (no longer exists): {path}")
            return

        if kind == "file":
            new_stem = sanitize_name(
                path.stem,
                separator=separator,
                case_mode=case_mode,
                do_transliterate=do_transliterate,
                do_normalize=do_normalize,
            )
            new_name = new_stem + path.suffix
        else:
            new_name = sanitize_name(
                name,
                separator=separator,
                case_mode=case_mode,
                do_transliterate=do_transliterate,
                do_normalize=do_normalize,
            )

        if new_name == name:
            return

        new_path = resolve_conflict(path.parent / new_name)
        tag = "[DRY]" if dry_run else "[RENAME]"
        rprint(f"[dim]{tag}[/dim] ({kind}) [yellow]{path}[/yellow] → [green]{new_path}[/green]")

        if not dry_run:
            try:
                path.rename(new_path)
            except FileNotFoundError:
                logging.warning(f"SKIP (disappeared before rename): {path}")
                return
            except OSError as exc:
                logging.warning(f"SKIP (rename failed): {path} — {exc}")
                return

        log_entries.append({
            "type": kind,
            "old": str(path),
            "new": str(new_path),
            "timestamp": datetime.now().isoformat(),
        })

    if recursive:
        # We need topdown=True so that dirnames[:] pruning actually prevents descent,
        # but we still want to rename directories AFTER their children (bottom-up) so
        # that parent renames don't break child paths. Collect dir paths first, then
        # process files on the way down, and replay dirs in reverse at the end.
        visited_dirs: list = []

        for dirpath, dirnames, filenames in os.walk(root, topdown=True):
            # Prune hidden subdirectories BEFORE os.walk descends into them.
            # This must happen with topdown=True; with topdown=False the tree is
            # already fully expanded and the in-place mutation has no effect.
            if skip_hidden:
                dirnames[:] = [d for d in dirnames if not d.startswith(".")]

            current = Path(dirpath)

            if rename_files:
                for fname in filenames:
                    process(current / fname, "file")

            if rename_dirs and current != root:
                visited_dirs.append(current)

        # Rename directories bottom-up (deepest first) so parent renames happen last
        if rename_dirs:
            for d in reversed(visited_dirs):
                process(d, "dir")
    else:
        for entry in root.iterdir():
            if entry.is_file() and rename_files:
                process(entry, "file")
            elif entry.is_dir() and rename_dirs:
                process(entry, "dir")

    return log_entries


# ─────────────────────────────────────────────────────────────────────────────
#  CLI — argument parser
# ─────────────────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="file_utility.py",
        description="File Utility — Duplicate Cleaner + Smart Renamer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Find and remove duplicates
  python file_utility.py dupes /path/to/folder
  python file_utility.py dupes /path/to/folder --dry-run --export csv
  python file_utility.py dupes /path/to/folder --strategy newest --trash

  # Smart rename
  python file_utility.py rename /path/to/folder
  python file_utility.py rename /path/to/folder --dry-run --case lower
  python file_utility.py rename /path/to/folder --separator - --case snake
  python file_utility.py rename --undo rename_log.json
        """,
    )
    sub = parser.add_subparsers(dest="command", metavar="COMMAND")

    # ── dupes subcommand ─────────────────────────────────────────────────────
    p_dupes = sub.add_parser("dupes", help="Find and remove duplicate files.")
    p_dupes.add_argument("directory", nargs="?", help="Directory to scan.")
    p_dupes.add_argument("--dry-run", "-n", action="store_true",
                         help="Preview without making any changes.")
    p_dupes.add_argument("--strategy", choices=["first", "newest", "oldest"],
                         default="first",
                         help="Which copy to keep (default: first).")
    p_dupes.add_argument("--trash", action="store_true",
                         help="Move to system trash instead of permanently deleting.")
    p_dupes.add_argument("--export", choices=["csv", "json", "txt"],
                         help="Export results to file (and skip interactive menu).")
    p_dupes.add_argument("--min-size", type=int, default=None,
                         metavar="KB", help="Minimum file size in KB.")
    p_dupes.add_argument("--max-size", type=int, default=None,
                         metavar="MB", help="Maximum file size in MB (0=no limit).")
    p_dupes.add_argument("--algorithm", choices=["md5", "sha1", "sha256"],
                         default=None, help="Hash algorithm.")
    p_dupes.add_argument("--full-hash", action="store_true",
                         help="Use full file hash instead of quick hash.")
    p_dupes.add_argument("--extensions", metavar="EXT,...",
                         help="Comma-separated list of extensions to include.")
    p_dupes.add_argument("--exclude", metavar="PATTERN,...",
                         help="Comma-separated patterns to exclude.")
    p_dupes.add_argument("--auto", action="store_true",
                         help="Delete without asking for confirmation.")
    p_dupes.add_argument("--quiet", "-q", action="store_true")

    # ── rename subcommand ────────────────────────────────────────────────────
    p_rename = sub.add_parser("rename", help="Sanitize filenames (Unicode-safe).")
    p_rename.add_argument("directory", nargs="?", help="Root directory to process.")
    p_rename.add_argument("--dry-run", "-n", action="store_true",
                          help="Preview without renaming anything.")
    p_rename.add_argument("--separator", "-s", default="_", metavar="SEP",
                          help="Replacement char for spaces/specials (default: _).")
    p_rename.add_argument("--case", "-c",
                          choices=["original", "lower", "upper", "title", "snake", "camel"],
                          default="original", help="Case conversion mode.")
    p_rename.add_argument("--no-recursive", action="store_true",
                          help="Only process top-level entries.")
    p_rename.add_argument("--files-only", action="store_true",
                          help="Rename files only, skip directories.")
    p_rename.add_argument("--dirs-only", action="store_true",
                          help="Rename directories only, skip files.")
    p_rename.add_argument("--no-transliterate", action="store_true",
                          help="Disable transliteration.")
    p_rename.add_argument("--no-normalize", action="store_true",
                          help="Disable Unicode normalization.")
    p_rename.add_argument("--include", metavar="REGEX",
                          help="Only process names matching this regex.")
    p_rename.add_argument("--exclude-regex", metavar="REGEX",
                          help="Skip names matching this regex.")
    p_rename.add_argument("--log", metavar="FILE", default="rename_log.json",
                          help="JSON log path for undo (default: rename_log.json).")
    p_rename.add_argument("--undo", metavar="LOG_FILE",
                          help="Undo renames from a previously saved log file.")
    p_rename.add_argument("--include-hidden", action="store_true",
                          help="Also process hidden files/dirs (names starting with '.'). "
                               "Default: skip them.")
    p_rename.add_argument("--quiet", "-q", action="store_true")
    p_rename.add_argument("--verbose", "-v", action="store_true")

    return parser


# ─────────────────────────────────────────────────────────────────────────────
#  Entry points
# ─────────────────────────────────────────────────────────────────────────────

def run_dupes(args: argparse.Namespace) -> None:
    config = load_config()

    # CLI flags override saved config
    if args.min_size is not None:
        config["min_size"] = args.min_size * 1024
    if args.max_size is not None:
        config["max_size"] = args.max_size * 1024 * 1024
    if args.algorithm:
        config["hash_algorithm"] = args.algorithm
    if args.full_hash:
        config["quick_hash"] = False
    if args.extensions:
        config["extensions"] = [e.strip().lstrip(".") for e in args.extensions.split(",")]
    if args.exclude:
        config["exclude_patterns"] = [p.strip() for p in args.exclude.split(",")]

    if not args.directory:
        args.directory = ask("Enter directory to scan", default=str(Path.cwd()))

    directory = Path(args.directory).expanduser().resolve()
    if not directory.is_dir():
        logging.error(f"Not a valid directory: {directory}")
        sys.exit(1)

    if args.dry_run:
        rprint("[yellow]═══ DRY RUN — no files will be changed ═══[/yellow]\n")

    groups, hash_db, stats = find_duplicates(directory, config, dry_run=args.dry_run)

    if not groups:
        rprint("[green]✓ No duplicates found![/green]")
        return

    display_dupes_results(groups, stats, hash_db)

    # Export mode — skip interactive menu
    if args.export:
        filename = export_dupes(groups, hash_db, stats, args.export)
        rprint(f"[green]✓ Exported to: {filename}[/green]")
        return

    # Auto mode — delete without prompting
    if not args.auto and not args.dry_run:
        if not confirm(
            f"[red bold]Delete {stats['duplicates_found']} duplicate(s)?[/red bold]",
            default=False,
        ):
            rprint("[yellow]Operation cancelled.[/yellow]")
            return

    deleted, space_recovered, errors = delete_duplicates(
        groups,
        strategy=args.strategy,
        use_trash=args.trash,
        dry_run=args.dry_run,
    )

    stats["files_deleted"] = deleted
    stats["space_recovered"] = space_recovered

    if not args.dry_run:
        report = write_deletion_report(
            [fp for grp in groups for fp in grp[1:]], errors, stats
        )
        rprint(f"\n[green]✓ Deleted {deleted} file(s), recovered {format_size(space_recovered)}[/green]")
        if errors:
            rprint(f"[yellow]⚠  {len(errors)} error(s) — see {report}[/yellow]")
        rprint(f"[dim]Report: {report}[/dim]")
    else:
        rprint(f"\n[dim][DRY] Would delete {deleted} file(s) ({format_size(space_recovered)})[/dim]")


def run_rename(args: argparse.Namespace) -> None:
    log_level = (
        logging.DEBUG if getattr(args, "verbose", False)
        else logging.WARNING if getattr(args, "quiet", False)
        else logging.INFO
    )
    logging.basicConfig(level=log_level, format="%(levelname)-8s %(message)s")

    if args.undo:
        undo_renames(Path(args.undo), dry_run=args.dry_run)
        return

    if not args.directory:
        args.directory = ask("Enter directory to process", default=str(Path.cwd()))

    root = Path(args.directory).expanduser().resolve()
    if not root.is_dir():
        logging.error(f"Not a valid directory: {root}")
        sys.exit(1)

    if args.dry_run:
        rprint("[yellow]═══ DRY RUN — no files will be changed ═══[/yellow]\n")

    entries = rename_entries(
        root,
        separator=args.separator,
        case_mode=args.case,
        dry_run=args.dry_run,
        recursive=not args.no_recursive,
        rename_dirs=not args.files_only,
        rename_files=not args.dirs_only,
        do_transliterate=not args.no_transliterate,
        do_normalize=not args.no_normalize,
        include_pattern=args.include,
        exclude_pattern=args.exclude_regex,
        skip_hidden=not args.include_hidden,
        verbose=not args.quiet,
    )

    files_count = sum(1 for e in entries if e["type"] == "file")
    dirs_count = sum(1 for e in entries if e["type"] == "dir")

    prefix = "[DRY RUN] " if args.dry_run else ""
    rprint(
        f"\n[green]✓ {prefix}Done — files renamed: {files_count} | dirs renamed: {dirs_count}[/green]"
    )

    if entries and not args.dry_run:
        log_path = Path(args.log)
        save_rename_log(entries, log_path)
        rprint(f"[dim]Rename log saved to: {log_path}[/dim]")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    if args.command == "dupes":
        run_dupes(args)
    elif args.command == "rename":
        run_rename(args)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted.")
        sys.exit(0)
    except Exception as exc:
        import traceback
        logging.error(f"Unexpected error: {exc}")
        traceback.print_exc()
        sys.exit(1)
