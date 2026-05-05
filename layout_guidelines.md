# Layout Guidelines for Folded Cascode Opamp

## Layout Overview
The layout of a folded cascode opamp requires careful attention to matching, parasitic reduction, and thermal considerations to ensure performance meets specifications.

## Floorplan

### Core Layout Dimensions
```
┌─────────────────────────────────────┐
│              VDD Rail               │
├─────────────────────────────────────┤
│  PMOS Current Sources (M5, M6)      │
│  PMOS Cascode (M3, M4)              │
│  Input Pair (M1, M2) - Centroid     │
│  NMOS Cascode (M9, M10)             │
│  NMOS Current Sources (M7, M8)      │
├─────────────────────────────────────┤
│              VSS Rail               │
└─────────────────────────────────────┘
```

### Estimated Dimensions
- **Width**: 50μm (core), 80μm (with bias), 150μm (with pads)
- **Height**: 50μm (core), 80μm (with bias), 150μm (with pads)
- **Total Area**: 2500μm² (core), 6400μm² (with bias), 22500μm² (with pads)

## Matching Requirements

### 1. Input Differential Pair (M1, M2) - CRITICAL
- **Layout**: Common-centroid with dummies
- **Orientation**: Same direction
- **Dummies**: 2 on each side
- **Interdigitation**: Yes
- **Symmetry**: Perfect left-right symmetry

```
Dummy | M1A | M2A | M2B | M1B | Dummy
      └─────┴─────┴─────┴─────┘
```

### 2. Current Mirrors (M5-M6, M7-M8)
- **Layout**: Interdigitated
- **Orientation**: Same direction
- **Dummies**: 1 on each side
- **Proximity**: As close as possible

### 3. Cascode Transistors (M3-M4, M9-M10)
- **Layout**: Paired side-by-side
- **Orientation**: Same direction
- **Dummies**: Optional but recommended

## Parasitic Reduction Techniques

### 1. High-Impedance Nodes
- **Output node**: Minimize metal area, use higher metal layers
- **Cascode nodes**: Keep routing short and wide
- **Gate nodes**: Use poly resistors for long connections

### 2. Capacitance Reduction
- **Use upper metal layers**: M4-M6 for critical nets
- **Avoid parallel runs**: Minimize coupling capacitance
- **Shielding**: Ground shields between sensitive signals

### 3. Resistance Reduction
- **Wide metals**: For high-current paths (VDD, VSS)
- **Multiple vias**: At all contact points
- **Diagonal routing**: Avoid 90° angles for current paths

## Thermal Considerations

### 1. Power Distribution
- **VDD/VSS rings**: Surround entire analog core
- **Decoupling capacitors**: On-chip near supply pins
- **Current density**: < 1mA/μm for metals

### 2. Thermal Gradients
- **Symmetry**: Balance power dissipation
- **Spacing**: Allow for heat dissipation
- **Substrate contacts**: Regular array around devices

## DRC and LVS Considerations

### 1. Design Rules
- **Minimum width**: Follow 65nm design rules
- **Spacing**: Account for lithography effects
- **Enclosure**: Proper via enclosure

### 2. LVS Matching
- **Device multipliers**: Properly defined
- **Net names**: Consistent with schematic
- **Pin locations**: Match schematic order

## Guard Rings and Isolation

### 1. Substrate Contacts
- **N-well contacts**: Around all PMOS devices
- **P-substrate contacts**: Around all NMOS devices
- **Spacing**: < 10μm between contacts

### 2. Guard Rings
```
┌─────────────────────────────┐
│      N-well Guard Ring      │
│  ┌─────────────────────┐  │
│  │    PMOS Devices     │  │
│  └─────────────────────┘  │
│      P+ Substrate Ring     │
│  ┌─────────────────────┐  │
│  │    NMOS Devices     │  │
│  └─────────────────────┘  │
│      N-well Guard Ring      │
└─────────────────────────────┘
```

## Pin Assignment

### 1. Signal Pins
- **INP, INN**: Differential inputs (center)
- **OUT**: Output (near output stage)
- **VBIAS1-4**: Bias voltages (grouped together)

### 2. Power Pins
- **VDD**: Multiple pins (top and bottom)
- **VSS**: Multiple pins (top and bottom)
- **VCM**: Common-mode reference

### 3. Test Pins
- **TEST_EN**: Enable for test modes
- **CALIB**: Calibration input
- **MONITOR**: Performance monitoring

## Post-Layout Extraction

### 1. Parasitic Extraction
- **RC extraction**: For all nets
- **Critical nets**: Output, cascode nodes, input gates
- **Coupling capacitance**: Between adjacent signals

### 2. Expected Parasitics
| Node | R (Ω) | C (fF) | Impact |
|------|-------|--------|--------|
| Output | 5-10 | 50-100 | GBW reduction |
| Cascode | 20-50 | 20-50 | Phase margin |
| Input | 100-200 | 10-20 | Noise increase |
| VDD | 1-2 | 200-500 | PSRR degradation |

### 3. Performance Impact
- **GBW**: Reduce by 10-20%
- **Phase Margin**: Reduce by 5-15°
- **Power**: Increase by 5-10%
- **Noise**: Increase by 10-20%

## Layout Verification Checklist

### Pre-tapeout Verification
- [ ] DRC clean (0 violations)
- [ ] LVS match (schematic vs layout)
- [ ] Antenna rules satisfied
- [ ] Density rules met
- [ ] Electrostatic discharge (ESD) protection
- [ ] Latch-up prevention
- [ ] Signal integrity check
- [ ] Power integrity check

### Matching Verification
- [ ] Input pair common-centroid
- [ ] Current mirrors interdigitated
- [ ] All devices same orientation
- [ ] Dummy devices present
- [ ] Symmetry maintained

### Parasitic Verification
- [ ] Critical net RC extracted
- [ ] Coupling capacitance minimized
- [ ] IR drop < 5% of VDD
- [ ] Electromigration safe

## Recommended Layout Tools

### 1. Cadence Virtuoso
- **Schematic**: Composer
- **Layout**: XL or L
- **Verification**: Assura or PVS

### 2. Mentor Graphics
- **Schematic**: Design Architect
- **Layout**: IC Station
- **Verification**: Calibre

### 3. Open Source
- **Schematic**: Xschem
- **Layout**: KLayout
- **Verification**: Magic

## Conclusion

A well-planned layout is essential for achieving the performance targets of the folded cascode opamp. Key considerations include:

1. **Matching**: Critical for offset and CMRR
2. **Parasitics**: Minimize for bandwidth and stability
3. **Thermal**: Balance for reliability
4. **Verification**: Comprehensive pre-tapeout checks

Following these guidelines will ensure a robust layout that meets all performance specifications while being manufacturable with high yield.