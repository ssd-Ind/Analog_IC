# Folded Cascode Opamp - Hand Calculations

## 1. Design Parameters
- **Technology**: 65nm CMOS
- **VDD**: 1.2V
- **VSS**: 0V
- **CL**: 500fF
- **GBW target**: 100MHz
- **Gain target**: >70dB (3162 V/V)
- **Power budget**: <500μW

## 2. Key Equations

### 2.1 Gain-Bandwidth Product
```
GBW = gm1 / (2π × Cc)    (for Miller compensation)
GBW = gm1 / (2π × CL)    (for load-dominated)
```
Where gm1 is transconductance of input pair.

### 2.2 DC Gain
```
Av = gm1 × Rout
Rout ≈ (gm_casc × ro_casc × ro_tail) || (gm_casc × ro_casc × ro_load)
```

### 2.3 Slew Rate
```
SR = I_TAIL / Cc    (for Miller compensation)
SR = I_TAIL / CL    (for load-dominated)
```

## 3. Transistor Sizing Calculations

### 3.1 Input Pair (PMOS M1, M2)
**Target gm1 for GBW:**
```
gm1 = 2π × GBW × CL
    = 2π × 100MHz × 500fF
    = 314 μS
```

**Choose overdrive voltage VOD,p = 150mV for good linearity**
```
I_DS = 0.5 × μp × Cox × (W/L) × VOD²
gm = 2 × I_DS / VOD
```

**For 65nm typical parameters (estimated):**
- μpCox ≈ 100 μA/V²
- VTH,p ≈ -0.35V

**Calculate required I_DS:**
```
I_DS = gm × VOD / 2
     = 314μS × 0.15V / 2
     = 23.55 μA per transistor
```

**Calculate W/L:**
```
(W/L) = 2 × I_DS / (μpCox × VOD²)
      = 2 × 23.55μA / (100μA/V² × 0.15²)
      = 2 × 23.55 / (100 × 0.0225)
      = 47.1 / 2.25
      = 20.93
```

**Choose L = 200nm (3× minimum) for better matching:**
```
W = 20.93 × 0.2μm = 4.19μm
```

**Final input pair:**
- M1, M2: W = 4.2μm, L = 0.2μm (W/L = 21)
- I_DS ≈ 24μA each
- Total tail current: I_TAIL = 48μA

### 3.2 Cascode PMOS (M3, M4)
**Design for maximum output swing:**
- Need VDS,sat ≈ 100mV for proper operation
- Choose same current density as input pair

**Since current is same (24μA):**
```
(W/L)_casc = (W/L)_input × (VOD_input / VOD_casc)²
           = 21 × (0.15 / 0.1)²
           = 21 × 2.25 = 47.25
```

**Choose L = 0.2μm for matching:**
```
W = 47.25 × 0.2μm = 9.45μm
```

**Final cascode PMOS:**
- M3, M4: W = 9.5μm, L = 0.2μm

### 3.3 NMOS Current Sources (M7, M8)
**Carry folded current:**
- I_DS = 24μA each
- Choose VOD,n = 150mV

**For NMOS 65nm typical:**
- μnCox ≈ 200 μA/V²
- VTH,n ≈ 0.35V

**Calculate W/L:**
```
(W/L) = 2 × I_DS / (μnCox × VOD²)
      = 2 × 24μA / (200μA/V² × 0.15²)
      = 48 / (200 × 0.0225)
      = 48 / 4.5 = 10.67
```

**Choose L = 0.3μm for high output impedance:**
```
W = 10.67 × 0.3μm = 3.2μm
```

**Final NMOS current sources:**
- M7, M8: W = 3.2μm, L = 0.3μm

### 3.4 PMOS Current Sources (M5, M6)
**Provide bias current for cascode NMOS:**
- Need additional 24μA for NMOS cascode branch
- Total I_DS = 48μA each

**Choose VOD,p = 150mV:**
```
(W/L) = 2 × 48μA / (100μA/V² × 0.15²)
      = 96 / (100 × 0.0225)
      = 96 / 2.25 = 42.67
```

**Choose L = 0.3μm:**
```
W = 42.67 × 0.3μm = 12.8μm
```

**Final PMOS current sources:**
- M5, M6: W = 12.8μm, L = 0.3μm

### 3.5 NMOS Cascode (M9, M10)
**Same approach as PMOS cascode:**
- I_DS = 24μA
- VOD,n = 100mV

```
(W/L) = 2 × 24μA / (200μA/V² × 0.1²)
      = 48 / (200 × 0.01)
      = 48 / 2 = 24
```

**Choose L = 0.2μm:**
```
W = 24 × 0.2μm = 4.8μm
```

**Final NMOS cascode:**
- M9, M10: W = 4.8μm, L = 0.2μm

## 4. Bias Circuit Design

### 4.1 Reference Current Generation
**Use bandgap or external reference:**
- I_REF = 10μA (for low power)
- Mirror ratios to generate all bias currents

### 4.2 Bias Voltages
**VBIAS1 (for M5, M6):**
```
VBIAS1 = VDD - |VTH,p| - VOD,p
       = 1.2V - 0.35V - 0.15V = 0.7V
```

**VBIAS2 (for M7, M8):**
```
VBIAS2 = VTH,n + VOD,n
       = 0.35V + 0.15V = 0.5V
```

**VBIAS3 (for M3, M4):**
```
VBIAS3 = VIN,CM + VGS,p - VOD,casc
       ≈ 0.6V + 0.5V - 0.1V = 1.0V
```

**VBIAS4 (for M9, M10):**
```
VBIAS4 = VOUT,CM - VGS,n + VOD,casc
       ≈ 0.6V - 0.5V + 0.1V = 0.2V
```

## 5. Performance Estimation

### 5.1 Output Resistance
**PMOS cascode output resistance:**
```
ro,p ≈ 1 / (λp × I_DS) ≈ 1 / (0.1V⁻¹ × 24μA) ≈ 417kΩ
gm_casc,p ≈ 2 × 24μA / 0.1V = 480μS
Rout_p ≈ gm_casc,p × ro,p × ro_tail ≈ 480μS × 417kΩ × 417kΩ ≈ 83GΩ
```

**NMOS cascode output resistance:**
```
ro,n ≈ 1 / (λn × I_DS) ≈ 1 / (0.08V⁻¹ × 24μA) ≈ 521kΩ
gm_casc,n ≈ 2 × 24μA / 0.1V = 480μS
Rout_n ≈ gm_casc,n × ro,n × ro_load ≈ 480μS × 521kΩ × 521kΩ ≈ 130GΩ
```

**Total parallel output resistance:**
```
Rout = Rout_p || Rout_n ≈ 50GΩ
```

### 5.2 DC Gain
```
Av = gm1 × Rout = 314μS × 50GΩ = 15,700 V/V ≈ 84dB
```

### 5.3 Power Consumption
**Total current:**
- Input pair: 48μA
- PMOS current sources: 96μA
- NMOS current sources: 48μA
- Bias circuits: ~20μA
- **Total**: ~212μA

**Power:**
```
P = I_total × VDD = 212μA × 1.2V = 254μW (<500μW target)
```

### 5.4 Slew Rate
```
SR = I_TAIL / CL = 48μA / 500fF = 96V/ms = 0.096V/μs
```
*Note: This is low - may need increased tail current or compensation capacitor*

## 6. Compensation Design

### 6.1 Miller Compensation
**Choose Cc for 60° phase margin:**
```
Cc ≥ (gm1 / gm_casc) × CL × 2 (rule of thumb)
   ≥ (314μS / 480μS) × 500fF × 2
   ≥ 0.654 × 1000fF = 654fF
```

**Choose Cc = 700fF**

**GBW with compensation:**
```
GBW = gm1 / (2π × Cc) = 314μS / (2π × 700fF) = 71MHz
```

**Slew rate with compensation:**
```
SR = I_TAIL / Cc = 48μA / 700fF = 68.6V/ms = 0.069V/μs
```

## 7. Summary of Initial Sizes

| Transistor | Type | W (μm) | L (μm) | W/L | I_DS (μA) | VOD (mV) |
|------------|------|--------|--------|-----|-----------|----------|
| M1, M2     | PMOS | 4.2    | 0.2    | 21  | 24        | 150      |
| M3, M4     | PMOS | 9.5    | 0.2    | 47.5| 24        | 100      |
| M5, M6     | PMOS | 12.8   | 0.3    | 42.7| 48        | 150      |
| M7, M8     | NMOS | 3.2    | 0.3    | 10.7| 24        | 150      |
| M9, M10    | NMOS | 4.8    | 0.2    | 24  | 24        | 100      |

## 8. Next Steps
1. Implement these sizes in LTspice
2. Simulate DC operating points
3. Adjust sizes based on simulation results
4. Add bias circuitry
5. Perform AC and transient analysis