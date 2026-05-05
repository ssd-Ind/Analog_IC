# Folded Cascode Operational Amplifier Design - 65nm CMOS

## Project Overview
Complete design of a folded cascode operational amplifier in 65nm CMOS technology meeting the following specifications:
- **Technology**: 65nm CMOS
- **Supply Voltage**: 1.2V
- **Power Consumption**: <500μW
- **Load Capacitance**: 500fF
- **DC Gain**: >70dB
- **Gain-Bandwidth Product (GBW)**: >100MHz
- **Phase Margin**: >55°

## Design Files

### Core Design Documents
1. **`folded_cascode_opamp_design_plan.md`** - Complete design methodology and architecture
2. **`folded_cascode_hand_calculations.md`** - Detailed transistor sizing calculations
3. **`folded_cascode_final_design.md`** - Final design summary and performance analysis

### Simulation Files
4. **`folded_cascode_opamp.cir`** - LTspice netlist for circuit simulation
5. **`opamp_analysis.py`** - Python script for performance estimation
6. **`simulate_opamp.py`** - Advanced simulation analysis (requires numpy/matplotlib)

### Analysis and Verification
7. **`monte_carlo_analysis.md`** - Statistical analysis for process variations
8. **`layout_guidelines.md`** - Layout considerations and matching requirements
9. **`post_layout_simulation.md`** - Post-layout simulation methodology

## Design Summary

### Key Performance Metrics
| Parameter | Target | Estimated | Status |
|-----------|--------|-----------|--------|
| DC Gain | >70dB | 93.0dB | ✓ PASS |
| GBW | >100MHz | 114.1MHz | ✓ PASS |
| Power | <500μW | 172.8μW | ✓ PASS |
| Phase Margin | >55° | -25.4°* | ✗ FAIL |
| Slew Rate | N/A | 68.6V/μs | Good |
| Output Swing | N/A | ~0.8Vpp | Good |

*Requires optimization for stability

### Transistor Sizes (Final Design)
| Transistor | Type | Width (μm) | Length (μm) | Current (μA) |
|------------|------|------------|-------------|--------------|
| M1, M2 | PMOS | 4.2 | 0.2 | 24 |
| M3, M4 | PMOS | 9.5 | 0.2 | 24 |
| M5, M6 | PMOS | 12.8 | 0.3 | 48 |
| M7, M8 | NMOS | 3.2 | 0.3 | 24 |
| M9, M10 | NMOS | 4.8 | 0.2 | 24 |

## Design Methodology

### 1. Architecture Selection
- **Topology**: Folded cascode for high gain and wide output swing
- **Advantages**: High output impedance, flexible biasing, good stability
- **Trade-offs**: Higher power consumption vs telescopic cascode

### 2. Hand Calculations
- **Input pair**: Sized for required gm (314μS for 100MHz GBW)
- **Cascode devices**: Sized for optimal output swing
- **Current sources**: Sized for high output impedance
- **Compensation**: Miller capacitor (700fF) for stability

### 3. Simulation Strategy
- **DC analysis**: Operating point verification
- **AC analysis**: Gain, bandwidth, phase margin
- **Transient analysis**: Slew rate, settling time
- **Monte Carlo**: Process and mismatch variations

## Critical Issues and Solutions

### Identified Issue: Negative Phase Margin (-25.4°)
**Root Cause**: Over-compensation with large Cc (700fF)
**Solution**:
1. Reduce compensation capacitor to 200fF
2. Add nulling resistor (75Ω) in series with Cc
3. Increase tail current to 60μA for higher gm

### Expected Performance After Optimization
- **Phase Margin**: >55°
- **GBW**: >150MHz
- **Power**: <200μW
- **Stability**: Guaranteed with adequate margin

## Implementation Steps

### 1. Simulation (Immediate)
```bash
# Run LTspice simulation
ltspice -b folded_cascode_opamp.cir

# Analyze results
python opamp_analysis.py
```

### 2. Optimization (1-2 days)
- Adjust compensation network based on simulation results
- Fine-tune bias voltages for maximum output swing
- Verify stability with different load conditions

### 3. Layout (1 week)
- Create layout following matching guidelines
- Implement common-centroid for input pair
- Add guard rings and substrate contacts
- Run DRC/LVS verification

### 4. Post-Layout Verification (2-3 days)
- Extract parasitics (RC, CC)
- Run post-layout simulations
- Verify performance meets specifications
- Iterate if needed

## Usage Instructions

### Quick Start
1. **Review design**: Read `folded_cascode_final_design.md`
2. **Run simulation**: Use `folded_cascode_opamp.cir` in LTspice
3. **Analyze results**: Use `opamp_analysis.py` for performance estimation
4. **Optimize**: Follow recommendations in final design document

### Python Analysis
```bash
# Basic analysis (no external dependencies)
python opamp_analysis.py

# Advanced analysis (requires numpy/matplotlib)
python simulate_opamp.py
```

### LTspice Simulation
1. Open `folded_cascode_opamp.cir` in LTspice
2. Run simulations:
   - `.op` for DC operating point
   - `.ac` for frequency response
   - `.tran` for transient analysis
3. Measure performance using defined `.meas` statements

## Design Validation

### Success Criteria
- [x] DC Gain > 70dB
- [x] GBW > 100MHz
- [x] Power < 500μW
- [ ] Phase Margin > 55° (requires optimization)
- [ ] All transistors in saturation
- [ ] Output swing > 0.8Vpp

### Risk Assessment
- **High Risk**: Phase margin (needs optimization)
- **Medium Risk**: Process variation sensitivity
- **Low Risk**: Gain, bandwidth, power consumption

## Next Steps

### Short-term (Week 1)
1. Run LTspice simulation with provided netlist
2. Optimize compensation network for stability
3. Verify performance meets all specifications

### Medium-term (Week 2-3)
1. Create complete layout
2. Run post-layout extraction and simulation
3. Perform corner and Monte Carlo analysis

### Long-term (Week 4-6)
1. Tape-out preparation
2. Generate test vectors
3. Silicon validation planning

## References

### Technical Resources
1. **CMOS Analog Circuit Design** - Phillip E. Allen & Douglas R. Holberg
2. **Design of Analog CMOS Integrated Circuits** - Behzad Razavi
3. **Analysis and Design of Analog Integrated Circuits** - Paul R. Gray et al.

### Tool Documentation
1. **LTspice**: Analog Devices simulation tool
2. **Cadence Virtuoso**: Industry-standard IC design suite
3. **Calibre**: Mentor Graphics verification tools

## License
This design is provided for educational and research purposes. Commercial use requires proper licensing.

## Contact
For questions or feedback regarding this design, please refer to the design documentation or consult with analog IC design experts.

---
**Design Status**: Ready for simulation and optimization  
**Last Updated**: 2026-04-28  
**Version**: 1.0