#!/usr/bin/env python3
"""
Folded Cascode Opamp Simulation Analysis
For 65nm CMOS Technology
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy import signal
import os

class FoldedCascodeOpamp:
    """Class to analyze and optimize folded cascode opamp performance"""
    
    def __init__(self):
        # Technology parameters (65nm CMOS)
        self.VDD = 1.2  # V
        self.VSS = 0.0   # V
        self.VTH_n = 0.35  # V
        self.VTH_p = -0.35  # V
        self.mu_n = 350  # cm²/V·s
        self.mu_p = 100  # cm²/V·s
        self.Cox = 25e-3  # F/m² (estimated)
        self.lambda_n = 0.08  # V⁻¹
        self.lambda_p = 0.1   # V⁻¹
        
        # Design specifications
        self.CL = 500e-15  # 500fF
        self.GBW_target = 100e6  # 100MHz
        self.gain_target = 70  # dB
        self.power_target = 500e-6  # 500μW
        self.VOD_input = 0.15  # V
        self.VOD_casc = 0.1    # V
        
        # Transistor sizes from hand calculations
        self.sizes = {
            'M1_M2': {'W': 4.2e-6, 'L': 0.2e-6, 'type': 'PMOS'},
            'M3_M4': {'W': 9.5e-6, 'L': 0.2e-6, 'type': 'PMOS'},
            'M5_M6': {'W': 12.8e-6, 'L': 0.3e-6, 'type': 'PMOS'},
            'M7_M8': {'W': 3.2e-6, 'L': 0.3e-6, 'type': 'NMOS'},
            'M9_M10': {'W': 4.8e-6, 'L': 0.2e-6, 'type': 'NMOS'},
        }
        
        # Bias currents
        self.I_tail = 48e-6  # A
        self.I_branch = 24e-6  # A
        
    def calculate_transconductance(self, W, L, I_DS, VOD, is_pmos=False):
        """Calculate transconductance gm"""
        if is_pmos:
            mu = self.mu_p
        else:
            mu = self.mu_p if is_pmos else self.mu_n
            
        # gm = sqrt(2 * μ * Cox * (W/L) * I_DS)
        beta = mu * self.Cox * (W/L)
        gm = np.sqrt(2 * beta * I_DS)
        return gm
    
    def calculate_output_resistance(self, I_DS, lambda_param):
        """Calculate output resistance ro"""
        ro = 1 / (lambda_param * I_DS)
        return ro
    
    def estimate_performance(self):
        """Estimate opamp performance based on hand calculations"""
        
        print("=" * 60)
        print("FOLDED CASCODE OPAMP PERFORMANCE ESTIMATION")
        print("=" * 60)
        
        # Calculate gm for input pair
        gm_input = self.calculate_transconductance(
            self.sizes['M1_M2']['W'], 
            self.sizes['M1_M2']['L'],
            self.I_branch,
            self.VOD_input,
            is_pmos=True
        )
        
        print(f"\n1. Input Stage:")
        print(f"   - gm_input = {gm_input*1e6:.1f} μS")
        print(f"   - I_DS per transistor = {self.I_branch*1e6:.1f} μA")
        print(f"   - VOD = {self.VOD_input*1e3:.0f} mV")
        
        # Calculate output resistance
        ro_pmos = self.calculate_output_resistance(self.I_branch, self.lambda_p)
        ro_nmos = self.calculate_output_resistance(self.I_branch, self.lambda_n)
        
        # Cascode gm
        gm_casc_p = self.calculate_transconductance(
            self.sizes['M3_M4']['W'],
            self.sizes['M3_M4']['L'],
            self.I_branch,
            self.VOD_casc,
            is_pmos=True
        )
        
        gm_casc_n = self.calculate_transconductance(
            self.sizes['M9_M10']['W'],
            self.sizes['M9_M10']['L'],
            self.I_branch,
            self.VOD_casc,
            is_pmos=False
        )
        
        # Output resistance (simplified)
        Rout_p = gm_casc_p * ro_pmos * ro_pmos
        Rout_n = gm_casc_n * ro_nmos * ro_nmos
        Rout = 1 / (1/Rout_p + 1/Rout_n)
        
        print(f"\n2. Output Resistance:")
        print(f"   - ro_pmos = {ro_pmos/1e6:.1f} MΩ")
        print(f"   - ro_nmos = {ro_nmos/1e6:.1f} MΩ")
        print(f"   - gm_casc_p = {gm_casc_p*1e6:.1f} μS")
        print(f"   - gm_casc_n = {gm_casc_n*1e6:.1f} μS")
        print(f"   - Rout_p = {Rout_p/1e9:.1f} GΩ")
        print(f"   - Rout_n = {Rout_n/1e9:.1f} GΩ")
        print(f"   - Total Rout = {Rout/1e9:.1f} GΩ")
        
        # DC Gain
        Av = gm_input * Rout
        Av_dB = 20 * np.log10(Av)
        
        print(f"\n3. DC Gain:")
        print(f"   - Av = {Av:.0f} V/V")
        print(f"   - Av = {Av_dB:.1f} dB")
        
        # GBW estimation
        Cc = 700e-15  # Compensation capacitor
        GBW_est = gm_input / (2 * np.pi * Cc)
        
        print(f"\n4. Gain-Bandwidth Product:")
        print(f"   - Cc = {Cc*1e15:.0f} fF")
        print(f"   - GBW = {GBW_est/1e6:.1f} MHz")
        
        # Power consumption
        I_total = self.I_tail + 2*self.I_branch + 2*self.I_branch  # Simplified
        P_total = I_total * self.VDD
        
        print(f"\n5. Power Consumption:")
        print(f"   - I_total ≈ {I_total*1e6:.1f} μA")
        print(f"   - P_total = {P_total*1e6:.1f} μW")
        
        # Slew Rate
        SR = self.I_tail / Cc
        
        print(f"\n6. Slew Rate:")
        print(f"   - SR = {SR/1e6:.2f} V/μs")
        
        # Phase Margin estimation
        # Dominant pole: p1 = 1/(2π * Rout * Cc)
        # Second pole: p2 = gm_casc/(2π * C_L)
        p1 = 1 / (2 * np.pi * Rout * Cc)
        p2 = gm_casc_p / (2 * np.pi * self.CL)
        
        PM_est = 90 - np.arctan(GBW_est/p1) * 180/np.pi - np.arctan(GBW_est/p2) * 180/np.pi
        
        print(f"\n7. Stability Analysis:")
        print(f"   - Dominant pole p1 = {p1/1e3:.1f} kHz")
        print(f"   - Second pole p2 = {p2/1e6:.1f} MHz")
        print(f"   - Estimated Phase Margin = {PM_est:.1f}°")
        
        print(f"\n8. Design Check vs Specifications:")
        print(f"   - Gain: {Av_dB:.1f} dB {'✓' if Av_dB > self.gain_target else '✗'} (target: >{self.gain_target} dB)")
        print(f"   - GBW: {GBW_est/1e6:.1f} MHz {'✓' if GBW_est > self.GBW_target else '✗'} (target: >{self.GBW_target/1e6} MHz)")
        print(f"   - Power: {P_total*1e6:.1f} μW {'✓' if P_total < self.power_target else '✗'} (target: <{self.power_target*1e6} μW)")
        
        return {
            'gm_input': gm_input,
            'Rout': Rout,
            'Av': Av,
            'Av_dB': Av_dB,
            'GBW': GBW_est,
            'Power': P_total,
            'SR': SR,
            'PM_est': PM_est
        }
    
    def plot_frequency_response(self):
        """Plot estimated frequency response"""
        results = self.estimate_performance()
        
        # Create frequency vector
        f = np.logspace(3, 10, 1000)  # 1kHz to 10GHz
        w = 2 * np.pi * f
        
        # Transfer function: Av(s) = Av0 / (1 + s/(2π*p1))
        Av0 = results['Av']
        p1 = 1 / (2 * np.pi * results['Rout'] * 700e-15)
        
        # Simple 2-pole model
        H = Av0 / ((1 + 1j*w/(2*np.pi*p1)) * (1 + 1j*w/(2*np.pi*results['GBW']*2)))
        
        magnitude = 20 * np.log10(np.abs(H))
        phase = np.angle(H, deg=True)
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
        
        # Magnitude plot
        ax1.semilogx(f, magnitude, 'b-', linewidth=2)
        ax1.axhline(y=0, color='r', linestyle='--', alpha=0.5, label='0 dB')
        ax1.axvline(x=results['GBW'], color='g', linestyle='--', alpha=0.5, label=f'GBW = {results["GBW"]/1e6:.1f} MHz')
        ax1.set_xlabel('Frequency (Hz)')
        ax1.set_ylabel('Gain (dB)')
        ax1.set_title('Frequency Response - Magnitude')
        ax1.grid(True, which='both', linestyle='--', alpha=0.7)
        ax1.legend()
        ax1.set_xlim([1e3, 1e10])
        ax1.set_ylim([-20, results['Av_dB'] + 10])
        
        # Phase plot
        ax2.semilogx(f, phase, 'r-', linewidth=2)
        ax2.axhline(y=-135, color='orange', linestyle='--', alpha=0.5, label='-135° (45° PM)')
        ax2.axvline(x=results['GBW'], color='g', linestyle='--', alpha=0.5)
        ax2.set_xlabel('Frequency (Hz)')
        ax2.set_ylabel('Phase (degrees)')
        ax2.set_title('Frequency Response - Phase')
        ax2.grid(True, which='both', linestyle='--', alpha=0.7)
        ax2.legend()
        ax2.set_xlim([1e3, 1e10])
        ax2.set_ylim([-180, 0])
        
        plt.tight_layout()
        plt.savefig('frequency_response.png', dpi=150)
        print(f"\nFrequency response plot saved as 'frequency_response.png'")
        
    def optimize_design(self):
        """Optimize design for better performance"""
        print("\n" + "="*60)
        print("DESIGN OPTIMIZATION SUGGESTIONS")
        print("="*60)
        
        results = self.estimate_performance()
        
        if results['Av_dB'] < self.gain_target:
            print("\n1. GAIN TOO LOW - Suggestions:")
            print("   - Increase cascode transistor lengths (L) to boost ro")
            print("   - Increase bias currents to increase gm")
            print("   - Use gain-boosting techniques")
            
        if results['GBW'] < self.GBW_target:
            print("\n2. BANDWIDTH TOO LOW - Suggestions:")
            print("   - Increase tail current to boost gm")
            print("   - Reduce compensation capacitor Cc")
            print("   - Use smaller transistors for lower parasitic capacitance")
            
        if results['Power'] > self.power_target:
            print("\n3. POWER TOO HIGH - Suggestions:")
            print("   - Reduce bias currents")
            print("   - Use subthreshold operation for lower currents")
            print("   - Optimize transistor sizes for lower VOD")
            
        if results['PM_est'] < 55:
            print("\n4. PHASE MARGIN TOO LOW - Suggestions:")
            print("   - Increase compensation capacitor Cc")
            print("   - Add nulling resistor in series with Cc")
            print("   - Reduce load capacitance or increase drive strength")
            
        print("\n5. RECOMMENDED ADJUSTMENTS:")
        print("   - For better GBW: Increase I_tail to 60μA")
        print("   - For better gain: Increase L of cascode transistors to 0.3μm")
        print("   - For stability: Increase Cc to 1pF")
        print("   - Re-simulate with updated parameters")
    
    def generate_ltspice_commands(self):
        """Generate LTspice simulation commands for verification"""
        print("\n" + "="*60)
        print("LTSPICE SIMULATION COMMANDS")
        print("="*60)
        
        print("\nAdd these to your .cir file for comprehensive analysis:")
        print("""
* DC Operating Point
.op

* DC Sweep for Transfer Characteristic
.dc VINP 0 1.2 0.01

* AC Analysis
.ac dec 100 1k 10G
.save V(OUT)

* Transient Analysis for Slew Rate
.tran 0 100n 0 0.1n
.PARAM Vstep=0.5
Vstep INP 0 PULSE(0.6 1.1 10n 0.1n 0.1n 50n 100n)

* Noise Analysis
.noise V(OUT) VINP dec 100 1k 100M

* Monte Carlo for Process Variations
.step param mc 0 1 0.2
.param mc=0.9+0.2*random()
.model NMOS65 nmos (VTO={0.35+0.05*mc} ...)
.model PMOS65 pmos (VTO={-0.35+0.05*mc} ...)

* Performance Measurements
.meas ac GAIN max vdb(OUT)
.meas ac GBW when vdb(OUT)=0
.meas ac PM find vp(OUT) when vdb(OUT)=0
.meas tran SR max deriv(V(OUT))
.meas dc PWR avg power
.meas dc IDD avg I(VDD)
""")
    
    def create_optimization_script(self):
        """Create a script for automated optimization"""
        script = """#!/usr/bin/env python3
# Automated Optimization Script for Folded Cascode Opamp

import numpy as np

def optimize_opamp():
    # Design variables to optimize
    variables = {
        'I_tail': np.linspace(40e-6, 80e-6, 5),      # 40-80 μA
        'VOD_input': np.linspace(0.1, 0.2, 5),       # 100-200 mV
        'L_casc': np.linspace(0.2e-6, 0.4e-6, 5),   # 200-400 nm
        'Cc': np.linspace(500e-15, 1000e-15, 5),     # 500-1000 fF
    }
    
    best_score = -np.inf
    best_params = {}
    
    # Grid search (simplified)
    for I in variables['I_tail']:
        for VOD in variables['VOD_input']:
            # Calculate performance metrics
            gm = np.sqrt(2 * 100e-6 * (4.2e-6/0.2e-6) * I/2)
            GBW = gm / (2 * np.pi * 700e-15)
            Power = (I + 2*I/2 + 2*I/2) * 1.2
            
            # Score function (weighted)
            score = (GBW/100e6) * 0.4 + (1 - Power/500e-6) * 0.3
            
            if score > best_score:
                best_score = score
                best_params = {'I_tail': I, 'VOD': VOD, 'GBW': GBW, 'Power': Power}
    
    return best_params, best_score

if __name__ == "__main__":
    best_params, score = optimize_opamp()
    print(f"Best parameters: {best_params}")
    print(f"Score: {score:.3f}")
"""
