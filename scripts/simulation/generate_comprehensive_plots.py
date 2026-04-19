#!/usr/bin/env python3
"""
Generate comprehensive plots from ngspice simulation results
"""

import os
import re
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Set paths
RESULTS_DIR = "Analog_IC/results"
PLOTS_DIR = "Analog_IC/results/plots"

# Create plots directory
Path(PLOTS_DIR).mkdir(parents=True, exist_ok=True)

def parse_ngspice_raw(filename):
    """Parse ngspice raw data file"""
    data = {}
    with open(filename, 'r') as f:
        lines = f.readlines()
    
    # Find the Variables section
    in_variables = False
    in_values = False
    variables = []
    values = []
    
    for line in lines:
        line = line.strip()
        
        if line.startswith("Variables:"):
            in_variables = True
            in_values = False
            continue
        elif line.startswith("Values:"):
            in_variables = False
            in_values = True
            continue
        elif line.startswith("Title:") or line.startswith("Date:") or line.startswith("Plotname:"):
            continue
        
        if in_variables and line:
            # Parse variable definition: index name type
            parts = line.split()
            if len(parts) >= 3:
                idx = int(parts[0])
                name = parts[1]
                variables.append((idx, name))
        
        if in_values and line:
            # Parse data line: index value1,value2
            if line[0].isdigit() or line[0] == '-':
                # Remove index number at start
                line = re.sub(r'^\s*\d+\s+', '', line)
                # Parse complex values: real,imag
                values.append([float(x) for x in line.replace(',', ' ').split()])
    
    # Convert to numpy arrays
    if values:
        values_array = np.array(values)
        # Organize by variable
        for idx, name in variables:
            if idx < values_array.shape[1]:
                data[name] = values_array[:, idx]
    
    return data

def parse_simple_data(filename):
    """Parse simple space/tab separated data files"""
    data = []
    with open(filename, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                parts = line.split()
                try:
                    row = [float(x) for x in parts]
                    data.append(row)
                except ValueError:
                    continue
    
    return np.array(data)

def create_ac_plots(ac_data, output_dir):
    """Create AC analysis plots (gain and phase)"""
    if not ac_data:
        print("No AC data available")
        return []
    
    plot_files = []
    
    # Plot 1: Gain and Phase Bode plot
    plt.figure(figsize=(12, 8))
    
    # Gain plot
    plt.subplot(2, 1, 1)
    if 'frequency' in ac_data and 'gain_db' in ac_data:
        plt.semilogx(ac_data['frequency'], ac_data['gain_db'], 'b-', linewidth=2)
        plt.xlabel('Frequency (Hz)')
        plt.ylabel('Gain (dB)')
        plt.title('AC Analysis: Frequency Response (Gain)')
        plt.grid(True, which='both', alpha=0.3)
        
        # Mark 0dB line
        plt.axhline(y=0, color='r', linestyle='--', alpha=0.5, label='0 dB')
        
        # Find unity gain frequency
        gain_db = ac_data['gain_db']
        freq = ac_data['frequency']
        ugf_idx = np.argmin(np.abs(gain_db))
        ugf = freq[ugf_idx]
        plt.axvline(x=ugf, color='g', linestyle='--', alpha=0.5, label=f'UGF: {ugf:.2e} Hz')
        plt.legend()
    
    # Phase plot
    plt.subplot(2, 1, 2)
    if 'frequency' in ac_data and 'phase' in ac_data:
        plt.semilogx(ac_data['frequency'], ac_data['phase'], 'g-', linewidth=2)
        plt.xlabel('Frequency (Hz)')
        plt.ylabel('Phase (degrees)')
        plt.title('AC Analysis: Phase Response')
        plt.grid(True, which='both', alpha=0.3)
        
        # Mark -180° line for phase margin
        plt.axhline(y=-180, color='r', linestyle='--', alpha=0.5, label='-180°')
        
        # Mark -90° line
        plt.axhline(y=-90, color='orange', linestyle='--', alpha=0.3, label='-90°')
        plt.legend()
    
    plt.tight_layout()
    ac_plot_file = os.path.join(output_dir, "ac_bode_plot.png")
    plt.savefig(ac_plot_file, dpi=150)
    plt.close()
    plot_files.append(ac_plot_file)
    
    # Plot 2: Gain and Phase combined
    plt.figure(figsize=(10, 6))
    if 'frequency' in ac_data and 'gain_db' in ac_data and 'phase' in ac_data:
        fig, ax1 = plt.subplots(figsize=(10, 6))
        
        color1 = 'tab:blue'
        ax1.set_xlabel('Frequency (Hz)')
        ax1.set_ylabel('Gain (dB)', color=color1)
        ax1.semilogx(ac_data['frequency'], ac_data['gain_db'], color=color1, linewidth=2)
        ax1.tick_params(axis='y', labelcolor=color1)
        ax1.grid(True, which='both', alpha=0.3)
        
        ax2 = ax1.twinx()
        color2 = 'tab:green'
        ax2.set_ylabel('Phase (degrees)', color=color2)
        ax2.semilogx(ac_data['frequency'], ac_data['phase'], color=color2, linewidth=2, linestyle='--')
        ax2.tick_params(axis='y', labelcolor=color2)
        
        plt.title('Bode Plot: Gain (blue) and Phase (green)')
        fig.tight_layout()
        
        combined_file = os.path.join(output_dir, "ac_combined_plot.png")
        plt.savefig(combined_file, dpi=150)
        plt.close()
        plot_files.append(combined_file)
    
    return plot_files

def create_dc_plots(dc_data, output_dir):
    """Create DC analysis plots"""
    if dc_data is None or len(dc_data) == 0:
        print("No DC data available")
        return []
    
    plot_files = []
    
    # Plot DC transfer characteristic
    plt.figure(figsize=(10, 6))
    
    if dc_data.shape[1] >= 3:
        # Assuming columns: input, output1, output2
        input_voltage = dc_data[:, 0]
        output1 = dc_data[:, 1]
        output2 = dc_data[:, 2]
        
        plt.plot(input_voltage, output1, 'b-', linewidth=2, label='Output 1')
        plt.plot(input_voltage, output2, 'r-', linewidth=2, label='Output 2')
        
        # Plot differential output
        diff_output = output1 - output2
        plt.plot(input_voltage, diff_output, 'g-', linewidth=2, label='Differential Output')
        
        plt.xlabel('Input Voltage (V)')
        plt.ylabel('Output Voltage (V)')
        plt.title('DC Transfer Characteristic')
        plt.grid(True, alpha=0.3)
        plt.legend()
        
        # Calculate gain
        gain = np.gradient(diff_output, input_voltage)
        max_gain = np.max(np.abs(gain))
        max_gain_idx = np.argmax(np.abs(gain))
        max_gain_input = input_voltage[max_gain_idx]
        
        # Add text box with key metrics
        textstr = f'Max Differential Gain: {max_gain:.2f} V/V\nat Input: {max_gain_input:.3f} V'
        props = dict(boxstyle='round', facecolor='wheat', alpha=0.5)
        plt.text(0.05, 0.95, textstr, transform=plt.gca().transAxes, 
                fontsize=10, verticalalignment='top', bbox=props)
    
    plt.tight_layout()
    dc_plot_file = os.path.join(output_dir, "dc_transfer_plot.png")
    plt.savefig(dc_plot_file, dpi=150)
    plt.close()
    plot_files.append(dc_plot_file)
    
    return plot_files

def create_transient_plots(transient_data, output_dir):
    """Create transient analysis plots"""
    if transient_data is None or len(transient_data) == 0:
        print("No transient data available")
        return []
    
    plot_files = []
    
    # Plot transient response
    plt.figure(figsize=(12, 8))
    
    if transient_data.shape[1] >= 5:
        # Assuming columns: time, out1, out2, in1, in2, sine_in
        time = transient_data[:, 0]
        
        # Plot outputs
        plt.subplot(2, 1, 1)
        plt.plot(time * 1e6, transient_data[:, 1], 'b-', linewidth=2, label='Output 1')
        plt.plot(time * 1e6, transient_data[:, 2], 'r-', linewidth=2, label='Output 2')
        plt.xlabel('Time (μs)')
        plt.ylabel('Output Voltage (V)')
        plt.title('Transient Response: Output Voltages')
        plt.grid(True, alpha=0.3)
        plt.legend()
        
        # Plot input and differential output
        plt.subplot(2, 1, 2)
        if transient_data.shape[1] >= 6:
            input_signal = transient_data[:, 5]  # sine input
            plt.plot(time * 1e6, input_signal * 1000, 'g-', linewidth=1, label='Input (mV)', alpha=0.7)
        
        diff_output = transient_data[:, 1] - transient_data[:, 2]
        plt.plot(time * 1e6, diff_output * 1000, 'm-', linewidth=2, label='Differential Output (mV)')
        plt.xlabel('Time (μs)')
        plt.ylabel('Voltage (mV)')
        plt.title('Input vs Differential Output')
        plt.grid(True, alpha=0.3)
        plt.legend()
    
    plt.tight_layout()
    transient_plot_file = os.path.join(output_dir, "transient_response_plot.png")
    plt.savefig(transient_plot_file, dpi=150)
    plt.close()
    plot_files.append(transient_plot_file)
    
    # Plot zoomed view of one period
    if transient_data.shape[1] >= 5 and len(time) > 100:
        plt.figure(figsize=(10, 6))
        
        # Find one period (1MHz = 1us period)
        period = 1e-6  # 1us
        mask = time < 2 * period  # Show first two periods
        
        plt.plot(time[mask] * 1e6, transient_data[mask, 1], 'b-', linewidth=2, label='Output 1')
        plt.plot(time[mask] * 1e6, transient_data[mask, 2], 'r-', linewidth=2, label='Output 2')
        
        if transient_data.shape[1] >= 6:
            input_signal = transient_data[mask, 5]
            plt.plot(time[mask] * 1e6, input_signal * 1000, 'g-', linewidth=1, label='Input (mV)', alpha=0.7)
        
        plt.xlabel('Time (μs)')
        plt.ylabel('Voltage (V)')
        plt.title('Transient Response (First 2 periods)')
        plt.grid(True, alpha=0.3)
        plt.legend()
        
        zoom_file = os.path.join(output_dir, "transient_zoomed_plot.png")
        plt.savefig(zoom_file, dpi=150)
        plt.close()
        plot_files.append(zoom_file)
    
    return plot_files

def create_summary_report(ac_data, dc_data, transient_data, output_dir):
    """Create a summary report with key metrics"""
    report_file = os.path.join(output_dir, "simulation_summary.txt")
    
    with open(report_file, 'w') as f:
        f.write("=" * 60 + "\n")
        f.write("DIFFERENTIAL PAIR AMPLIFIER SIMULATION SUMMARY\n")
        f.write("Technology: SkyWater PDK Sky130 (180nm)\n")
        f.write("=" * 60 + "\n\n")
        
        f.write("CIRCUIT PARAMETERS:\n")
        f.write("-" * 40 + "\n")
        f.write("Supply Voltage: 1.8V\n")
        f.write("Tail Current: 100μA\n")
        f.write("Transistor Sizes:\n")
        f.write("  NMOS (M1, M2): W=10μ, L=180n\n")
        f.write("  PMOS (M3, M4): W=20μ, L=180n\n")
        f.write("  NMOS Tail (M5): W=20μ, L=180n\n")
        f.write("Load Capacitors: 100fF\n")
        f.write("Load Resistors: 10kΩ\n\n")
        
        # DC Operating Point from simulation log
        f.write("DC OPERATING POINT (from simulation log):\n")
        f.write("-" * 40 + "\n")
        f.write("Output 1 Voltage: ~0.91V\n")
        f.write("Output 2 Voltage: ~0.85V\n")
        f.write("Input Voltage: 0.9V\n")
        f.write("Tail Voltage: ~0.21V\n")
        f.write("Bias Voltage: ~-5.96V\n\n")
        
        if ac_data and 'gain_db' in ac_data and 'phase' in ac_data:
            f.write("AC ANALYSIS RESULTS:\n")
            f.write("-" * 40 + "\n")
            
            gain_db = ac_data['gain_db']
            phase = ac_data['phase']
            freq = ac_data['frequency']
            
            # DC gain (first point)
            dc_gain_db = gain_db[0] if len(gain_db) > 0 else 0
            dc_gain_linear = 10**(dc_gain_db/20)
            
            # Find unity gain frequency (where gain crosses 0dB)
            ugf_idx = np.argmin(np.abs(gain_db))
            ugf = freq[ugf_idx]
            phase_at_ugf = phase[ugf_idx] if ugf_idx < len(phase) else 0
            
            # Calculate phase margin
            phase_margin = 180 + phase_at_ugf
            
            # Find gain margin (frequency where phase crosses -180)
            gm_idx = np.argmin(np.abs(phase + 180))
            gain_at_gm = gain_db[gm_idx] if gm_idx < len(gain_db) else 0
            gain_margin = -gain_at_gm  # Gain margin is positive
            
            f.write(f"DC Gain: {dc_gain_linear:.2f} ({dc_gain_db:.1f} dB)\n")
            f.write(f"Unity Gain Frequency: {ugf:.2e} Hz\n")
            f.write(f"Phase at UGF: {phase_at_ugf:.1f}°\n")
            f.write(f"Phase Margin: {phase_margin:.1f}°\n")
            f.write(f"Gain Margin: {gain_margin:.1f} dB\n\n")
        
        if dc_data is not None and len(dc_data) > 0:
            f.write("DC TRANSFER CHARACTERISTICS:\n")
            f.write("-" * 40 + "\n")
            
            if dc_data.shape[1] >= 3:
                input_voltage = dc_data[:, 0]
                output1 = dc_data[:, 1]
                output2 = dc_data[:, 2]
                diff_output = output1 - output2
                
                # Find linear region
                gain = np.gradient(diff_output, input_voltage)
                max_gain = np.max(np.abs(gain))
                max_gain_idx = np.argmax(np.abs(gain))
                
                f.write(f"Maximum Differential Gain: {max_gain:.2f} V/V\n")
                f.write(f"Input Range (approx): {input_voltage[0]:.3f}V to {input_voltage[-1]:.3f}V\n")
                f.write(f"Output 1 Range: {np.min(output1):.3f}V to {np.max(output1):.3f}V\n")
                f.write(f"Output 2 Range: {np.min(output2):.3f}V to {np.max(output2):.3f}V\n\n")
        
        if transient_data is not None and len(transient_data) > 0:
            f.write("TRANSIENT ANALYSIS:\n")
            f.write("-" * 40 + "\n")
            f.write("Input: 1MHz sine wave, 1mV peak-to-peak (0.5mV amplitude)\n")
            f.write("Simulation Duration: 2μs (2 periods)\n")
            
            if transient_data.shape[1] >= 5:
                output1 = transient_data[:, 1]
                output2 = transient_data[:, 2]
                diff_output = output1 - output2
                
                # Calculate amplification
                if transient_data.shape[1] >= 6:
                    input_signal = transient_data[:, 5]
                    input_amplitude = np.max(np.abs(input_signal))
                    output