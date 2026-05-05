#!/usr/bin/env python3
"""
Folded Cascode Opamp Analysis - Simplified Version
"""

import math

class OpampAnalyzer:
    def __init__(self):
        # Technology parameters (65nm CMOS)
        self.VDD = 1.2  # V
        self.VTH_n = 0.35  # V
        self.VTH_p = -0.35  # V
        self.mu_n = 350e-4  # m²/V·s (converted)
        self.mu_p = 100e-4  # m²/V·s
        self.Cox = 25e-3    # F/m²
        self.lambda_n = 0.08  # V⁻¹
        self.lambda_p = 0.1   # V⁻¹
        
        # Design specs
        self.CL = 500e-15  # 500fF
        self.GBW_target = 100e6  # 100MHz
        self.gain_target_db = 70  # dB
        self.power_target = 500e-6  # 500μW
        
        # Transistor sizes (from hand calculations)
        self.sizes = {
            'M1_M2': {'W': 4.2e-6, 'L': 0.2e-6, 'type': 'PMOS', 'I_DS': 24e-6, 'VOD': 0.15},
            'M3_M4': {'W': 9.5e-6, 'L': 0.2e-6, 'type': 'PMOS', 'I_DS': 24e-6, 'VOD': 0.10},
            'M5_M6': {'W': 12.8e-6, 'L': 0.3e-6, 'type': 'PMOS', 'I_DS': 48e-6, 'VOD': 0.15},
            'M7_M8': {'W': 3.2e-6, 'L': 0.3e-6, 'type': 'NMOS', 'I_DS': 24e-6, 'VOD': 0.15},
            'M9_M10': {'W': 4.8e-6, 'L': 0.2e-6, 'type': 'NMOS', 'I_DS': 24e-6, 'VOD': 0.10},
        }
        
    def calculate_beta(self, W, L, is_pmos=False):
        """Calculate beta = μ*Cox*(W/L)"""
        if is_pmos:
            return self.mu_p * self.Cox * (W/L)
        else:
            return self.mu_n * self.Cox * (W/L)
    
    def calculate_gm(self, beta, I_DS):
        """Calculate transconductance gm = sqrt(2*β*I_DS)"""
        return math.sqrt(2 * beta * I_DS)
    
    def calculate_ro(self, I_DS, lambda_param):
        """Calculate output resistance ro = 1/(λ*I_DS)"""
        return 1 / (lambda_param * I_DS)
    
    def analyze_performance(self):
        print("=" * 70)
        print("FOLDED CASCODE OPAMP PERFORMANCE ANALYSIS")
        print("=" * 70)
        
        # 1. Calculate gm for input pair
        beta_input = self.calculate_beta(
            self.sizes['M1_M2']['W'],
            self.sizes['M1_M2']['L'],
            is_pmos=True
        )
        gm_input = self.calculate_gm(beta_input, self.sizes['M1_M2']['I_DS'])
        
        print(f"\n1. INPUT STAGE:")
        print(f"   Beta = {beta_input*1e6:.2f} uA/V^2")
        print(f"   gm = {gm_input*1e6:.1f} uS")
        print(f"   I_DS = {self.sizes['M1_M2']['I_DS']*1e6:.1f} uA")
        print(f"   VOD = {self.sizes['M1_M2']['VOD']*1e3:.0f} mV")
        
        # 2. Calculate output resistance
        ro_pmos = self.calculate_ro(self.sizes['M3_M4']['I_DS'], self.lambda_p)
        ro_nmos = self.calculate_ro(self.sizes['M9_M10']['I_DS'], self.lambda_n)
        
        # Cascode gm
        beta_casc_p = self.calculate_beta(
            self.sizes['M3_M4']['W'],
            self.sizes['M3_M4']['L'],
            is_pmos=True
        )
        gm_casc_p = self.calculate_gm(beta_casc_p, self.sizes['M3_M4']['I_DS'])
        
        beta_casc_n = self.calculate_beta(
            self.sizes['M9_M10']['W'],
            self.sizes['M9_M10']['L'],
            is_pmos=False
        )
        gm_casc_n = self.calculate_gm(beta_casc_n, self.sizes['M9_M10']['I_DS'])
        
        # Output resistance (simplified cascode)
        Rout_p = gm_casc_p * ro_pmos * ro_pmos
        Rout_n = gm_casc_n * ro_nmos * ro_nmos
        Rout = 1 / (1/Rout_p + 1/Rout_n)
        
        print(f"\n2. OUTPUT RESISTANCE:")
        print(f"   ro_pmos = {ro_pmos/1e6:.1f} MOhm")
        print(f"   ro_nmos = {ro_nmos/1e6:.1f} MOhm")
        print(f"   gm_casc_p = {gm_casc_p*1e6:.1f} uS")
        print(f"   gm_casc_n = {gm_casc_n*1e6:.1f} uS")
        print(f"   Rout = {Rout/1e9:.1f} GOhm")
        
        # 3. DC Gain
        Av = gm_input * Rout
        Av_db = 20 * math.log10(Av) if Av > 0 else 0
        
        print(f"\n3. DC GAIN:")
        print(f"   Av = {Av:.0f} V/V")
        print(f"   Av = {Av_db:.1f} dB")
        
        # 4. Gain-Bandwidth Product
        Cc = 700e-15  # Compensation capacitor
        GBW = gm_input / (2 * math.pi * Cc)
        
        print(f"\n4. GAIN-BANDWIDTH PRODUCT:")
        print(f"   Cc = {Cc*1e15:.0f} fF")
        print(f"   GBW = {GBW/1e6:.1f} MHz")
        
        # 5. Power consumption
        I_total = 48e-6 + 2*24e-6 + 2*24e-6  # Simplified: tail + 2 branches
        P_total = I_total * self.VDD
        
        print(f"\n5. POWER CONSUMPTION:")
        print(f"   I_total ~ {I_total*1e6:.1f} uA")
        print(f"   P_total = {P_total*1e6:.1f} uW")
        
        # 6. Slew Rate
        SR = 48e-6 / Cc  # I_tail / Cc
        
        print(f"\n6. SLEW RATE:")
        print(f"   SR = {SR/1e6:.3f} V/us")
        
        # 7. Phase Margin estimation
        p1 = 1 / (2 * math.pi * Rout * Cc)
        p2 = gm_casc_p / (2 * math.pi * self.CL)
        
        # Calculate phase margin
        phase_p1 = math.atan(GBW/p1) * 180/math.pi
        phase_p2 = math.atan(GBW/p2) * 180/math.pi
        PM_est = 90 - phase_p1 - phase_p2
        
        print(f"\n7. STABILITY ANALYSIS:")
        print(f"   Dominant pole p1 = {p1/1e3:.2f} kHz")
        print(f"   Second pole p2 = {p2/1e6:.2f} MHz")
        print(f"   Phase shift from p1: {phase_p1:.1f}°")
        print(f"   Phase shift from p2: {phase_p2:.1f}°")
        print(f"   Estimated Phase Margin = {PM_est:.1f}°")
        
        # 8. Design verification
        print(f"\n8. DESIGN VERIFICATION:")
        print(f"   Gain: {Av_db:.1f} dB vs {self.gain_target_db} dB target: {'PASS' if Av_db > self.gain_target_db else 'FAIL'}")
        print(f"   GBW: {GBW/1e6:.1f} MHz vs {self.GBW_target/1e6} MHz target: {'PASS' if GBW > self.GBW_target else 'FAIL'}")
        print(f"   Power: {P_total*1e6:.1f} uW vs {self.power_target*1e6} uW target: {'PASS' if P_total < self.power_target else 'FAIL'}")
        print(f"   Phase Margin: {PM_est:.1f} deg vs 55 deg target: {'PASS' if PM_est > 55 else 'FAIL'}")
        
        return {
            'gm_input': gm_input,
            'Rout': Rout,
            'Av': Av,
            'Av_db': Av_db,
            'GBW': GBW,
            'Power': P_total,
            'SR': SR,
            'PM_est': PM_est,
            'p1': p1,
            'p2': p2
        }
    
    def suggest_optimizations(self, results):
        print("\n" + "="*70)
        print("OPTIMIZATION SUGGESTIONS")
        print("="*70)
        
        suggestions = []
        
        if results['Av_db'] < self.gain_target_db:
            suggestions.append("GAIN TOO LOW:")
            suggestions.append("  - Increase cascode transistor lengths (L=0.3μm → 0.4μm)")
            suggestions.append("  - Increase bias currents slightly (I_tail=48μA → 60μA)")
            suggestions.append("  - Use longer channel for current sources (L=0.3μm → 0.5μm)")
        
        if results['GBW'] < self.GBW_target:
            suggestions.append("\nBANDWIDTH TOO LOW:")
            suggestions.append("  - Increase tail current (I_tail=48uA -> 60uA)")
            suggestions.append("  - Reduce compensation capacitor (Cc=700fF -> 500fF)")
            suggestions.append("  - Increase input pair width (W=4.2um -> 6um)")
        
        if results['Power'] > self.power_target:
            suggestions.append("\nPOWER TOO HIGH:")
            suggestions.append("  - Reduce all bias currents by 20%")
            suggestions.append("  - Operate transistors in moderate inversion")
            suggestions.append("  - Reduce supply voltage if possible (1.2V -> 1.1V)")
        
        if results['PM_est'] < 55:
            suggestions.append("\nPHASE MARGIN TOO LOW:")
            suggestions.append("  - Increase compensation capacitor (Cc=700fF -> 1pF)")
            suggestions.append("  - Add nulling resistor Rc=100 Ohm in series with Cc")
            suggestions.append("  - Reduce load capacitance if possible")
        
        if not suggestions:
            suggestions.append("\nDESMEETS ALL SPECIFICATIONS!")
            suggestions.append("  - Consider further optimization for margin")
        
        suggestions.append("\nRECOMMENDED NEXT STEPS:")
        suggestions.append("  1. Run LTspice simulation with provided .cir file")
        suggestions.append("  2. Adjust transistor sizes based on simulation results")
        suggestions.append("  3. Add common-mode feedback for fully-differential operation")
        suggestions.append("  4. Perform Monte Carlo analysis for process variations")
        suggestions.append("  5. Create layout with proper matching and dummies")
        
        for suggestion in suggestions:
            print(suggestion)
    
    def generate_ltspice_testbench(self):
        print("\n" + "="*70)
        print("LTSPICE TEST BENCH FOR TRANSIENT ANALYSIS")
        print("="*70)
        
        testbench = """
* Transient Analysis Test Bench
VDD VDD 0 DC 1.2
VSS VSS 0 DC 0

* Input pulse for slew rate measurement
Vin INP 0 PULSE(0.6 1.1 10n 0.1n 0.1n 50n 100n)
Vcm INN 0 DC 0.6

* Load
CL OUT 0 500f

* Include your folded cascode circuit here
* .include folded_cascode_opamp.cir

* Analysis commands
.tran 0 100n 0 0.1n

* Measurements
.meas tran rise_time TRIG v(OUT) VAL=0.65 TD=10n RISE=1
+ TARG v(OUT) VAL=1.15 TD=10n RISE=1
.meas tran fall_time TRIG v(OUT) VAL=1.15 TD=60n FALL=1
+ TARG v(OUT) VAL=0.65 TD=60n FALL=1
.meas tran slew_rate_pos PARAM='(1.15-0.65)/rise_time'
.meas tran slew_rate_neg PARAM='(1.15-0.65)/fall_time'

* Settling time measurement
.meas tran settling_time_1pct TRIG v(OUT) VAL=1.149 TD=10n RISE=1
+ TARG v(OUT) VAL=1.151 TD=10n RISE=1
.meas tran overshoot MAX v(OUT) FROM=10n TO=30n

.end
"""
        print(testbench)

def main():
    analyzer = OpampAnalyzer()
    results = analyzer.analyze_performance()
    analyzer.suggest_optimizations(results)
    analyzer.generate_ltspice_testbench()
    
    # Save results to file
    with open('opamp_performance_summary.txt', 'w') as f:
        f.write("Folded Cascode Opamp Performance Summary\n")
        f.write("="*50 + "\n")
        f.write(f"DC Gain: {results['Av_db']:.1f} dB ({results['Av']:.0f} V/V)\n")
        f.write(f"GBW: {results['GBW']/1e6:.1f} MHz\n")
        f.write(f"Power: {results['Power']*1e6:.1f} μW\n")
        f.write(f"Slew Rate: {results['SR']/1e6:.3f} V/μs\n")
        f.write(f"Phase Margin: {results['PM_est']:.1f}°\n")
        f.write(f"Dominant Pole: {results['p1']/1e3:.2f} kHz\n")
        f.write(f"Second Pole: {results['p2']/1e6:.2f} MHz\n")
    
    print(f"\nPerformance summary saved to 'opamp_performance_summary.txt'")

if __name__ == "__main__":
    main()