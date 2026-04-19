#!/usr/bin/env python3
"""
SPICE Simulation Runner for Analog IC Design
Automates running ngspice simulations and collecting results
"""

import os
import sys
import subprocess
import tempfile
import json
import numpy as np
from pathlib import Path
from datetime import datetime

class SpiceSimulator:
    """Class for running and managing SPICE simulations."""
    
    def __init__(self, ngspice_path="ngspice"):
        """
        Initialize the SPICE simulator.
        
        Args:
            ngspice_path: Path to ngspice executable
        """
        self.ngspice_path = ngspice_path
        self.workspace_root = Path(os.environ.get("ANALOG_IC_WORKSPACE", "."))
        self.results_dir = self.workspace_root / "results"
        self.results_dir.mkdir(exist_ok=True)
        
    def check_ngspice(self):
        """Check if ngspice is available."""
        try:
            result = subprocess.run([self.ngspice_path, "--version"],
                                  capture_output=True, text=True)
            return result.returncode == 0
        except FileNotFoundError:
            return False
    
    def run_simulation(self, netlist_path, interactive=False, output_file=None):
        """
        Run a SPICE simulation.
        
        Args:
            netlist_path: Path to SPICE netlist file
            interactive: Run in interactive mode
            output_file: File to save output (None for stdout)
            
        Returns:
            dict: Simulation results and metadata
        """
        netlist_path = Path(netlist_path)
        if not netlist_path.exists():
            raise FileNotFoundError(f"Netlist not found: {netlist_path}")
        
        # Prepare command
        if interactive:
            cmd = [self.ngspice_path, "-i", str(netlist_path)]
        else:
            cmd = [self.ngspice_path, "-b", str(netlist_path)]
        
        # Run simulation
        print(f"Running simulation: {' '.join(cmd)}")
        start_time = datetime.now()
        
        try:
            if output_file:
                with open(output_file, 'w') as f:
                    result = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, 
                                          text=True, cwd=netlist_path.parent)
            else:
                result = subprocess.run(cmd, capture_output=True, text=True,
                                      cwd=netlist_path.parent)
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            # Parse results
            simulation_results = {
                "success": result.returncode == 0,
                "returncode": result.returncode,
                "duration_seconds": duration,
                "netlist": str(netlist_path),
                "timestamp": start_time.isoformat(),
                "stdout": result.stdout if not output_file else None,
                "stderr": result.stderr,
                "output_file": str(output_file) if output_file else None
            }
            
            if result.returncode != 0:
                print(f"Simulation failed with return code {result.returncode}")
                print(f"Error: {result.stderr}")
            else:
                print(f"Simulation completed in {duration:.2f} seconds")
            
            return simulation_results
            
        except Exception as e:
            print(f"Error running simulation: {e}")
            return {
                "success": False,
                "error": str(e),
                "netlist": str(netlist_path),
                "timestamp": start_time.isoformat()
            }
    
    def run_batch_simulations(self, netlist_dir, pattern="*.cir"):
        """
        Run multiple simulations in batch mode.
        
        Args:
            netlist_dir: Directory containing netlist files
            pattern: File pattern to match
            
        Returns:
            list: Results for each simulation
        """
        netlist_dir = Path(netlist_dir)
        netlists = list(netlist_dir.glob(pattern))
        
        if not netlists:
            print(f"No netlists found matching {pattern} in {netlist_dir}")
            return []
        
        print(f"Found {len(netlists)} netlist(s) to simulate")
        results = []
        
        for i, netlist in enumerate(netlists, 1):
            print(f"\n[{i}/{len(netlists)}] Simulating: {netlist.name}")
            output_file = self.results_dir / f"{netlist.stem}_output.txt"
            result = self.run_simulation(netlist, output_file=output_file)
            results.append(result)
            
            # Save individual result
            result_file = self.results_dir / f"{netlist.stem}_result.json"
            with open(result_file, 'w') as f:
                json.dump(result, f, indent=2, default=str)
        
        # Save batch summary
        summary = {
            "batch_timestamp": datetime.now().isoformat(),
            "total_simulations": len(netlists),
            "successful": sum(1 for r in results if r["success"]),
            "failed": sum(1 for r in results if not r["success"]),
            "results": [{
                "netlist": r["netlist"],
                "success": r["success"],
                "duration": r.get("duration_seconds", 0)
            } for r in results]
        }
        
        summary_file = self.results_dir / "batch_summary.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"\nBatch simulation complete. Summary saved to {summary_file}")
        return results
    
    def run_parameter_sweep(self, template_netlist, param_name, param_values):
        """
        Run parameter sweep simulation.
        
        Args:
            template_netlist: Template netlist file with {param} placeholder
            param_name: Parameter name to sweep
            param_values: List of parameter values
            
        Returns:
            dict: Sweep results
        """
        template_path = Path(template_netlist)
        if not template_path.exists():
            raise FileNotFoundError(f"Template not found: {template_path}")
        
        # Read template
        with open(template_path, 'r') as f:
            template_content = f.read()
        
        sweep_results = []
        
        for value in param_values:
            print(f"\nRunning simulation with {param_name} = {value}")
            
            # Create modified netlist
            modified_content = template_content.replace(
                f"{{{param_name}}}", str(value)
            )
            
            # Write temporary netlist
            with tempfile.NamedTemporaryFile(mode='w', suffix='.cir', delete=False) as f:
                f.write(modified_content)
                temp_netlist = f.name
            
            # Run simulation
            output_file = self.results_dir / f"sweep_{param_name}_{value}.txt"
            result = self.run_simulation(temp_netlist, output_file=output_file)
            
            # Add parameter value to result
            result["parameter"] = {param_name: value}
            sweep_results.append(result)
            
            # Clean up temporary file
            os.unlink(temp_netlist)
        
        # Save sweep results
        sweep_file = self.results_dir / f"sweep_{param_name}_results.json"
        with open(sweep_file, 'w') as f:
            json.dump(sweep_results, f, indent=2, default=str)
        
        print(f"\nParameter sweep complete. Results saved to {sweep_file}")
        return sweep_results
    
    def extract_measurements(self, output_file):
        """
        Extract measurements from simulation output.
        
        Args:
            output_file: Simulation output file
            
        Returns:
            dict: Extracted measurements
        """
        output_path = Path(output_file)
        if not output_path.exists():
            print(f"Output file not found: {output_path}")
            return {}
        
        measurements = {}
        
        with open(output_path, 'r') as f:
            lines = f.readlines()
        
        # Look for measurement lines (ngspice format)
        for line in lines:
            line = line.strip()
            
            # Look for patterns like "measurement_name = value"
            if '=' in line and not line.startswith('*'):
                parts = line.split('=')
                if len(parts) == 2:
                    name = parts[0].strip()
                    value_str = parts[1].strip()
                    
                    # Try to convert to number
                    try:
                        # Remove units if present
                        for unit in ['v', 'a', 'hz', 'db', 's', '°']:
                            if value_str.lower().endswith(unit):
                                value_str = value_str[:-len(unit)]
                        
                        # Try float first, then int
                        try:
                            value = float(value_str)
                            if value.is_integer():
                                value = int(value)
                        except ValueError:
                            value = value_str
                        
                        measurements[name] = value
                    except:
                        measurements[name] = value_str
        
        return measurements

def main():
    """Main function for command-line usage."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Run SPICE simulations for analog IC design"
    )
    parser.add_argument("netlist", help="SPICE netlist file or directory")
    parser.add_argument("--interactive", "-i", action="store_true",
                       help="Run in interactive mode")
    parser.add_argument("--batch", "-b", action="store_true",
                       help="Run batch simulations on directory")
    parser.add_argument("--pattern", "-p", default="*.cir",
                       help="File pattern for batch mode")
    parser.add_argument("--sweep", "-s", nargs=3,
                       metavar=("PARAM", "START", "STOP"),
                       help="Run parameter sweep (PARAM START STOP STEPS)")
    parser.add_argument("--steps", "-n", type=int, default=10,
                       help="Number of steps for sweep")
    parser.add_argument("--output", "-o", help="Output file for results")
    parser.add_argument("--ngspice", default="ngspice",
                       help="Path to ngspice executable")
    
    args = parser.parse_args()
    
    # Create simulator
    simulator = SpiceSimulator(ngspice_path=args.ngspice)
    
    # Check if ngspice is available
    if not simulator.check_ngspice():
        print(f"Error: ngspice not found at '{args.ngspice}'")
        print("Please install ngspice or specify correct path with --ngspice")
        sys.exit(1)
    
    # Run appropriate simulation mode
    if args.batch:
        # Batch mode
        results = simulator.run_batch_simulations(args.netlist, args.pattern)
        
    elif args.sweep:
        # Parameter sweep mode
        param_name = args.sweep[0]
        start = float(args.sweep[1])
        stop = float(args.sweep[2])
        steps = args.steps
        
        param_values = np.linspace(start, stop, steps)
        results = simulator.run_parameter_sweep(
            args.netlist, param_name, param_values
        )
        
    else:
        # Single simulation mode
        results = simulator.run_simulation(
            args.netlist, 
            interactive=args.interactive,
            output_file=args.output
        )
        
        # Extract measurements if output file specified
        if args.output and os.path.exists(args.output):
            measurements = simulator.extract_measurements(args.output)
            if measurements:
                print("\nExtracted measurements:")
                for name, value in measurements.items():
                    print(f"  {name}: {value}")
    
    print("\nSimulation runner completed.")

if __name__ == "__main__":
    main()