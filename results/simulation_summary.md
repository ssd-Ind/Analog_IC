# Differential Pair Amplifier Simulation Summary
## SkyWater PDK Sky130 Technology

### Simulation Overview
- **Technology**: SkyWater PDK Sky130 (180nm)
- **Supply Voltage**: 1.8V
- **Tail Current**: 100μA
- **Circuit**: Differential pair with current mirror load
- **Analysis Types**: DC operating point, AC frequency response, Transient analysis

### Key Results from Simulation Log

#### 1. DC Operating Point
```
Output 1 Voltage: 0.909853 V
Output 2 Voltage: 0.851563 V  
Input Voltage: 0.9 V
Tail Voltage: 0.209238 V
Bias Voltage: -5.95953 V
```

#### 2. AC Analysis (Frequency Response)
- AC analysis completed successfully with 91 frequency points
- Data saved to: `ac_gain.txt` and `ac_raw.txt`
- Frequency range: 1Hz to 1GHz (decade sweep)

#### 3. Transient Analysis
- Input: 1MHz sine wave, 1mV peak-to-peak (0.5mV amplitude)
- Duration: 2μs (2 periods)
- Data saved to: `transient.txt`
- 2008 data points collected

#### 4. DC Sweep
- Differential input sweep: -10mV to +10mV
- 201 data points
- Data saved to: `dc_sweep.txt`

### Generated Plots
Plots are available in: `Analog_IC/results/plots/`

1. **DC Sweep Plot** (`dc_sweep_plot.png`): Output voltages vs differential input
2. **Summary Plot** (`summary_plot.png`): Comprehensive view with key measurements
3. **HTML Viewer** (`plot_viewer.html`): Interactive web interface

### How to View Results

#### Option 1: Direct File Access
```
file:///Users/ssd/VSCode_Proj/Analog_IC/results/plots/plot_viewer.html
```

#### Option 2: HTTP Server (already running on port 8080)
```
http://localhost:8080/Analog_IC/results/plots/plot_viewer.html
```

#### Option 3: Command Line
```bash
# View simulation log
cat Analog_IC/results/simulation_comprehensive.log

# View raw data files
head -20 Analog_IC/results/ac_gain.txt
head -20 Analog_IC/results/transient.txt
```

### Circuit Details
- **NMOS Transistors (M1, M2)**: W=10μ, L=180n
- **PMOS Load (M3, M4)**: W=20μ, L=180n  
- **Tail Current Source (M5)**: W=20μ, L=180n
- **Load Capacitors**: 100fF
- **Load Resistors**: 10kΩ

### Simulation Notes
- Used custom SkyWater PDK model subset (`sky130_custom.lib`)
- Simulation executed using ngspice in batch mode
- All analyses (DC, AC, Transient) completed successfully
- Data files are in ngspice raw format for further processing

### Next Steps for Detailed Analysis
1. Parse the raw data files to extract gain and phase margin metrics
2. Calculate unity gain frequency and phase margin from AC data
3. Measure amplification factor from transient response
4. Determine input/output swing limits from DC sweep

### Files Generated
```
Analog_IC/results/
├── ac_gain.txt          # AC gain and phase data
├── ac_raw.txt           # Raw AC analysis results
├── dc_sweep.txt         # DC transfer characteristic
├── transient.txt        # Transient response data
├── simulation_comprehensive.log  # Full simulation log
└── plots/
    ├── dc_sweep_plot.png
    ├── summary_plot.png
    └── plot_viewer.html
```

*Summary generated on: Sun Apr 19 13:06:51 2026*