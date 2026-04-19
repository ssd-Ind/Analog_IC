#!/usr/bin/env python3
"""
Interactive SPICE Simulation Runner
Allows users to select analyses and configure parameters interactively
"""

import os
import sys
import subprocess
import tempfile
import json
import argparse
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

class InteractiveSimRunner:
    """Interactive SPICE simulation runner with configurable analyses."""
    
    def __init__(self):
        self.ngspice_path = "ngspice"
        self.workspace_root = Path(os.getcwd())
        self.results_dir = self.workspace_root / "Analog_IC" / "results"
        self.results_dir.mkdir(exist_ok=True)
        
        # Analysis templates
        self.analysis_templates = {
            "dc": {
                "name": "DC Operating Point",
                "description": "Calculate DC operating point of circuit",
                "command": ".op",
                "parameters": []
            },
            "dc_sweep": {
                "name": "DC Sweep",
                "description": "Sweep a voltage source or parameter",
                "command": ".dc {source} {start} {stop} {step}",
                "parameters": [
                    {"name": "source", "type": "str", "default": "V1", "prompt": "Source to sweep (e.g., V1): "},
                    {"name": "start", "type": "float", "default": 0.0, "prompt": "Start value: "},
                    {"name": "stop", "type": "float", "default": 1.8, "prompt": "Stop value: "},
                    {"name": "step", "type": "float", "default": 0.01, "prompt": "Step size: "}
                ]
            },
            "ac": {
                "name": "AC Analysis",
                "description": "Frequency response analysis",
                "command": ".ac {sweep_type} {points} {fstart} {fstop}",
                "parameters": [
                    {"name": "sweep_type", "type": "str", "default": "dec", "prompt": "Sweep type (dec/lin/oct): "},
                    {"name": "points", "type": "int", "default": 10, "prompt": "Points per decade/octave: "},
                    {"name": "fstart", "type": "float", "default": 1.0, "prompt": "Start frequency (Hz): "},
                    {"name": "fstop", "type": "float", "default": 1e9, "prompt": "Stop frequency (Hz): "}
                ]
            },
            "tran": {
                "name": "Transient Analysis",
                "description": "Time-domain transient analysis",
                "command": ".tran {tstep} {tstop} {tstart} {tmax}",
                "parameters": [
                    {"name": "tstep", "type": "float", "default": 1e-9, "prompt": "Time step (s): "},
                    {"name": "tstop", "type": "float", "default": 1e-6, "prompt": "Stop time (s): "},
                    {"name": "tstart", "type": "float", "default": 0.0, "prompt": "Start time (s): "},
                    {"name": "tmax", "type": "float", "default": 1e-9, "prompt": "Maximum time step (s): "}
                ]
            },
            "noise": {
                "name": "Noise Analysis",
                "description": "Circuit noise analysis",
                "command": ".noise V({output}) {source} {points}",
                "parameters": [
                    {"name": "output", "type": "str", "default": "out", "prompt": "Output node: "},
                    {"name": "source", "type": "str", "default": "V1", "prompt": "Noise source: "},
                    {"name": "points", "type": "int", "default": 10, "prompt": "Points per decade: "}
                ]
            }
        }
    
    def check_ngspice(self):
        """Check if ngspice is available."""
        try:
            result = subprocess.run([self.ngspice_path, "--version"],
                                  capture_output=True, text=True)
            return result.returncode == 0
        except FileNotFoundError:
            return False
    
    def get_user_input(self, prompt, default=None, input_type=str):
        """Get user input with optional default value."""
        if default is not None:
            prompt = f"{prompt} [{default}]: "
        else:
            prompt = f"{prompt}: "
        
        while True:
            try:
                user_input = input(prompt).strip()
                if not user_input and default is not None:
                    return default
                if input_type == float:
                    return float(user_input)
                elif input_type == int:
                    return int(user_input)
                elif input_type == bool:
                    return user_input.lower() in ['y', 'yes', 'true', '1']
                else:
                    return user_input
            except ValueError:
                print(f"Invalid input. Please enter a valid {input_type.__name__}.")
    
    def select_netlist(self):
        """Let user select or enter a netlist file."""
        print("\n" + "="*60)
        print("NETLIST SELECTION")
        print("="*60)
        
        # Look for common netlist locations
        netlist_dirs = [
            self.workspace_root / "Analog_IC" / "templates" / "amplifier_templates",
            self.workspace_root / "Analog_IC" / "projects",
            self.workspace_root / "Analog_IC"
        ]
        
        netlist_files = []
        for netlist_dir in netlist_dirs:
            if netlist_dir.exists():
                for ext in ['.cir', '.sp', '.spice', '.net']:
                    netlist_files.extend(list(netlist_dir.glob(f"*{ext}")))
        
        if netlist_files:
            print("\nAvailable netlist files:")
            for i, netlist in enumerate(netlist_files[:10], 1):
                print(f"  {i}. {netlist.relative_to(self.workspace_root)}")
            print(f"  {len(netlist_files[:10])+1}. Enter custom path")
            
            choice = self.get_user_input(f"Select netlist (1-{len(netlist_files[:10])+1})", default="1", input_type=int)
            
            if choice <= len(netlist_files[:10]):
                return str(netlist_files[choice-1])
        
        # Custom path
        custom_path = self.get_user_input("Enter netlist file path")
        if not Path(custom_path).exists():
            print(f"Error: File '{custom_path}' not found.")
            sys.exit(1)
        return custom_path
    
    def select_analyses(self):
        """Let user select which analyses to perform."""
        print("\n" + "="*60)
        print("ANALYSIS SELECTION")
        print("="*60)
        
        print("\nAvailable analyses:")
        for i, (key, analysis) in enumerate(self.analysis_templates.items(), 1):
            print(f"  {i}. {analysis['name']}: {analysis['description']}")
        
        selected = []
        while True:
            choices = self.get_user_input(
                "Enter analysis numbers (comma-separated, e.g., '1,3,4') or 'all'",
                default="all"
            )
            
            if choices.lower() == 'all':
                selected = list(self.analysis_templates.keys())
                break
            
            try:
                indices = [int(x.strip()) for x in choices.split(',')]
                keys = list(self.analysis_templates.keys())
                selected = [keys[i-1] for i in indices if 1 <= i <= len(keys)]
                if selected:
                    break
                else:
                    print("No valid analyses selected. Please try again.")
            except (ValueError, IndexError):
                print("Invalid input. Please enter numbers like '1,3,4' or 'all'.")
        
        return selected
    
    def configure_analysis(self, analysis_key):
        """Configure parameters for a specific analysis."""
        analysis = self.analysis_templates[analysis_key]
        print(f"\n{'='*40}")
        print(f"Configuring {analysis['name']}")
        print(f"{'='*40}")
        
        params = {}
        for param in analysis['parameters']:
            value = self.get_user_input(
                param['prompt'],
                default=param['default'],
                input_type=param['type']
            )
            params[param['name']] = value
        
        # Generate the SPICE command
        command = analysis['command'].format(**params)
        return command, params
    
    def create_simulation_netlist(self, base_netlist, analysis_commands):
        """Create a temporary netlist with the selected analyses."""
        with open(base_netlist, 'r') as f:
            content = f.read()
        
        # Remove any existing analysis commands
        lines = content.split('\n')
        filtered_lines = []
        for line in lines:
            if not any(line.strip().startswith(cmd) for cmd in ['.op', '.dc', '.ac', '.tran', '.noise', '.control']):
                filtered_lines.append(line)
        
        # Add the new analysis commands
        filtered_lines.extend([''] + analysis_commands + ['', '.end'])
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.cir', delete=False)
        temp_file.write('\n'.join(filtered_lines))
        temp_file.close()
        
        return temp_file.name
    
    def run_simulation(self, netlist_path):
        """Run the simulation using ngspice."""
        print(f"\nRunning simulation: {netlist_path}")
        
        # Create output file
        output_file = self.results_dir / "interactive_simulation.log"
        
        cmd = [self.ngspice_path, "-b", netlist_path]
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=self.workspace_root
            )
            
            with open(output_file, 'w') as f:
                f.write("STDOUT:\n")
                f.write(result.stdout)
                f.write("\n\nSTDERR:\n")
                f.write(result.stderr)
            
            if result.returncode == 0:
                print(f"✅ Simulation completed successfully")
                print(f"📄 Output saved to: {output_file}")
                return result.stdout, result.stderr
            else:
                print(f"❌ Simulation failed with exit code {result.returncode}")
                print(f"📄 Error log: {output_file}")
                return None, result.stderr
                
        except Exception as e:
            print(f"❌ Error running simulation: {e}")
            return None, str(e)
    
    def parse_results(self, output, analyses):
        """Parse simulation results based on analyses performed."""
        results = {}
        
        # Simple parsing for demonstration
        if "ac" in analyses:
            # Look for AC results
            lines = output.split('\n')
            for i, line in enumerate(lines):
                if "freq" in line.lower() and "gain" in line.lower():
                    # Found AC results header
                    results['ac'] = lines[i:i+20]  # First 20 lines of AC data
                    break
        
        if "dc" in analyses or "dc_sweep" in analyses:
            # Look for DC operating point
            lines = output.split('\n')
            dc_results = []
            for line in lines:
                if "node" in line.lower() and "voltage" in line.lower():
                    # Found DC results
                    dc_results.append(line)
            if dc_results:
                results['dc'] = dc_results
        
        return results
    
    def generate_plots(self, results, analyses):
        """Generate plots based on simulation results."""
        plot_dir = self.results_dir / "interactive_plots"
        plot_dir.mkdir(exist_ok=True)
        
        # This is a simplified version - in practice you'd parse raw data files
        print(f"\n📊 Plots will be saved to: {plot_dir}")
        
        # For now, create a simple summary
        summary_file = plot_dir / "simulation_summary.txt"
        with open(summary_file, 'w') as f:
            f.write("Interactive Simulation Summary\n")
            f.write("="*40 + "\n\n")
            f.write(f"Analyses performed: {', '.join(analyses)}\n\n")
            
            for analysis in analyses:
                if analysis in results:
                    f.write(f"{analysis.upper()} Results:\n")
                    for line in results[analysis][:10]:  # First 10 lines
                        f.write(f"  {line}\n")
                    f.write("\n")
        
        print(f"📄 Summary saved to: {summary_file}")
    
    def run_interactive(self):
        """Main interactive runner loop."""
        print("\n" + "="*60)
        print("INTERACTIVE SPICE SIMULATION RUNNER")
        print("="*60)
        
        # Check ngspice
        if not self.check_ngspice():
            print("❌ ngspice not found. Please install ngspice first.")
            sys.exit(1)
        print("✅ ngspice found")
        
        # Select netlist
        netlist_path = self.select_netlist()
        print(f"📄 Selected netlist: {netlist_path}")
        
        # Select analyses
        selected_analyses = self.select_analyses()
        print(f"📊 Selected analyses: {', '.join([self.analysis_templates[a]['name'] for a in selected_analyses])}")
        
        # Configure each analysis
        analysis_commands = []
        analysis_params = {}
        
        for analysis_key in selected_analyses:
            cmd, params = self.configure_analysis(analysis_key)
            analysis_commands.append(cmd)
            analysis_params[analysis_key] = params
            print(f"  {self.analysis_templates[analysis_key]['name']}: {cmd}")
        
        # Create simulation netlist
        print("\nCreating simulation netlist...")
        sim_netlist = self.create_simulation_netlist(netlist_path, analysis_commands)
        print(f"📄 Temporary netlist: {sim_netlist}")
        
        # Run simulation
        stdout, stderr = self.run_simulation(sim_netlist)
        
        if stdout:
            # Parse results
            results = self.parse_results(stdout, selected_analyses)
            
            # Generate plots
            self.generate_plots(results, selected_analyses)
            
            # Clean up temporary file
            try:
                os.unlink(sim_netlist)
            except:
                pass
            
            print("\n" + "="*60)
            print("SIMULATION COMPLETED SUCCESSFULLY")
            print("="*60)
            print(f"\n📁 Results directory: {self.results_dir}")
            print(f"📊 Analysis parameters: {json.dumps(analysis_params, indent=2)}")
            
            if stderr:
                print(f"\n⚠️  Warnings/Errors: {stderr[:500]}...")
        else:
            print("\n❌ Simulation failed. Check the error log for details.")

def main():
    """Main entry point."""
    runner = InteractiveSimRunner()
    runner.run_interactive()

if __name__ == "__main__":
    main()