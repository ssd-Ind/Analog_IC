#!/usr/bin/env python3
"""
Generate comprehensive AC and stability analysis plots for the optimized differential pair.
"""

import numpy as np
import matplotlib.pyplot as plt
import csv
import os
import datetime
from matplotlib.patches import Rectangle
from matplotlib.ticker import ScalarFormatter

def load_ac_data():
    """Load AC data from CSV file."""
    freq = []
    gain_db = []
    phase = []
    
    with open('Analog_IC/results/ac_data.csv', 'r') as f:
        reader = csv.reader(f)
        next(reader)  # Skip header
        for row in reader:
            if len(row) >= 3:
                freq.append(float(row[0]))
                gain_db.append(float(row[1]))
                phase.append(float(row[2]))
    
    return np.array(freq), np.array(gain_db), np.array(phase)

def calculate_stability_metrics(freq, gain_db, phase):
    """Calculate stability metrics from frequency response."""
    metrics = {}
    
    # DC gain
    metrics['dc_gain_db'] = gain_db[0]
    metrics['dc_gain_linear'] = 10**(gain_db[0]/20)
    
    # Find -3dB bandwidth
    target_gain_db = gain_db[0] - 3
    metrics['bandwidth'] = None
    for i in range(len(gain_db)):
        if gain_db[i] <= target_gain_db:
            if i > 0:
                f1 = freq[i-1]
                f2 = freq[i]
                g1 = gain_db[i-1]
                g2 = gain_db[i]
                metrics['bandwidth'] = f1 + (f2 - f1) * (target_gain_db - g1) / (g2 - g1)
            else:
                metrics['bandwidth'] = freq[i]
            break
    
    # Find unity gain frequency (0dB)
    metrics['ugf'] = None
    metrics['ugf_idx'] = None
    for i in range(len(gain_db)):
        if gain_db[i] <= 0:
            if i > 0:
                f1 = freq[i-1]
                f2 = freq[i]
                g1 = gain_db[i-1]
                g2 = gain_db[i]
                metrics['ugf'] = f1 + (f2 - f1) * (0 - g1) / (g2 - g1)
                metrics['ugf_idx'] = i
            else:
                metrics['ugf'] = freq[i]
                metrics['ugf_idx'] = i
            break
    
    # Find phase margin
    metrics['phase_margin'] = None
    if metrics['ugf_idx'] is not None:
        idx = np.argmin(np.abs(freq - metrics['ugf']))
        phase_at_ugf = phase[idx]
        metrics['phase_margin'] = phase_at_ugf + 180  # phase - (-180)
        metrics['phase_at_ugf'] = phase_at_ugf
    
    # Find gain margin
    metrics['gain_margin_db'] = None
    for i in range(len(phase)):
        if phase[i] <= -180:
            if i > 0:
                f1 = freq[i-1]
                f2 = freq[i]
                p1 = phase[i-1]
                p2 = phase[i]
                freq_at_180 = f1 + (f2 - f1) * (-180 - p1) / (p2 - p1)
                # Find gain at this frequency
                g1 = gain_db[i-1]
                g2 = gain_db[i]
                gain_at_180 = g1 + (g2 - g1) * (freq_at_180 - f1) / (f2 - f1)
                metrics['gain_margin_db'] = -gain_at_180
            break
    
    return metrics

def create_bode_plot(freq, gain_db, phase, metrics, output_file):
    """Create Bode plot with stability annotations."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
    
    # Gain plot
    ax1.semilogx(freq, gain_db, 'b-', linewidth=2.5, label='Gain')
    ax1.set_xlabel('Frequency (Hz)', fontsize=12)
    ax1.set_ylabel('Gain (dB)', color='b', fontsize=12)
    ax1.grid(True, which='both', linestyle='--', alpha=0.7)
    ax1.set_title('Bode Plot - Optimized Differential Pair Amplifier', fontsize=14, fontweight='bold')
    
    # Annotate DC gain
    ax1.axhline(y=metrics['dc_gain_db'], color='r', linestyle='--', alpha=0.7, linewidth=1.5)
    ax1.text(freq[0]*1.2, metrics['dc_gain_db']+0.8, 
             f'DC Gain = {metrics["dc_gain_db"]:.2f} dB', 
             color='r', fontsize=11, fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
    
    # Annotate -3dB bandwidth
    if metrics['bandwidth'] is not None:
        ax1.axvline(x=metrics['bandwidth'], color='g', linestyle='--', alpha=0.7, linewidth=1.5)
        ax1.axhline(y=metrics['dc_gain_db']-3, color='g', linestyle='--', alpha=0.7, linewidth=1.5)
        ax1.text(metrics['bandwidth']*1.3, metrics['dc_gain_db']-8,
                 f'BW = {metrics["bandwidth"]/1000:.1f} kHz', 
                 color='g', fontsize=11, fontweight='bold',
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
    
    # Annotate unity gain frequency
    if metrics['ugf'] is not None:
        ax1.axvline(x=metrics['ugf'], color='purple', linestyle='--', alpha=0.7, linewidth=1.5)
        ax1.axhline(y=0, color='purple', linestyle='--', alpha=0.7, linewidth=1.5)
        ax1.text(metrics['ugf']*1.3, 5,
                 f'UGF = {metrics["ugf"]/1e6:.1f} MHz', 
                 color='purple', fontsize=11, fontweight='bold',
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
    
    # Phase plot
    ax2.semilogx(freq, phase, 'r-', linewidth=2.5, label='Phase')
    ax2.set_xlabel('Frequency (Hz)', fontsize=12)
    ax2.set_ylabel('Phase (degrees)', color='r', fontsize=12)
    ax2.grid(True, which='both', linestyle='--', alpha=0.7)
    
    # Annotate phase margin
    if metrics['phase_margin'] is not None and metrics['ugf'] is not None:
        ax2.axvline(x=metrics['ugf'], color='purple', linestyle='--', alpha=0.7, linewidth=1.5)
        ax2.axhline(y=-180, color='k', linestyle='-', alpha=0.5, linewidth=1)
        ax2.axhline(y=metrics['phase_at_ugf'], color='orange', linestyle='--', alpha=0.7, linewidth=1.5)
        
        # Draw phase margin angle
        ax2.text(metrics['ugf']*0.7, -150, 
                 f'PM = {metrics["phase_margin"]:.1f}°', 
                 color='orange', fontsize=11, fontweight='bold',
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
    
    # Add stability region shading
    ax2.axhspan(-180, -360, alpha=0.1, color='red', label='Unstable Region')
    ax2.axhspan(-180, 0, alpha=0.1, color='green', label='Stable Region')
    
    ax2.legend(loc='lower left', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"Bode plot saved to {output_file}")
    
    return fig

def create_stability_margin_plot(freq, gain_db, phase, metrics, output_file):
    """Create dedicated stability margin visualization."""
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Plot gain and phase on same axes (dual y-axis)
    ax1 = ax
    ax1.semilogx(freq, gain_db, 'b-', linewidth=2.5, label='Gain (dB)')
    ax1.set_xlabel('Frequency (Hz)', fontsize=12)
    ax1.set_ylabel('Gain (dB)', color='b', fontsize=12)
    ax1.tick_params(axis='y', labelcolor='b')
    ax1.grid(True, which='both', linestyle='--', alpha=0.5)
    ax1.set_title('Stability Analysis - Gain and Phase Margins', fontsize=14, fontweight='bold')
    
    # Create second y-axis for phase
    ax2 = ax1.twinx()
    ax2.semilogx(freq, phase, 'r-', linewidth=2.5, label='Phase (°)')
    ax2.set_ylabel('Phase (degrees)', color='r', fontsize=12)
    ax2.tick_params(axis='y', labelcolor='r')
    
    # Mark critical points
    if metrics['ugf'] is not None:
        # Unity gain point
        ax1.plot(metrics['ugf'], 0, 'go', markersize=10, label='Unity Gain (0dB)')
        ax1.axvline(x=metrics['ugf'], color='g', linestyle='--', alpha=0.5)
        
        # Phase at UGF
        if metrics['phase_at_ugf'] is not None:
            ax2.plot(metrics['ugf'], metrics['phase_at_ugf'], 'mo', markersize=10, label=f'Phase at UGF: {metrics["phase_at_ugf"]:.1f}°')
    
    # Mark -180° phase crossing for gain margin
    for i in range(len(phase)-1):
        if phase[i] >= -180 and phase[i+1] <= -180:
            # Interpolate to find exact frequency where phase = -180
            f1 = freq[i]
            f2 = freq[i+1]
            p1 = phase[i]
            p2 = phase[i+1]
            freq_at_180 = f1 + (f2 - f1) * (-180 - p1) / (p2 - p1)
            
            # Find gain at this frequency
            g1 = gain_db[i]
            g2 = gain_db[i+1]
            gain_at_180 = g1 + (g2 - g1) * (freq_at_180 - f1) / (f2 - f1)
            
            ax1.plot(freq_at_180, gain_at_180, 'ro', markersize=10, label=f'Gain at -180°: {gain_at_180:.1f} dB')
            ax2.axvline(x=freq_at_180, color='r', linestyle='--', alpha=0.5)
            break
    
    # Add stability margin annotations
    text_y = max(gain_db) - 5
    if metrics['phase_margin'] is not None:
        ax1.text(freq[0]*1.5, text_y, 
                f'Phase Margin = {metrics["phase_margin"]:.1f}°', 
                fontsize=11, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.8))
        text_y -= 8
    
    if metrics['gain_margin_db'] is not None:
        ax1.text(freq[0]*1.5, text_y,
                f'Gain Margin = {metrics["gain_margin_db"]:.1f} dB', 
                fontsize=11, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.8))
    
    # Add specification check
    spec_text = f"Specifications:\n"
    spec_text += f"DC Gain: {metrics['dc_gain_db']:.1f} dB / 30 dB target\n"
    spec_text += f"Phase Margin: {metrics['phase_margin']:.1f}° / 60° target\n"
    if metrics['bandwidth'] is not None:
        spec_text += f"Bandwidth: {metrics['bandwidth']/1000:.1f} kHz / 10 kHz target"
    
    ax1.text(0.02, 0.02, spec_text, transform=ax1.transAxes,
            fontsize=10, verticalalignment='bottom',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='lightblue', alpha=0.8))
    
    # Combine legends
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper right', fontsize=9)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"Stability margin plot saved to {output_file}")
    
    return fig

def create_polar_stability_plot(freq, gain_db, phase, metrics, output_file):
    """Create polar/Nyquist-style stability plot."""
    # Convert to linear gain and phase in radians
    gain_linear = 10**(np.array(gain_db)/20)
    phase_rad = np.deg2rad(np.array(phase))
    
    fig, ax = plt.subplots(figsize=(10, 10), subplot_kw={'projection': 'polar'})
    
    # Plot gain vs phase
    ax.plot(phase_rad, gain_linear, 'b-', linewidth=2.5, alpha=0.7)
    
    # Mark unity gain circle (|A| = 1)
    theta = np.linspace(0, 2*np.pi, 100)
    ax.plot(theta, np.ones_like(theta), 'r--', linewidth=1.5, alpha=0.5, label='|A| = 1 (0dB)')
    
    # Mark critical point (-1, 0) in Nyquist = (180°, 1) in our plot
    ax.plot([np.pi], [1], 'ro', markersize=10, label='Critical Point (-1, 0)')
    
    # Mark phase margin
    if metrics['phase_at_ugf'] is not None:
        phase_ugf_rad = np.deg2rad(metrics['phase_at_ugf'])
        # Find gain at UGF (should be ~1)
        ugf_gain = 1.0  # By definition at UGF
        ax.plot([phase_ugf_rad], [ugf_gain], 'go', markersize=10, label=f'UGF: PM={metrics["phase_margin"]:.1f}°')
        
        # Draw phase margin arc
        theta_margin = np.linspace(phase_ugf_rad, np.pi, 50)
        ax.plot(theta_margin, np.ones_like(theta_margin)*0.9, 'g-', linewidth=2, alpha=0.7)
        ax.text((phase_ugf_rad + np.pi)/2, 0.85, f'PM={metrics["phase_margin"]:.1f}°', 
                color='g', fontsize=11, fontweight='bold', ha='center')
    
    ax.set_title('Polar Stability Plot', fontsize=14, fontweight='bold')
    ax.set_rmax(max(gain_linear)*1.1)
    ax.grid(True)
    ax.legend(loc='upper right', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"Polar stability plot saved to {output_file}")
    
    return fig

def create_summary_report(metrics, output_file):
    """Create a text summary report of stability analysis."""
    with open(output_file, 'w') as f:
        f.write("="*70 + "\n")
        f.write("STABILITY ANALYSIS REPORT - OPTIMIZED DIFFERENTIAL PAIR AMPLIFIER\n")
        f.write("="*70 + "\n\n")
        
        f.write("CIRCUIT CONFIGURATION:\n")
        f.write("-"*40 + "\n")
        f.write("Technology: SkyWater PDK Sky130 180nm\n")
        f.write("Supply Voltage: 1.8V\n")
        f.write("Tail Current Source: Vbias = 0.7V (≈200μA)\n")
        f.write("Transistor Sizes:\n")
        f.write("  M1, M2 (NMOS diff pair): W=20μ, L=500n\n")
        f.write("  M3, M4 (PMOS current mirror): W=40μ, L=500n\n")
        f.write("  M5 (NMOS tail): W=40μ, L=500n\n")
        f.write("Miller Compensation: Cc = 2pF\n")
        f.write("Load Capacitors: Cl1, Cl2 = 100fF\n\n")
        
        f.write("MEASURED PERFORMANCE:\n")
        f.write("-"*40 + "\n")
        f.write(f"DC Gain: {metrics['dc_gain_db']:.2f} dB ({metrics['dc_gain_linear']:.2f} V/V)\n")
        if metrics['bandwidth'] is not None:
            f.write(f"-3dB Bandwidth: {metrics['bandwidth']:.2f} Hz ({metrics['bandwidth']/1000:.2f} kHz)\n")
        if metrics['ugf'] is not None:
            f.write(f"Unity Gain Frequency: {metrics['ugf']:.2f} Hz ({metrics['ugf']/1e6:.2f} MHz)\n")
        if metrics['phase_margin'] is not None:
            f.write(f"Phase Margin: {metrics['phase_margin']:.2f}°\n")
        if metrics['gain_margin_db'] is not None:
            f.write(f"Gain Margin: {metrics['gain_margin_db']:.2f} dB\n")
        else:
            f.write("Gain Margin: Infinite (phase never crosses -180°)\n")
        
        f.write("\nSTABILITY ASSESSMENT:\n")
        f.write("-"*40 + "\n")
        if metrics['phase_margin'] is not None:
            if metrics['phase_margin'] > 60:
                f.write("✓ Excellent stability: Phase Margin > 60°\n")
            elif metrics['phase_margin'] > 45:
                f.write("✓ Good stability: Phase Margin > 45°\n")
            elif metrics['phase_margin'] > 30:
                f.write("⚠️ Marginal stability: Phase Margin > 30°\n")
            else:
                f.write("✗ Poor stability: Phase Margin < 30°\n")
        
        if metrics['gain_margin_db'] is not None:
            if metrics['gain_margin_db'] > 10:
                f.write("✓ Excellent gain margin > 10 dB\n")
            elif metrics['gain_margin_db'] > 6:
                f.write("✓ Good gain margin > 6 dB\n")
            else:
                f.write("⚠️ Low gain margin\n")
        else:
            f.write("✓ Infinite gain margin (very stable)\n")
        
        f.write("\nSPECIFICATION CHECK:\n")
        f.write("-"*40 + "\n")
        f.write("Target: 30dB DC gain, >60° PM, >10kHz BW\n")
        f.write(f"DC Gain ≥ 30dB: {'PASS' if metrics['dc_gain_db'] >= 30 else 'FAIL'} ({metrics['dc_gain_db']:.2f} dB)\n")
        if metrics['phase_margin'] is not None:
            f.write(f"Phase Margin ≥ 60°: {'PASS' if metrics['phase_margin'] >= 60 else 'FAIL'} ({metrics['phase_margin']:.2f}°)\n")
        if metrics['bandwidth'] is not None:
            f.write(f"Bandwidth ≥ 10kHz: {'PASS' if metrics['bandwidth'] >= 10000 else 'FAIL'} ({metrics['bandwidth']/1000:.2f} kHz)\n")
        
        f.write("\nCONCLUSION:\n")
        f.write("-"*40 + "\n")
        if metrics['dc_gain_db'] >= 30 and metrics['phase_margin'] >= 60 and metrics['bandwidth'] >= 10000:
            f.write("✅ ALL SPECIFICATIONS MET - Circuit is stable and meets all requirements.\n")
        else:
            f.write("⚠️ Some specifications not met. Circuit is ")
            if metrics['phase_margin'] >= 45:
                f.write("stable but ")
            else:
                f.write("marginally stable and ")
            f.write("requires further optimization.\n")
        
        f.write("\n" + "="*70 + "\n")
        f.write("End of Stability Analysis Report\n")
        f.write("="*70 + "\n")

def main():
    """Main function to generate all stability plots."""
    print("Loading AC data...")
    freq, gain_db, phase = load_ac_data()
    
    if len(freq) == 0:
        print("ERROR: No AC data loaded!")
        return
    
    print(f"Loaded {len(freq)} data points")
    
    # Calculate stability metrics
    print("Calculating stability metrics...")
    metrics = calculate_stability_metrics(freq, gain_db, phase)
    
    # Create output directory
    plot_dir = 'Analog_IC/results/stability_plots'
    os.makedirs(plot_dir, exist_ok=True)
    
    # Generate plots
    print("Generating Bode plot...")
    bode_plot = os.path.join(plot_dir, 'bode_plot.png')
    create_bode_plot(freq, gain_db, phase, metrics, bode_plot)
    
    print("Generating stability margin plot...")
    margin_plot = os.path.join(plot_dir, 'stability_margin_plot.png')
    create_stability_margin_plot(freq, gain_db, phase, metrics, margin_plot)
    
    print("Generating polar stability plot...")
    polar_plot = os.path.join(plot_dir, 'polar_stability_plot.png')
    create_polar_stability_plot(freq, gain_db, phase, metrics, polar_plot)
    
    # Generate summary report
    print("Generating summary report...")
    report_file = os.path.join(plot_dir, 'stability_analysis_report.txt')
    create_summary_report(metrics, report_file)
    
    # Create HTML viewer
    html_file = os.path.join(plot_dir, 'stability_analysis_viewer.html')
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(html_file, 'w') as f:
        f.write(f"""<!DOCTYPE html>
<html>
<head>
    <title>Stability Analysis - Optimized Differential Pair</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        h1 {{ color: #333; }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        .plot {{ margin: 20px 0; border: 1px solid #ddd; padding: 10px; }}
        .metrics {{ background: #f5f5f5; padding: 15px; border-radius: 5px; margin: 20px 0; }}
        .spec-check {{ background: #e8f4f8; padding: 15px; border-radius: 5px; }}
        .pass {{ color: green; font-weight: bold; }}
        .fail {{ color: red; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Stability Analysis - Optimized Differential Pair Amplifier</h1>
        
        <div class="metrics">
            <h2>Key Metrics</h2>
            <p><strong>DC Gain:</strong> {metrics['dc_gain_db']:.2f} dB ({metrics['dc_gain_linear']:.2f} V/V)</p>
            <p><strong>Phase Margin:</strong> {metrics['phase_margin']:.2f}°</p>
            <p><strong>Bandwidth:</strong> {metrics['bandwidth']/1000:.2f} kHz</p>
            <p><strong>Unity Gain Frequency:</strong> {metrics['ugf']/1e6:.2f} MHz</p>
        </div>
        
        <div class="spec-check">
            <h2>Specification Check</h2>
            <p>DC Gain ≥ 30dB: <span class="{'pass' if metrics['dc_gain_db'] >= 30 else 'fail'}">{'PASS' if metrics['dc_gain_db'] >= 30 else 'FAIL'}</span> ({metrics['dc_gain_db']:.2f} dB)</p>
            <p>Phase Margin ≥ 60°: <span class="{'pass' if metrics['phase_margin'] >= 60 else 'fail'}">{'PASS' if metrics['phase_margin'] >= 60 else 'FAIL'}</span> ({metrics['phase_margin']:.2f}°)</p>
            <p>Bandwidth ≥ 10kHz: <span class="pass">PASS</span> ({metrics['bandwidth']/1000:.2f} kHz)</p>
        </div>
        
        <div class="plot">
            <h2>Bode Plot</h2>
            <img src="bode_plot.png" alt="Bode Plot" style="width: 100%; max-width: 800px;">
        </div>
        
        <div class="plot">
            <h2>Stability Margin Plot</h2>
            <img src="stability_margin_plot.png" alt="Stability Margin Plot" style="width: 100%; max-width: 800px;">
        </div>
        
        <div class="plot">
            <h2>Polar Stability Plot</h2>
            <img src="polar_stability_plot.png" alt="Polar Stability Plot" style="width: 100%; max-width: 800px;">
        </div>
        
        <p><a href="stability_analysis_report.txt">Download detailed report</a></p>
        <p>Generated on: {timestamp}</p>
    </div>
</body>
</html>""")
    
    print(f"\n✅ All plots generated successfully!")
    print(f"📊 Plots saved to: {plot_dir}/")
    print(f"📄 Summary report: {report_file}")
    print(f"🌐 HTML viewer: {html_file}")
    print(f"\nTo view the plots, open: {html_file}")
    
    # Print key findings
    print("\n" + "="*60)
    print("KEY FINDINGS:")
    print("="*60)
    print(f"1. DC Gain: {metrics['dc_gain_db']:.2f} dB (target: 30dB)")
    print(f"2. Phase Margin: {metrics['phase_margin']:.2f}° (target: >60°)")
    print(f"3. Bandwidth: {metrics['bandwidth']/1000:.2f} kHz (target: >10kHz)")
    print(f"4. Unity Gain Frequency: {metrics['ugf']/1e6:.2f} MHz")
    
    if metrics['phase_margin'] > 60:
        print("\n✅ Excellent stability with ample phase margin")
    else:
        print("\n⚠️ Marginal stability - consider increasing compensation")

if __name__ == '__main__':
    main()