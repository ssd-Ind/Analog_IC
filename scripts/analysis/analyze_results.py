#!/usr/bin/env python3
"""
Results Analysis for Analog IC Design Simulations
Processes simulation results and generates performance reports
"""

import os
import sys
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from scipy import signal

def load_simulation_results(result_file):
    """Load simulation results from JSON file."""
    try:
        with open(result_file, 'r') as f:
            data = json.load(f)
        return data
    except Exception as e:
        print(f"Error loading results: {e}")
        return None

def extract_measurements(output_file):
    """Extract measurements from simulation output text file."""
    measurements = {}
    try:
        with open(output_file, 'r') as f:
            for line in f:
                line = line.strip()
                if '=' in line:
                    parts = line.split('=')
                    if len(parts) == 2:
                        key = parts[0].strip()
                        value = parts[1].strip()
                        # Try to convert to number
                        try:
                            # Handle values with units
                            if ' ' in value:
                                value = value.split(' ')[0]
                            measurements[key] = float(value)
                        except ValueError:
                            measurements[key] = value
        return measurements
    except Exception as e:
        print(f"Error extracting measurements: {e}")
        return {}

def analyze_ac_response(frequency, gain_db, phase_deg):
    """Analyze AC response data."""
    results = {}
    
    # Find midband gain
    results['midband_gain_db'] = np.max(gain_db)
    
    # Find -3dB bandwidth
    gain_max = np.max(gain_db)
    bandwidth_idx = np.where(gain_db <= gain_max - 3)[0]
    if len(bandwidth_idx) > 0:
        results['bandwidth_hz'] = frequency[bandwidth_idx[0]]
    else:
        results['bandwidth_hz'] = frequency[-1]
    
    # Calculate gain-bandwidth product
    results['gbw_hz'] = 10**(results['midband_gain_db']/20) * results['bandwidth_hz']
    
    # Find unity gain frequency
    unity_idx = np.where(gain_db <= 0)[0]
    if len(unity_idx) > 0:
        results['unity_gain_freq_hz'] = frequency[unity_idx[0]]
        # Calculate phase margin
        phase_at_ugf = np.interp(results['unity_gain_freq_hz'], frequency, phase_deg)
        results['phase_margin_deg'] = phase_at_ugf + 180
    else:
        results['unity_gain_freq_hz'] = None
        results['phase_margin_deg'] = None
    
    return results

def analyze_transient_response(time, voltage, target_voltage):
    """Analyze transient step response."""
    results = {}
    
    # Find final value
    final_value = voltage[-1]
    results['final_value'] = final_value
    
    # Find rise time (10% to 90%)
    v10 = 0.1 * target_voltage
    v90 = 0.9 * target_voltage
    
    t10 = None
    t90 = None
    for i in range(len(time)):
        if voltage[i] >= v10 and t10 is None:
            t10 = time[i]
        if voltage[i] >= v90 and t90 is None:
            t90 = time[i]
    
    if t10 is not None and t90 is not None:
        results['rise_time_s'] = t90 - t10
    else:
        results['rise_time_s'] = None
    
    # Find overshoot
    max_value = np.max(voltage)
    results['overshoot_percent'] = ((max_value - target_voltage) / target_voltage) * 100
    
    # Find settling time (to within 1%)
    settling_threshold = 0.01 * target_voltage
    settling_time = None
    for i in range(len(time)-1, -1, -1):
        if abs(voltage[i] - target_voltage) > settling_threshold:
            settling_time = time[i]
            break
    results['settling_time_s'] = settling_time
    
    # Calculate slew rate
    dvdt = np.diff(voltage) / np.diff(time)
    results['slew_rate_vps'] = np.max(np.abs(dvdt))
    
    return results

def plot_ac_response(frequency, gain_db, phase_deg, title="AC Response", filename=None):
    """Plot AC frequency response."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
    
    # Gain plot
    ax1.semilogx(frequency, gain_db)
    ax1.set_title(f"{title} - Gain")
    ax1.set_xlabel('Frequency (Hz)')
    ax1.set_ylabel('Gain (dB)')
    ax1.grid(True)
    
    # Phase plot
    ax2.semilogx(frequency, phase_deg)
    ax2.set_title(f"{title} - Phase")
    ax2.set_xlabel('Frequency (Hz)')
    ax2.set_ylabel('Phase (degrees)')
    ax2.grid(True)
    
    plt.tight_layout()
    if filename:
        plt.savefig(filename)
        plt.close()
    else:
        plt.show()

def plot_transient_response(time, voltage, input_voltage=None, title="Transient Response", filename=None):
    """Plot transient step response."""
    plt.figure(figsize=(10, 6))
    
    plt.plot(time, voltage, label='Output')
    if input_voltage is not None:
        plt.plot(time, input_voltage, '--', label='Input')
    
    plt.title(title)
    plt.xlabel('Time (s)')
    plt.ylabel('Voltage (V)')
    plt.grid(True)
    plt.legend()
    
    plt.tight_layout()
    if filename:
        plt.savefig(filename)
        plt.close()
    else:
        plt.show()

def generate_report(results, filename):
    """Generate a performance report from analysis results."""
    report = "# Analog Circuit Performance Report\n\n"
    report += f"## Circuit: {results.get('circuit_name', 'Unknown')}\n"
    report += f"## Simulation Date: {results.get('timestamp', 'Unknown')}\n\n"
    
    # Summary section
    report += "## Summary\n"
    report += "| Metric | Value |\n"
    report += "|--------|-------|\n"
    
    summary_metrics = [
        ('Midband Gain (dB)', 'midband_gain_db'),
        ('Bandwidth (Hz)', 'bandwidth_hz'),
        ('GBW (Hz)', 'gbw_hz'),
        ('Phase Margin (°)', 'phase_margin_deg'),
        ('Rise Time (s)', 'rise_time_s'),
        ('Overshoot (%)', 'overshoot_percent'),
        ('Settling Time (s)', 'settling_time_s'),
        ('Slew Rate (V/s)', 'slew_rate_vps'),
        ('Power (W)', 'power_w')
    ]
    
    for name, key in summary_metrics:
        if key in results:
            report += f"| {name} | {results[key]} |\n"
    
    # Detailed analysis
    report += "\n## Detailed Analysis\n"
    
    # Add plots if available
    if 'ac_plot' in results:
        report += f"### AC Response\n"
        report += f"![AC Response]({results['ac_plot']})\n\n"
    
    if 'transient_plot' in results:
        report += f"### Transient Response\n"
        report += f"![Transient Response]({results['transient_plot']})\n\n"
    
    # Recommendations
    report += "## Recommendations\n"
    report += "- Check transistor operating points for saturation\n"
    report += "- Optimize compensation for better phase margin\n"
    report += "- Increase bias current for faster settling time\n"
    report += "- Reduce parasitic capacitances for higher bandwidth\n"
    
    # Save report
    with open(filename, 'w') as f:
        f.write(report)
    
    return report

def main():
    """Main function for command-line usage."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Analyze SPICE simulation results for analog IC design"
    )
    parser.add_argument("result_file", help="Simulation result JSON file")
    parser.add_argument("--output", "-o", default="analysis_report.md",
                       help="Output report filename")
    parser.add_argument("--plot", "-p", action="store_true",
                       help="Generate plots")
    
    args = parser.parse_args()
    
    # Load simulation results
    results = load_simulation_results(args.result_file)
    if not results:
        print(f"Failed to load results from {args.result_file}")
        sys.exit(1)
    
    # Extract measurements
    if 'output_file' in results and results['output_file']:
        measurements = extract_measurements(results['output_file'])
        results.update(measurements)
    
    # Create analysis directory
    analysis_dir = Path(args.result_file).parent / "analysis"
    analysis_dir.mkdir(exist_ok=True)
    
    # Perform analysis based on simulation type
    if 'ac' in results.get('analyses', []):
        # AC analysis
        freq = np.array(results['frequency'])
        gain_db = np.array(results['gain_db'])
        phase_deg = np.array(results['phase_deg'])
        
        ac_results = analyze_ac_response(freq, gain_db, phase_deg)
        results.update(ac_results)
        
        if args.plot:
            plot_path = analysis_dir / "ac_response.png"
            plot_ac_response(freq, gain_db, phase_deg, filename=plot_path)
            results['ac_plot'] = str(plot_path)
    
    if 'transient' in results.get('analyses', []):
        # Transient analysis
        time = np.array(results['time'])
        voltage = np.array(results['voltage'])
        target_voltage = results.get('target_voltage', voltage[-1])
        
        transient_results = analyze_transient_response(time, voltage, target_voltage)
        results.update(transient_results)
        
        if args.plot:
            plot_path = analysis_dir / "transient_response.png"
            input_voltage = results.get('input_voltage', None)
            plot_transient_response(time, voltage, input_voltage, filename=plot_path)
            results['transient_plot'] = str(plot_path)
    
    # Generate report
    report_path = analysis_dir / args.output
    report = generate_report(results, report_path)
    
    print(f"Analysis report generated: {report_path}")
    print(f"\nReport summary:\n{report[:500]}...")  # Print first 500 characters

if __name__ == "__main__":
    main()