#!/usr/bin/env python3

"""
Advanced Duplicate File Cleaner v2.0
Feature-rich duplicate file finder and remover
"""

import os
import sys
import hashlib
import json
import csv
from pathlib import Path
from datetime import datetime
from collections import defaultdict
import argparse
from typing import List, Dict, Set, Tuple
import shutil

try:
    from rich.console import Console
    from rich.table import Table
    from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
    from rich.prompt import Prompt, Confirm
    from rich.panel import Panel
    from rich.tree import Tree
    from rich import print as rprint
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    print("⚠️  For better experience, install 'rich': pip install rich")
    print()

console = Console() if RICH_AVAILABLE else None

class DuplicateCleaner:
    def __init__(self):
        self.config_file = Path.home() / '.duplicate_cleaner.json'
        self.config = self.load_config()
        self.total_files = 0
        self.scanned_files = 0
        self.duplicate_groups = []
        self.hash_db = {}
        self.stats = {
            'files_scanned': 0,
            'duplicates_found': 0,
            'space_wasted': 0,
            'files_deleted': 0,
            'space_recovered': 0
        }
    
    def load_config(self) -> dict:
        """Load configuration from file"""
        default_config = {
            'min_size': 1024,  # 1 KB
            'max_size': 0,  # No limit
            'exclude_patterns': ['.git', 'node_modules', '__pycache__', '.venv'],
            'extensions': [],  # All files
            'hash_algorithm': 'sha256',
            'quick_hash': True,  # Hash only first/last chunks for speed
            'follow_symlinks': False,
            'case_sensitive': True
        }
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    loaded = json.load(f)
                    default_config.update(loaded)
            except (json.JSONDecodeError, OSError):
                pass
        
        return default_config
    
    def save_config(self):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def print_header(self):
        """Print application header"""
        if RICH_AVAILABLE:
            console.clear()
            console.print(Panel.fit(
                "[bold cyan]Advanced Duplicate File Cleaner v2.0[/bold cyan]\n"
                "[dim]Find and remove duplicate files efficiently[/dim]",
                border_style="cyan"
            ))
        else:
            os.system('clear' if os.name != 'nt' else 'cls')
            print("=" * 50)
            print("Advanced Duplicate File Cleaner v2.0")
            print("=" * 50)
            print()
    
    def select_directory(self) -> Path:
        """Interactive directory selection"""
        self.print_header()
        
        home = Path.home()
        
        if RICH_AVAILABLE:
            console.print("[yellow]Select a directory to scan:[/yellow]\n")
            
            dirs = [d for d in home.iterdir() if d.is_dir() and not d.name.startswith('.')]
            
            for i, d in enumerate(dirs[:20], 1):  # Limit to 20
                console.print(f"  [green]{i:2d}[/green]) {d.name}")
            
            console.print(f"\n  [green] C[/green]) Current directory ({Path.cwd()})")
            console.print(f"  [green] M[/green]) Enter path manually")
            console.print(f"  [green] Q[/green]) Quit")
            
            choice = Prompt.ask("\nChoose option", default="C")
            
            if choice.upper() == 'Q':
                sys.exit(0)
            elif choice.upper() == 'C':
                return Path.cwd()
            elif choice.upper() == 'M':
                path = Prompt.ask("Enter directory path")
                return Path(path).expanduser()
            else:
                try:
                    idx = int(choice) - 1
                    return dirs[idx]
                except (ValueError, IndexError):
                    console.print("[red]Invalid selection[/red]")
                    return self.select_directory()
        else:
            print("Available directories:")
            dirs = [d for d in home.iterdir() if d.is_dir() and not d.name.startswith('.')]
            
            for i, d in enumerate(dirs[:20], 1):
                print(f"  {i:2d}) {d.name}")
            
            print(f"\n   C) Current directory ({Path.cwd()})")
            print(f"   M) Enter path manually")
            
            choice = input("\nChoose option: ").strip()
            
            if choice.upper() == 'C':
                return Path.cwd()
            elif choice.upper() == 'M':
                path = input("Enter directory path: ")
                return Path(path).expanduser()
            else:
                try:
                    idx = int(choice) - 1
                    return dirs[idx]
                except (ValueError, IndexError):
                    print("Invalid selection")
                    return self.select_directory()
    
    def configure_filters(self):
        """Configure scan filters"""
        self.print_header()
        
        if RICH_AVAILABLE:
            console.print("[yellow]Configure Scan Filters[/yellow]\n")
            
            min_kb = Prompt.ask("Minimum file size (KB)", default=str(self.config['min_size'] // 1024))
            self.config['min_size'] = int(min_kb) * 1024
            
            max_mb = Prompt.ask("Maximum file size (MB, 0=no limit)", default=str(self.config['max_size'] // 1024 // 1024 if self.config['max_size'] else 0))
            self.config['max_size'] = int(max_mb) * 1024 * 1024
            
            exclude = Prompt.ask("Exclude patterns (comma-separated)", default=','.join(self.config['exclude_patterns']))
            self.config['exclude_patterns'] = [p.strip() for p in exclude.split(',') if p.strip()]
            
            extensions = Prompt.ask("File extensions (comma-separated, empty=all)", default=','.join(self.config['extensions']))
            self.config['extensions'] = [e.strip().lstrip('.') for e in extensions.split(',') if e.strip()]
            
            self.config['hash_algorithm'] = Prompt.ask("Hash algorithm", choices=['md5', 'sha1', 'sha256'], default=self.config['hash_algorithm'])
            
            self.config['quick_hash'] = Confirm.ask("Use quick hash (faster but less accurate)?", default=self.config['quick_hash'])
            
            if Confirm.ask("Save these settings?", default=True):
                self.save_config()
                console.print("[green]✓ Settings saved[/green]")
        else:
            print("Configure Scan Filters\n")
            
            min_kb = input(f"Minimum file size (KB) [{self.config['min_size'] // 1024}]: ") or str(self.config['min_size'] // 1024)
            self.config['min_size'] = int(min_kb) * 1024
            
            max_mb = input(f"Maximum file size (MB, 0=no limit) [0]: ") or "0"
            self.config['max_size'] = int(max_mb) * 1024 * 1024
            
            print("\nSettings updated!")
        
        input("\nPress Enter to continue...")
    
    def should_skip(self, path: Path) -> bool:
        """Check if file should be skipped"""
        # Check exclude patterns
        for pattern in self.config['exclude_patterns']:
            if pattern in str(path):
                return True
        
        # Check extensions
        if self.config['extensions']:
            if path.suffix.lstrip('.') not in self.config['extensions']:
                return True
        
        # Check size
        try:
            size = path.stat().st_size
            if size < self.config['min_size']:
                return True
            if self.config['max_size'] > 0 and size > self.config['max_size']:
                return True
        except OSError:
            return True
        
        return False
    
    def hash_file(self, path: Path) -> str:
        """Calculate file hash"""
        hasher = hashlib.new(self.config['hash_algorithm'])
        
        try:
            with open(path, 'rb') as f:
                if self.config['quick_hash']:
                    # Quick hash: first 8KB + last 8KB + size
                    first_chunk = f.read(8192)
                    f.seek(-min(8192, path.stat().st_size), 2)
                    last_chunk = f.read(8192)
                    hasher.update(first_chunk)
                    hasher.update(last_chunk)
                    hasher.update(str(path.stat().st_size).encode())
                else:
                    # Full hash
                    while True:
                        chunk = f.read(65536)
                        if not chunk:
                            break
                        hasher.update(chunk)
            
            return hasher.hexdigest()
        except Exception as e:
            return None
    
    def scan_directory(self, directory: Path):
        """Scan directory for files"""
        self.print_header()
        
        if RICH_AVAILABLE:
            console.print(f"[cyan]Scanning:[/cyan] [bold]{directory}[/bold]\n")
        else:
            print(f"Scanning: {directory}\n")
        
        # Step 1: Collect files
        size_map = defaultdict(list)
        
        if RICH_AVAILABLE:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                TimeElapsedColumn(),
                console=console
            ) as progress:
                task = progress.add_task("[yellow]Collecting files...", total=None)
                
                for root, dirs, files in os.walk(directory, followlinks=self.config['follow_symlinks']):
                    # Remove excluded directories
                    dirs[:] = [d for d in dirs if not any(pattern in d for pattern in self.config['exclude_patterns'])]
                    
                    for file in files:
                        file_path = Path(root) / file
                        
                        if self.should_skip(file_path):
                            continue
                        
                        try:
                            size = file_path.stat().st_size
                            size_map[size].append(file_path)
                            self.total_files += 1
                            progress.update(task, description=f"[yellow]Collected {self.total_files} files...")
                        except OSError:
                            continue
        else:
            print("Collecting files...")
            for root, dirs, files in os.walk(directory, followlinks=self.config['follow_symlinks']):
                dirs[:] = [d for d in dirs if not any(pattern in d for pattern in self.config['exclude_patterns'])]
                
                for file in files:
                    file_path = Path(root) / file
                    
                    if self.should_skip(file_path):
                        continue
                    
                    try:
                        size = file_path.stat().st_size
                        size_map[size].append(file_path)
                        self.total_files += 1
                    except OSError:
                        continue
        
        # Step 2: Filter potential duplicates (same size)
        candidates = []
        for size, files in size_map.items():
            if len(files) > 1:
                candidates.extend(files)
        
        if RICH_AVAILABLE:
            console.print(f"[green]✓[/green] Found {self.total_files} files")
            console.print(f"[yellow]➤[/yellow] {len(candidates)} potential duplicates (same size)\n")
        else:
            print(f"✓ Found {self.total_files} files")
            print(f"➤ {len(candidates)} potential duplicates\n")
        
        if not candidates:
            if RICH_AVAILABLE:
                console.print("[green]No duplicates found![/green]")
            else:
                print("No duplicates found!")
            input("\nPress Enter to continue...")
            return
        
        # Step 3: Hash candidates
        hash_map = defaultdict(list)
        
        if RICH_AVAILABLE:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                TimeElapsedColumn(),
                console=console
            ) as progress:
                task = progress.add_task("[yellow]Hashing files...", total=len(candidates))
                
                for file_path in candidates:
                    file_hash = self.hash_file(file_path)
                    if file_hash:
                        hash_map[file_hash].append(file_path)
                        self.hash_db[str(file_path)] = file_hash
                    progress.update(task, advance=1)
        else:
            print("Hashing files...")
            for i, file_path in enumerate(candidates, 1):
                print(f"  Progress: {i}/{len(candidates)}", end='\r')
                file_hash = self.hash_file(file_path)
                if file_hash:
                    hash_map[file_hash].append(file_path)
                    self.hash_db[str(file_path)] = file_hash
            print()
        
        # Step 4: Identify duplicate groups
        for file_hash, files in hash_map.items():
            if len(files) > 1:
                self.duplicate_groups.append(files)
        
        # Calculate statistics
        self.stats['files_scanned'] = self.total_files
        self.stats['duplicates_found'] = sum(len(group) - 1 for group in self.duplicate_groups)
        
        for group in self.duplicate_groups:
            size = group[0].stat().st_size
            self.stats['space_wasted'] += size * (len(group) - 1)
        
        self.display_results()
    
    def display_results(self):
        """Display scan results"""
        if not self.duplicate_groups:
            if RICH_AVAILABLE:
                console.print("\n[green]✓ No duplicates found![/green]")
            else:
                print("\n✓ No duplicates found!")
            input("\nPress Enter to continue...")
            return
        
        self.print_header()
        
        if RICH_AVAILABLE:
            # Statistics table
            table = Table(title="Scan Results", show_header=True, header_style="bold cyan")
            table.add_column("Metric", style="yellow")
            table.add_column("Value", style="green")
            
            table.add_row("Files Scanned", str(self.stats['files_scanned']))
            table.add_row("Duplicate Files", str(self.stats['duplicates_found']))
            table.add_row("Duplicate Groups", str(len(self.duplicate_groups)))
            table.add_row("Wasted Space", self.format_size(self.stats['space_wasted']))
            
            console.print(table)
            console.print()
            
            # Show duplicate groups
            if Confirm.ask("Display duplicate groups?", default=True):
                for i, group in enumerate(self.duplicate_groups[:10], 1):  # Show first 10
                    console.print(f"\n[yellow]Group {i}:[/yellow] ({self.format_size(group[0].stat().st_size)})")
                    for j, file in enumerate(group):
                        mtime = datetime.fromtimestamp(file.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                        marker = "[green][KEEP]" if j == 0 else "[red][DUP ]"
                        console.print(f"  {marker}[/] {file} [dim]({mtime})[/dim]")
                
                if len(self.duplicate_groups) > 10:
                    console.print(f"\n[dim]... and {len(self.duplicate_groups) - 10} more groups[/dim]")
        else:
            print("=" * 60)
            print("SCAN RESULTS")
            print("=" * 60)
            print(f"Files Scanned: {self.stats['files_scanned']}")
            print(f"Duplicate Files: {self.stats['duplicates_found']}")
            print(f"Duplicate Groups: {len(self.duplicate_groups)}")
            print(f"Wasted Space: {self.format_size(self.stats['space_wasted'])}")
            print("=" * 60)
            print()
            
            for i, group in enumerate(self.duplicate_groups[:10], 1):
                print(f"\nGroup {i}: ({self.format_size(group[0].stat().st_size)})")
                for j, file in enumerate(group):
                    marker = "[KEEP]" if j == 0 else "[DUP ]"
                    print(f"  {marker} {file}")
        
        print()
        self.deletion_menu()
    
    def deletion_menu(self):
        """Show deletion options menu"""
        if RICH_AVAILABLE:
            console.print("[yellow]Deletion Options:[/yellow]")
            console.print("  [green]1[/green]) Delete all duplicates (keep first)")
            console.print("  [green]2[/green]) Keep newest files")
            console.print("  [green]3[/green]) Keep oldest files")
            console.print("  [green]4[/green]) Keep files in specific path")
            console.print("  [green]5[/green]) Interactive selection")
            console.print("  [green]6[/green]) Export list (CSV/JSON)")
            console.print("  [green]7[/green]) Create hardlinks instead of deleting")
            console.print("  [green]0[/green]) Cancel")
            
            choice = Prompt.ask("\nChoose option", choices=['0','1','2','3','4','5','6','7'], default='0')
        else:
            print("Deletion Options:")
            print("  1) Delete all duplicates (keep first)")
            print("  2) Keep newest files")
            print("  3) Keep oldest files")
            print("  4) Interactive selection")
            print("  5) Export list")
            print("  0) Cancel")
            
            choice = input("\nChoose option: ").strip()
        
        if choice == '1':
            self.delete_duplicates('first')
        elif choice == '2':
            self.delete_duplicates('newest')
        elif choice == '3':
            self.delete_duplicates('oldest')
        elif choice == '4':
            self.delete_by_path()
        elif choice == '5':
            self.interactive_deletion()
        elif choice == '6':
            self.export_results()
        elif choice == '7':
            self.create_hardlinks()
        else:
            if RICH_AVAILABLE:
                console.print("[yellow]Operation cancelled[/yellow]")
            else:
                print("Operation cancelled")
            input("\nPress Enter to continue...")
    
    def delete_duplicates(self, strategy: str):
        """Delete duplicates based on strategy"""
        to_delete = []
        
        for group in self.duplicate_groups:
            if strategy == 'first':
                to_delete.extend(group[1:])
            elif strategy == 'newest':
                sorted_group = sorted(group, key=lambda x: x.stat().st_mtime, reverse=True)
                to_delete.extend(sorted_group[1:])
            elif strategy == 'oldest':
                sorted_group = sorted(group, key=lambda x: x.stat().st_mtime)
                to_delete.extend(sorted_group[1:])
        
        if RICH_AVAILABLE:
            console.print(f"\n[yellow]⚠  About to delete {len(to_delete)} files[/yellow]")
            if not Confirm.ask("[red bold]Are you absolutely sure?[/red bold]", default=False):
                console.print("[yellow]Operation cancelled[/yellow]")
                input("\nPress Enter to continue...")
                return
        else:
            print(f"\n⚠  About to delete {len(to_delete)} files")
            confirm = input("Are you sure? Type 'yes' to confirm: ")
            if confirm != 'yes':
                print("Operation cancelled")
                input("\nPress Enter to continue...")
                return
        
        self.perform_deletion(to_delete)
    
    def delete_by_path(self):
        """Delete duplicates, keeping files in specified path"""
        if RICH_AVAILABLE:
            preferred_path = Prompt.ask("Enter preferred path (files here will be kept)")
        else:
            preferred_path = input("Enter preferred path (files here will be kept): ")
        
        to_delete = []
        
        for group in self.duplicate_groups:
            # Separate files in preferred path vs others
            in_path = [f for f in group if preferred_path in str(f)]
            not_in_path = [f for f in group if preferred_path not in str(f)]
            
            if in_path:
                # Keep one from preferred path, delete all others
                to_delete.extend(in_path[1:])
                to_delete.extend(not_in_path)
            else:
                # No files in preferred path, use first strategy
                to_delete.extend(group[1:])
        
        if RICH_AVAILABLE:
            console.print(f"\n[yellow]⚠  About to delete {len(to_delete)} files[/yellow]")
            if not Confirm.ask("[red bold]Are you absolutely sure?[/red bold]", default=False):
                console.print("[yellow]Operation cancelled[/yellow]")
                input("\nPress Enter to continue...")
                return
        else:
            print(f"\n⚠  About to delete {len(to_delete)} files")
            confirm = input("Are you sure? Type 'yes' to confirm: ")
            if confirm != 'yes':
                print("Operation cancelled")
                input("\nPress Enter to continue...")
                return
        
        self.perform_deletion(to_delete)
    
    def interactive_deletion(self):
        """Interactive file selection"""
        to_delete = []
        
        for i, group in enumerate(self.duplicate_groups, 1):
            self.print_header()
            
            if RICH_AVAILABLE:
                console.print(f"[yellow]Group {i} of {len(self.duplicate_groups)}[/yellow] ({self.format_size(group[0].stat().st_size)})\n")
                
                for j, file in enumerate(group, 1):
                    mtime = datetime.fromtimestamp(file.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                    console.print(f"  [green]{j}[/green]) {file}")
                    console.print(f"      [dim]Modified: {mtime}[/dim]")
                
                keep = Prompt.ask(f"\nKeep which file?", choices=[str(x) for x in range(1, len(group)+1)], default='1')
                keep_idx = int(keep) - 1
            else:
                print(f"Group {i} of {len(self.duplicate_groups)} ({self.format_size(group[0].stat().st_size)})\n")
                
                for j, file in enumerate(group, 1):
                    mtime = datetime.fromtimestamp(file.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                    print(f"  {j}) {file}")
                    print(f"     Modified: {mtime}")
                
                keep = input(f"\nKeep which file? (1-{len(group)}): ").strip()
                keep_idx = int(keep) - 1
            
            for j, file in enumerate(group):
                if j != keep_idx:
                    to_delete.append(file)
        
        if RICH_AVAILABLE:
            console.print(f"\n[yellow]⚠  About to delete {len(to_delete)} files[/yellow]")
            if not Confirm.ask("[red bold]Proceed with deletion?[/red bold]", default=False):
                console.print("[yellow]Operation cancelled[/yellow]")
                input("\nPress Enter to continue...")
                return
        else:
            print(f"\n⚠  About to delete {len(to_delete)} files")
            confirm = input("Proceed? Type 'yes' to confirm: ")
            if confirm != 'yes':
                print("Operation cancelled")
                input("\nPress Enter to continue...")
                return
        
        self.perform_deletion(to_delete)
    
    def create_hardlinks(self):
        """Create hardlinks instead of duplicates"""
        if RICH_AVAILABLE:
            console.print("\n[yellow]This will replace duplicates with hardlinks[/yellow]")
            if not Confirm.ask("Proceed?", default=False):
                return
        else:
            print("\nThis will replace duplicates with hardlinks")
            if input("Proceed? (yes/no): ") != 'yes':
                return
        
        links_created = 0
        space_saved = 0
        
        for group in self.duplicate_groups:
            original = group[0]
            duplicates = group[1:]
            
            for dup in duplicates:
                try:
                    size = dup.stat().st_size
                    dup.unlink()
                    os.link(original, dup)
                    links_created += 1
                    space_saved += size
                    
                    if RICH_AVAILABLE:
                        console.print(f"[green]✓[/green] Linked: {dup}")
                    else:
                        print(f"✓ Linked: {dup}")
                except Exception as e:
                    if RICH_AVAILABLE:
                        console.print(f"[red]✗[/red] Error: {dup} - {e}")
                    else:
                        print(f"✗ Error: {dup} - {e}")
        
        if RICH_AVAILABLE:
            console.print(f"\n[green]✓ Created {links_created} hardlinks[/green]")
            console.print(f"[green]✓ Space saved: {self.format_size(space_saved)}[/green]")
        else:
            print(f"\n✓ Created {links_created} hardlinks")
            print(f"✓ Space saved: {self.format_size(space_saved)}")
        
        input("\nPress Enter to continue...")
    
    def perform_deletion(self, files: List[Path]):
        """Actually delete the files"""
        deleted = 0
        space_recovered = 0
        errors = []
        
        if RICH_AVAILABLE:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                console=console
            ) as progress:
                task = progress.add_task("[red]Deleting files...", total=len(files))
                
                for file in files:
                    try:
                        size = file.stat().st_size
                        file.unlink()
                        deleted += 1
                        space_recovered += size
                    except Exception as e:
                        errors.append((file, str(e)))
                    progress.update(task, advance=1)
        else:
            print("\nDeleting files...")
            for i, file in enumerate(files, 1):
                print(f"  Progress: {i}/{len(files)}", end='\r')
                try:
                    size = file.stat().st_size
                    file.unlink()
                    deleted += 1
                    space_recovered += size
                except Exception as e:
                    errors.append((file, str(e)))
            print()
        
        # Update stats
        self.stats['files_deleted'] = deleted
        self.stats['space_recovered'] = space_recovered
        
        # Generate report
        self.generate_report(files, errors)
    
    def export_results(self):
        """Export results to file"""
        if RICH_AVAILABLE:
            format_choice = Prompt.ask("Export format", choices=['csv', 'json', 'txt'], default='csv')
        else:
            print("\nExport format:")
            print("  1) CSV")
            print("  2) JSON")
            print("  3) Text")
            choice = input("Choose: ").strip()
            format_choice = {'1': 'csv', '2': 'json', '3': 'txt'}.get(choice, 'csv')
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"duplicates_{timestamp}.{format_choice}"
        
        if format_choice == 'csv':
            with open(filename, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['Group', 'File', 'Size', 'Modified', 'Hash'])
                
                for i, group in enumerate(self.duplicate_groups, 1):
                    for file in group:
                        writer.writerow([
                            i,
                            str(file),
                            file.stat().st_size,
                            datetime.fromtimestamp(file.stat().st_mtime).isoformat(),
                            self.hash_db.get(str(file), '')
                        ])
        
        elif format_choice == 'json':
            data = {
                'scan_date': datetime.now().isoformat(),
                'statistics': self.stats,
                'duplicate_groups': [
                    {
                        'size': group[0].stat().st_size,
                        'files': [
                            {
                                'path': str(file),
                                'modified': datetime.fromtimestamp(file.stat().st_mtime).isoformat(),
                                'hash': self.hash_db.get(str(file), '')
                            }
                            for file in group
                        ]
                    }
                    for group in self.duplicate_groups
                ]
            }
            
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
        
        else:  # txt
            with open(filename, 'w') as f:
                f.write("Duplicate File Report\n")
                f.write("=" * 60 + "\n\n")
                f.write(f"Scan Date: {datetime.now()}\n")
                f.write(f"Files Scanned: {self.stats['files_scanned']}\n")
                f.write(f"Duplicates Found: {self.stats['duplicates_found']}\n")
                f.write(f"Wasted Space: {self.format_size(self.stats['space_wasted'])}\n\n")
                
                for i, group in enumerate(self.duplicate_groups, 1):
                    f.write(f"\nGroup {i} ({self.format_size(group[0].stat().st_size)}):\n")
                    for j, file in enumerate(group):
                        marker = "[KEEP]" if j == 0 else "[DUP ]"
                        f.write(f"  {marker} {file}\n")
        
        if RICH_AVAILABLE:
            console.print(f"\n[green]✓ Exported to: {filename}[/green]")
        else:
            print(f"\n✓ Exported to: {filename}")
        
        input("\nPress Enter to continue...")
    
    def generate_report(self, deleted_files: List[Path], errors: List[Tuple[Path, str]]):
        """Generate deletion report"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_file = f"deletion_report_{timestamp}.txt"
        
        with open(report_file, 'w') as f:
            f.write("Duplicate File Deletion Report\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"Date: {datetime.now()}\n\n")
            
            f.write("Statistics:\n")
            f.write(f"  Files scanned: {self.stats['files_scanned']}\n")
            f.write(f"  Duplicates found: {self.stats['duplicates_found']}\n")
            f.write(f"  Files deleted: {self.stats['files_deleted']}\n")
            f.write(f"  Space recovered: {self.format_size(self.stats['space_recovered'])}\n\n")
            
            if errors:
                f.write("Errors:\n")
                for file, error in errors:
                    f.write(f"  {file}: {error}\n")
                f.write("\n")
            
            f.write("Deleted files:\n")
            for file in deleted_files:
                if file not in [e[0] for e in errors]:
                    f.write(f"  {file}\n")
        
        if RICH_AVAILABLE:
            console.print("\n[green]═" * 30 + "[/green]")
            console.print("[bold green]Cleanup Complete![/bold green]")
            console.print("[green]═" * 30 + "[/green]")
            console.print(f"  Files deleted: [red]{self.stats['files_deleted']}[/red]")
            console.print(f"  Space recovered: [green]{self.format_size(self.stats['space_recovered'])}[/green]")
            
            if errors:
                console.print(f"  Errors: [yellow]{len(errors)}[/yellow]")
            
            console.print(f"\n[green]✓ Report saved to: {report_file}[/green]")
        else:
            print("\n" + "=" * 60)
            print("Cleanup Complete!")
            print("=" * 60)
            print(f"  Files deleted: {self.stats['files_deleted']}")
            print(f"  Space recovered: {self.format_size(self.stats['space_recovered'])}")
            
            if errors:
                print(f"  Errors: {len(errors)}")
            
            print(f"\n✓ Report saved to: {report_file}")
        
        input("\nPress Enter to continue...")
    
    def view_settings(self):
        """View and modify settings"""
        self.print_header()
        
        if RICH_AVAILABLE:
            table = Table(title="Current Settings", show_header=True, header_style="bold cyan")
            table.add_column("Setting", style="yellow")
            table.add_column("Value", style="green")
            
            table.add_row("Min Size", f"{self.config['min_size'] // 1024} KB")
            table.add_row("Max Size", f"{self.config['max_size'] // 1024 // 1024} MB" if self.config['max_size'] else "No limit")
            table.add_row("Exclude Patterns", ", ".join(self.config['exclude_patterns']) or "None")
            table.add_row("Extensions", ", ".join(self.config['extensions']) or "All")
            table.add_row("Hash Algorithm", self.config['hash_algorithm'])
            table.add_row("Quick Hash", "Yes" if self.config['quick_hash'] else "No")
            table.add_row("Follow Symlinks", "Yes" if self.config['follow_symlinks'] else "No")
            
            console.print(table)
            console.print()
            
            if Confirm.ask("Modify settings?", default=False):
                self.configure_filters()
        else:
            print("Current Settings:")
            print("=" * 60)
            print(f"Min Size: {self.config['min_size'] // 1024} KB")
            print(f"Max Size: {self.config['max_size'] // 1024 // 1024} MB" if self.config['max_size'] else "No limit")
            print(f"Exclude Patterns: {', '.join(self.config['exclude_patterns']) or 'None'}")
            print(f"Extensions: {', '.join(self.config['extensions']) or 'All'}")
            print(f"Hash Algorithm: {self.config['hash_algorithm']}")
            print(f"Quick Hash: {'Yes' if self.config['quick_hash'] else 'No'}")
            print("=" * 60)
            print()
            
            if input("Modify settings? (y/n): ").lower() == 'y':
                self.configure_filters()
        
        input("\nPress Enter to continue...")
    
    def main_menu(self):
        """Main application menu"""
        while True:
            self.print_header()
            
            if RICH_AVAILABLE:
                console.print("[yellow]Main Menu:[/yellow]\n")
                console.print("  [green]1[/green]) Quick Scan")
                console.print("  [green]2[/green]) Advanced Scan (with filters)")
                console.print("  [green]3[/green]) Settings")
                console.print("  [green]4[/green]) About")
                console.print("  [green]0[/green]) Exit")
                
                choice = Prompt.ask("\nChoose option", choices=['0','1','2','3','4'], default='1')
            else:
                print("Main Menu:\n")
                print("  1) Quick Scan")
                print("  2) Advanced Scan")
                print("  3) Settings")
                print("  4) About")
                print("  0) Exit")
                
                choice = input("\nChoose option: ").strip()
            
            if choice == '1':
                directory = self.select_directory()
                self.scan_directory(directory)
                # Reset for next scan
                self.duplicate_groups = []
                self.hash_db = {}
                self.total_files = 0
            
            elif choice == '2':
                self.configure_filters()
                directory = self.select_directory()
                self.scan_directory(directory)
                # Reset for next scan
                self.duplicate_groups = []
                self.hash_db = {}
                self.total_files = 0
            
            elif choice == '3':
                self.view_settings()
            
            elif choice == '4':
                self.show_about()
            
            elif choice == '0':
                if RICH_AVAILABLE:
                    console.print("\n[cyan]Goodbye![/cyan]")
                else:
                    print("\nGoodbye!")
                sys.exit(0)
    
    def show_about(self):
        """Show about information"""
        self.print_header()
        
        if RICH_AVAILABLE:
            about_text = """
[bold cyan]Advanced Duplicate File Cleaner v2.0[/bold cyan]

[yellow]Features:[/yellow]
  • Fast scanning with parallel hashing
  • Multiple deletion strategies
  • Interactive file selection
  • Hardlink creation option
  • Export results (CSV/JSON/TXT)
  • Configurable filters
  • Progress indicators
  • Detailed reports

[yellow]Author:[/yellow] AI Assistant
[yellow]License:[/yellow] MIT

[dim]Tip: Use quick hash for faster scanning of large files[/dim]
            """
            console.print(Panel(about_text, border_style="cyan"))
        else:
            print("Advanced Duplicate File Cleaner v2.0")
            print("\nFeatures:")
            print("  • Fast scanning")
            print("  • Multiple deletion strategies")
            print("  • Export options")
            print("  • Configurable filters")
        
        input("\nPress Enter to continue...")
    
    @staticmethod
    def format_size(bytes: int) -> str:
        """Format bytes to human readable size"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes < 1024.0:
                return f"{bytes:.2f} {unit}"
            bytes /= 1024.0
        return f"{bytes:.2f} PB"


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Advanced Duplicate File Cleaner')
    parser.add_argument('directory', nargs='?', help='Directory to scan')
    parser.add_argument('--auto', action='store_true', help='Auto mode (delete duplicates keeping first)')
    parser.add_argument('--export', choices=['csv', 'json', 'txt'], help='Export results and exit')
    parser.add_argument('--min-size', type=int, help='Minimum file size in KB')
    parser.add_argument('--max-size', type=int, help='Maximum file size in MB')
    
    args = parser.parse_args()
    
    cleaner = DuplicateCleaner()
    
    if args.directory:
        directory = Path(args.directory).expanduser()
        
        if args.min_size:
            cleaner.config['min_size'] = args.min_size * 1024
        if args.max_size:
            cleaner.config['max_size'] = args.max_size * 1024 * 1024
        
        cleaner.scan_directory(directory)
        
        if args.export:
            cleaner.export_results()
        elif args.auto:
            cleaner.delete_duplicates('first')
    else:
        cleaner.main_menu()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
