# Post-Layout Simulation Guide

## Overview
Post-layout simulation includes extracted parasitics (RC, CC) to verify performance after physical implementation.

## Simulation Flow

### 1. Extraction Process
```
Schematic → Layout → DRC/LVS → RC Extraction → Netlist → Simulation
```

### 2. Extraction Tools
- **Cadence**: Quantus QRC, StarRC
- **Mentor**: Calibre xRC
- **Synopsys**: StarRC
- **Open Source**: Magic with ext2spice

## Extracted Netlist Structure

### Typical Extracted Netlist
```spice
* Main circuit
M1 D G S B NMOS65 W=4.2u L=0.2u

* Extracted parasitics
C1 D G 0.5f
C2 D S 1.2f
C3 D B 0.3f
R1 D net1 5.2
C4 net1 G 0.2f
...
```

### Parasitic Components
1. **Device parasitics**: Cgs, Cgd, Cgb, Cds
2. **Interconnect RC**: Metal resistance, via resistance
3. **Coupling capacitance**: Between adjacent wires
4. **Substrate capacitance**: To bulk

## Expected Performance Degradation

### Typical Impact
| Parameter | Pre-layout | Post-layout | Degradation |
|-----------|------------|-------------|-------------|
| DC Gain   | 93dB       | 88-90dB     | 3-5dB       |
| GBW       | 114MHz     | 95-105MHz   | 10-15%      |
| Phase Margin | 55°*    | 45-50°      | 5-10°       |
| Power     | 173μW      | 180-190μW   | 5-10%       |
| Noise     | 50nV/√Hz   | 55-60nV/√Hz | 10-20%      |

*After optimization

## Critical Nets for Extraction

### 1. Output Node
- **Parasitics**: Largest impact on performance
- **Extraction**: Full RC network
- **Impact**: GBW, phase margin, stability

### 2. Cascode Nodes
- **Parasitics**: Moderate impact
- **Extraction**: Simplified RC
- **Impact**: Gain, frequency response

### 3. Input Gates
- **Parasitics**: Small impact
- **Extraction**: Capacitance only
- **Impact**: Noise, input capacitance

### 4. Supply Rails
- **Parasitics**: Resistance dominant
- **Extraction**: R network
- **Impact**: PSRR, IR drop

## Simulation Setup

### 1. Test Bench
```spice
* Post-layout test bench
.include "folded_cascode_extracted.cir"

* Power supplies
VDD VDD 0 DC 1.2
VSS VSS 0 DC 0

* Input signals
VINP INP 0 DC 0.6 AC 1 0
VINN INN 0 DC 0.6 AC 0 0

* Load
CL OUT 0 500f

* Analysis
.op
.ac dec 100 1k 1G
.tran 0 100n 0 0.1n
.noise V(OUT) VINP dec 100 1k 100M
```

### 2. Corner Analysis
```spice
* Include corner models
.lib 'models/65nm_tt.lib' TT
.lib 'models/65nm_ff.lib' FF
.lib 'models/65nm_ss.lib' SS
.lib 'models/65nm_fs.lib' FS
.lib 'models/65nm_sf.lib' SF

* Run all corners
.alter
.lib 'models/65nm_ff.lib' FF
.alter
.lib 'models/65nm_ss.lib' SS
...
```

### 3. Monte Carlo with Parasitics
```spice
* Statistical analysis with parasitics
.step param run 1 50 1
.param mc = gauss(0,1,3)

* Scale parasitics with process variation
.param R_scale = 1 + 0.2*mc
.param C_scale = 1 + 0.15*mc

* Apply scaling to extracted parasitics
C1 D G {0.5f*C_scale}
R1 D net1 {5.2*R_scale}
```

## Performance Verification

### 1. DC Operating Point
- **Check**: All transistors in saturation
- **Tolerance**: VDS > VDS,sat + 50mV
- **Action**: Adjust bias if needed

### 2. AC Response
- **Measure**: Gain, GBW, phase margin
- **Target**: GBW > 100MHz, PM > 55°
- **Action**: Tweak compensation if needed

### 3. Transient Response
- **Measure**: Slew rate, settling time
- **Target**: SR > 50V/μs, settling < 20ns
- **Action**: Increase tail current if needed

### 4. Noise Performance
- **Measure**: Input-referred noise
- **Target**: < 50nV/√Hz @ 1MHz
- **Action**: Increase input device size if needed

## Common Issues and Solutions

### Issue 1: GBW Reduction > 20%
**Cause**: Excessive output node capacitance
**Solution**:
- Reduce metal area at output
- Use higher metal layers (lower capacitance)
- Re-route to minimize parallel runs

### Issue 2: Phase Margin Drop > 15°
**Cause**: Parasitic poles from interconnect
**Solution**:
- Add nulling resistor (50-100Ω)
- Reduce compensation capacitor
- Increase cascode device sizes

### Issue 3: Gain Reduction > 6dB
**Cause**: Output resistance reduction
**Solution**:
- Increase cascode device lengths
- Improve current source matching
- Reduce parasitic conductance

### Issue 4: Power Increase > 15%
**Cause**: IR drop in supply rails
**Solution**:
- Widen power metal
- Add more vias
- Use multiple supply pins

## Optimization Loop

### Iteration Process
1. **Simulate** extracted netlist
2. **Identify** performance bottlenecks
3. **Modify** layout to reduce parasitics
4. **Re-extract** and re-simulate
5. **Verify** improvements

### Typical Iteration Count
- **Minor issues**: 1-2 iterations
- **Major issues**: 3-5 iterations
- **Complete redesign**: >5 iterations

## Sign-off Criteria

### Must Meet (100%)
- [ ] DC Gain > 70dB
- [ ] GBW > 100MHz
- [ ] Phase Margin > 55°
- [ ] Power < 500μW
- [ ] All transistors in saturation

### Should Meet (90%)
- [ ] Slew Rate > 50V/μs
- [ ] Settling time < 20ns
- [ ] Input noise < 50nV/√Hz
- [ ] Output swing > 0.8Vpp

### Nice to Have
- [ ] CMRR > 80dB
- [ ] PSRR > 70dB
- [ ] Offset < 5mV
- [ ] Area < 2500μm²

## Automation Scripts

### 1. Batch Simulation
```bash
#!/bin/bash
# Run all post-layout simulations
for corner in TT FF SS FS SF; do
    echo "Running $corner corner..."
    spectre +postlayout +corner=$corner testbench.scs
done
```

### 2. Results Extraction
```python
# Python script to parse simulation results
import re
import pandas as pd

def extract_performance(logfile):
    with open(logfile, 'r') as f:
        content = f.read()
    
    gain = re.search(r'GAIN\s*=\s*([\d.]+)', content)
    gbw = re.search(r'GBW\s*=\s*([\d.]+)', content)
    pm = re.search(r'PM\s*=\s*([\d.]+)', content)
    
    return {
        'Gain_dB': float(gain.group(1)) if gain else None,
        'GBW_MHz': float(gbw.group(1)) if gbw else None,
        'PM_deg': float(pm.group(1)) if pm else None,
    }
```

### 3. Report Generation
```python
# Generate performance report
def generate_report(results):
    report = "# Post-Layout Simulation Report\n\n"
    report += "## Performance Summary\n\n"
    report += "| Parameter | Value | Spec | Status |\n"
    report += "|-----------|-------|------|--------|\n"
    
    for param, data in results.items():
        status = "PASS" if data['value'] >= data['spec'] else "FAIL"
        report += f"| {param} | {data['value']} | {data['spec']} | {status} |\n"
    
    return report
```

## Conclusion

Post-layout simulation is critical for verifying that the physical implementation meets performance specifications. Key steps include:

1. **Complete extraction** of all parasitics
2. **Comprehensive simulation** of all corners
3. **Performance verification** against specifications
4. **Iterative optimization** if needed
5. **Final sign-off** before tape-out

The provided guidelines and scripts will help ensure a successful post-layout verification process for the folded cascode opamp design.