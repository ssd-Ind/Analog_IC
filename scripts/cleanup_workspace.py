#!/usr/bin/env python3
"""
Cleanup script for Analog IC workspace.
Removes unnecessary files to prepare for GitHub push.
"""

import os
import shutil
import sys

def list_files_to_keep():
    """Return a list of essential files and directories to keep."""
    essential_files = [
        # Core documentation
        "README.md",
        "IMPLEMENTATION_SUMMARY.md",
        
        # Configuration
        "config/environment/setup_env.sh",
        "config/xschem_config/xschemrc",
        
        # Documentation
        "documentation/quick_start_guide.md",
        "documentation/simulation_guide.md",
        "documentation/xschem_tutorial.md",
        "documentation/skywater_pdk_integration.md",
        "documentation/analysis_guide.md",
        "documentation/design_methodologies/analog_ic_design_methodology.md",
        "documentation/troubleshooting/common_issues.md",
        
        # Libraries
        "libraries/spice_models/sky130_custom.lib",
        "libraries/spice_models/basic_components.lib",
        "libraries/spice_models/simple_models.lib",
        "libraries/xschem_symbols/analog_components.sym",
        
        # Scripts (core)
        "scripts/simulation/run_simulation.py",
        "scripts/simulation/interactive_sim_runner.py",
        "scripts/simulation/generate_comprehensive_plots.py",
        "scripts/analysis/analyze_results.py",
        "scripts/analysis/generate_stability_plots.py",
        "scripts/setup/install_macos.sh",
        "scripts/setup/install_ubuntu.sh",
        "scripts/setup/setup_skywater_pdk.sh",
        "scripts/verify_all_scripts.py",
        
        # Templates (essential)
        "templates/amplifier_templates/diff_pair_analysis_sky130_fixed.cir",
        "templates/amplifier_templates/diff_pair_optimized_fixed.cir",
        "templates/amplifier_templates/diff_pair_proper.cir",
        "templates/amplifier_templates/common_source_analysis.cir",
        
        # Projects (example)
        "projects/differential_amplifier_single_ended/README.md",
        "projects/differential_amplifier_single_ended/diff_amp_single_ended_fixed.cir",
        
        # Results (summary only)
        "results/simulation_summary.md",
        "results/final_verification_summary.md",
        "results/final_performance_summary.txt",
    ]
    
    essential_dirs = [
        "config",
        "documentation",
        "libraries",
        "scripts",
        "templates",
        "projects",
        "results/plots",
        "results/stability_plots",
    ]
    
    return essential_files, essential_dirs

def identify_files_to_remove(base_path="."):
    """Identify unnecessary files that can be removed."""
    files_to_remove = []
    
    # Temporary and duplicate files in results
    temp_results = [
        "ac_analysis_report.txt",
        "ac_gain.txt",
        "ac_optimized_fixed.txt",
        "ac_optimized_raw_fixed.txt",
        "ac_optimized_raw.txt",
        "ac_optimized.txt",
        "ac_raw.txt",
        "ac_results_summary.txt",
        "dc_sweep.txt",
        "dc_transfer_optimized_fixed.txt",
        "dc_transfer_optimized.txt",
        "diff_pair_simulation.log",
        "op_point_optimized_fixed.txt",
        "op_point_optimized.txt",
        "script_verification_report.txt",
        "simulation_comprehensive.log",
        "simulation_optimized_fixed.log",
        "simulation_optimized.log",
        "transient_optimized_fixed.txt",
        "transient_optimized.txt",
        "transient.txt",
    ]
    
    # Test files in scripts
    test_files = [
        "scripts/simulation/test_interactive_fixed.py",
        "scripts/simulation/test_interactive_noninteractive.py",
        "scripts/simulation/test_interactive_simple.py",
        "scripts/simulation/test_interactive.py",
        "scripts/simulation/run_skywater_simulation.py",  # duplicate of run_simulation.py
        "scripts/simulation/run_with_plots.py",  # functionality in generate_comprehensive_plots.py
        "scripts/simulation/create_plots_from_log.py",  # functionality in generate_comprehensive_plots.py
        "scripts/analysis/analyze_ac_results.py",
        "scripts/analysis/analyze_optimized_ac.py",
        "scripts/analysis/check_phase_margin.py",
        "scripts/analysis/quick_ac_analysis.py",
        "scripts/analysis/simple_ac_extract.py",
        "scripts/demo_workflow.py",
        "scripts/test_workflow.py",
    ]
    
    # Old circuit files
    old_circuits = [
        "templates/amplifier_templates/diff_pair_analysis.cir",  # uses simple models
        "templates/amplifier_templates/diff_pair_analysis_sky130.cir",  # unfixed version
        "templates/amplifier_templates/diff_pair_analysis_plots.cir",  # duplicate
        "templates/amplifier_templates/diff_pair_comprehensive.cir",  # duplicate
        "templates/amplifier_templates/diff_pair_optimized.cir",  # unfixed version
        "projects/differential_amplifier_single_ended/diff_amp_single_ended.cir",  # unfixed
        "projects/differential_amplifier_single_ended/analyze_results.py",  # duplicate
        "projects/differential_amplifier_single_ended/verification_report.md",  # duplicate
    ]
    
    # System files
    system_files = [
        ".DS_Store",
        "test_report.json",
    ]
    
    # Combine all files to remove
    all_files_to_remove = []
    
    # Add results files
    for f in temp_results:
        path = os.path.join(base_path, "Analog_IC", "results", f)
        if os.path.exists(path):
            all_files_to_remove.append(path)
    
    # Add test files
    for f in test_files:
        path = os.path.join(base_path, "Analog_IC", f)
        if os.path.exists(path):
            all_files_to_remove.append(path)
    
    # Add old circuit files
    for f in old_circuits:
        path = os.path.join(base_path, "Analog_IC", f)
        if os.path.exists(path):
            all_files_to_remove.append(path)
    
    # Add system files
    for f in system_files:
        # Check in Analog_IC root
        path = os.path.join(base_path, "Analog_IC", f)
        if os.path.exists(path):
            all_files_to_remove.append(path)
        
        # Check in subdirectories
        for root, dirs, files in os.walk(os.path.join(base_path, "Analog_IC")):
            if f in files:
                all_files_to_remove.append(os.path.join(root, f))
    
    return all_files_to_remove

def create_clean_results():
    """Create a clean results directory with only essential files."""
    results_dir = "Analog_IC/results"
    
    # Keep these files in results
    keep_in_results = [
        "simulation_summary.md",
        "final_verification_summary.md",
        "final_performance_summary.txt",
        "ac_data.csv",  # needed for stability plots
        "optimized_ac_simple.png",  # example plot
    ]
    
    # Keep plots directories
    plots_dirs = ["plots", "stability_plots"]
    
    # Create clean results
    for item in os.listdir(results_dir):
        item_path = os.path.join(results_dir, item)
        
        if item in keep_in_results:
            continue
        elif item in plots_dirs:
            continue
        elif item.endswith(".png") or item.endswith(".html"):
            continue
        else:
            # Remove file
            if os.path.isfile(item_path):
                print(f"Removing: {item_path}")
                os.remove(item_path)

def main():
    """Main cleanup function."""
    print("=== Analog IC Workspace Cleanup ===")
    print("This script will remove unnecessary files to prepare for GitHub push.")
    print()
    
    # Get user confirmation
    response = input("Continue with cleanup? (y/n): ")
    if response.lower() != 'y':
        print("Cleanup cancelled.")
        return
    
    # Identify files to remove
    files_to_remove = identify_files_to_remove()
    
    print(f"\nFound {len(files_to_remove)} files to remove:")
    for f in files_to_remove[:10]:  # Show first 10
        print(f"  - {os.path.relpath(f)}")
    if len(files_to_remove) > 10:
        print(f"  ... and {len(files_to_remove) - 10} more")
    
    # Remove files
    removed_count = 0
    for file_path in files_to_remove:
        try:
            if os.path.isfile(file_path):
                os.remove(file_path)
                removed_count += 1
            elif os.path.isdir(file_path):
                shutil.rmtree(file_path)
                removed_count += 1
        except Exception as e:
            print(f"Error removing {file_path}: {e}")
    
    # Clean up results directory
    create_clean_results()
    
    print(f"\nCleanup completed:")
    print(f"- Removed {removed_count} files")
    print(f"- Kept all essential documentation, scripts, and templates")
    print(f"- Results directory cleaned (kept summary files and plots)")
    
    # Create .gitignore if not exists
    gitignore_path = "Analog_IC/.gitignore"
    if not os.path.exists(gitignore_path):
        with open(gitignore_path, "w") as f:
            f.write("""# Git ignore for Analog IC workspace

# Temporary simulation files
*.log
*.raw
*.txt
*.csv

# Python cache
__pycache__/
*.pyc

# System files
.DS_Store
Thumbs.db

# Results (except summaries)
results/*.txt
results/*.log
results/*.csv
!results/simulation_summary.md
!results/final_verification_summary.md
!results/final_performance_summary.txt

# Backup files
*~
*.bak

# IDE files
.vscode/
.idea/
*.swp
""")
        print(f"- Created {gitignore_path}")
    
    print("\nWorkspace is now ready for GitHub push.")

if __name__ == "__main__":
    main()