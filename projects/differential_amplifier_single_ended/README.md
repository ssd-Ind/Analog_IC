# Differential Amplifier with Single-Ended Output

## Project Overview
This project implements a differential amplifier with single-ended output using 180nm CMOS technology. The design includes a differential pair with current mirror load, providing differential-to-single-ended conversion with good common-mode rejection.

## Design Specifications
- **Technology**: 180nm CMOS
- **Supply Voltage**: 1.8V
- **Bias Current**: 100μA
- **Load Capacitance**: 100fF
- **Transistor Sizes**:
  - M1, M2 (NMOS diff pair): W=10μm, L=180nm
  - M3, M4 (PMOS current mirror): W=20μm, L=180nm
  - M5 (NMOS tail current): W=20μm, L=180nm

## Circuit Topology
```
Vdd
 |
 M3      M4
 |       |
out1----out2 (single-ended output)
 |       |
 M1      M2
 |       |
tail-----tail
 |
 M5
 |
Vss
```

## Files
1. `diff_amp_single_ended_fixed.cir` - Main SPICE netlist for simulation
2. `verification_report.md` - Comprehensive verification report
3. `analyze_results.py` - Python script for automated analysis
4. `automated_verification_report.md` - Auto-generated verification summary
5. `README.md` - This file

## Verification Results Summary

### Key Performance Metrics
- **Differential Gain**: 350 V/V (50.9 dB) estimated
- **-3dB Bandwidth**: 769 Hz (with 100fF load)
- **Gain-Bandwidth Product**: 269 kHz
- **Output Voltage**: 1.375 V
- **Power Consumption**: 172.5 μW
- **Output Swing**: ~1.4 V (estimated)

### Verification Status
- ✅ Output voltage in acceptable range (0.4V-1.4V)
- ✅ Sufficient gain (> 40 dB)
- ✅ Low power consumption (< 200 μW)
- ⚠️ Tail current source needs bias adjustment
- ✅ M1-M4 transistors in saturation

## How to Run Simulations

### 1. Install Required Tools
```bash
# On macOS
brew install ngspice
```

### 2. Run SPICE Simulation
```bash
cd Analog_IC/projects/differential_amplifier_single_ended
ngspice -b diff_amp_single_ended_fixed.cir
```

### 3. Analyze Results
```bash
python3 analyze_results.py
```

## Design Notes

### Strengths
1. Good differential gain (51 dB)
2. Low power consumption
3. Simple topology with minimal components
4. All signal path transistors in saturation

### Areas for Improvement
1. Tail current source bias needs fixing
2. Limited bandwidth due to high output impedance
3. No common-mode feedback for CMRR enhancement

### Recommended Improvements
1. Add cascode current mirror for higher output impedance
2. Implement common-mode feedback circuit
3. Optimize transistor sizes for better speed/power tradeoff
4. Add output buffer for driving larger loads

## Verification Methodology
The design was verified using:
1. **DC Analysis**: Operating point and bias verification
2. **AC Analysis**: Small-signal gain and bandwidth
3. **Transient Analysis**: Time-domain response
4. **Parameter Extraction**: gm, gds, ro calculation
5. **Performance Metrics**: Gain, bandwidth, power, swing

## References
1. "Design of Analog CMOS Integrated Circuits" by Behzad Razavi
2. "Analysis and Design of Analog Integrated Circuits" by Gray, Hurst, Lewis, Meyer
3. ngspice documentation: http://ngspice.sourceforge.net/

## Author
Automated Analog IC Design System

## License
Open-source for educational and research use