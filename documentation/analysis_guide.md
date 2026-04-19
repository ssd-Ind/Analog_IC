# Analysis Guide for Analog IC Design

This guide covers the analysis of simulation results for analog IC design. It includes techniques for extracting performance metrics, generating reports, and using the provided Python analysis scripts.

## Analysis Workflow Overview

### Typical Analysis Pipeline
1. **Run simulation** → Generate raw data
2. **Load results** → Parse simulation output
3. **Extract metrics** → Calculate performance parameters
4. **Generate plots** → Visualize results
5. **Create report** → Document findings
6. **Compare with specs** → Verify design meets requirements

## Using the Analysis Script

### analyze_results.py
The main analysis script provides comprehensive result processing.

**Basic Usage:**
```bash
python3 Analog_IC/scripts/analysis/analyze_results.py simulation_results.json
```

**Interactive Mode:**
```bash
python3 -i analyze_results.py simulation_results.json
# Then use the API interactively
>>> results = load_results('simulation_results.json')
>>> print(results.metrics)
```

### Command Line Options
```bash
# Generate comprehensive report
python3 analyze_results.py --report results.json

# Create specific plots
python3 analyze_results.py --plot ac results.json
python3 analyze_results.py --plot transient results.json
python3 analyze_results.py --plot noise results.json

# Compare multiple simulations
python3 analyze_results.py --compare design1.json design2.json design3.json

# Export to different formats
python3 analyze_results.py --export csv results.json
python3 analyze_results.py --export excel results.json
python3 analyze_results.py --export html results.json

# Batch analysis
python3 analyze_results.py --batch results_folder/
```

## Key Performance Metrics

### Amplifier Metrics

#### DC Metrics
- **Gain** (Av): Voltage gain in dB or linear
- **Output Swing**: Maximum output voltage range
- **Power Consumption**: Static power dissipation
- **Bias Currents**: Operating point currents
- **Headroom**: Voltage headroom for each transistor

#### AC Metrics
- **Bandwidth** (BW): -3dB frequency
- **Gain-Bandwidth Product** (GBW): Gain × bandwidth
- **Phase Margin**: Stability measure (typically > 60°)
- **Gain Margin**: Additional stability margin
- **Unity Gain Frequency** (fT): Where gain = 1
- **Pole/Zero Locations**: Circuit time constants

#### Transient Metrics
- **Slew Rate**: Maximum output voltage change rate
- **Settling Time**: Time to settle within specified error
- **Rise/Fall Time**: 10%-90% transition times
- **Overshoot**: Percentage overshoot in step response
- **Propagation Delay**: Input to output delay

#### Noise Metrics
- **Input-Referred Noise**: Equivalent input noise voltage/current
- **Noise Spectral Density**: Noise per sqrt(Hz)
- **Integrated Noise**: Total noise over bandwidth
- **Signal-to-Noise Ratio** (SNR)
- **Noise Figure** (NF)

### Filter Metrics
- **Cutoff Frequency**: -3dB point
- **Passband Ripple**: Variation in passband
- **Stopband Attenuation**: Rejection in stopband
- **Group Delay**: Phase delay vs frequency
- **Quality Factor** (Q): Sharpness of resonance

### Comparator Metrics
- **Propagation Delay**: Input crossing to output transition
- **Hysteresis**: Input voltage difference for switching
- **Offset Voltage**: Input offset
- **Resolution**: Minimum detectable input difference

## Analysis Techniques

### Frequency Response Analysis

**Extracting Bode Plot Data:**
```python
from analyze_results import load_results

results = load_results('ac_analysis.json')
freq = results.get_data('frequency')
gain_db = results.get_data('vdb(out)')
phase = results.get_data('vp(out)')

# Find -3dB bandwidth
import numpy as np
gain_max = np.max(gain_db)
bandwidth_idx = np.where(gain_db <= gain_max - 3)[0][0]
bandwidth = freq[bandwidth_idx]
```

**Calculating Phase Margin:**
```python
# Find frequency where gain = 0dB
unity_gain_idx = np.where(gain_db <= 0)[0][0]
phase_margin = 180 + phase[unity_gain_idx]  # Phase margin in degrees
```

### Transient Response Analysis

**Step Response Analysis:**
```python
from analyze_results import TransientAnalyzer

analyzer = TransientAnalyzer('transient_results.json')
step_response = analyzer.get_step_response()

# Calculate rise time (10%-90%)
rise_time = analyzer.calculate_rise_time()

# Calculate settling time (to within 1%)
settling_time = analyzer.calculate_settling_time(error_percent=1)

# Calculate overshoot
overshoot = analyzer.calculate_overshoot()
```

**Slew Rate Measurement:**
```python
slew_rate = analyzer.calculate_slew_rate()
```

### Noise Analysis

**Noise Integration:**
```python
from analyze_results import NoiseAnalyzer

noise_analyzer = NoiseAnalyzer('noise_results.json')

# Get input-referred noise spectral density
freq, noise_density = noise_analyzer.get_input_noise_density()

# Integrate noise over bandwidth
total_noise = noise_analyzer.integrate_noise(f_low=1, f_high=1e6)

# Calculate SNR for given signal amplitude
snr = noise_analyzer.calculate_snr(signal_amplitude=1.0)
```

## Statistical Analysis

### Process Corner Analysis
```python
from analyze_results import CornerAnalyzer

corner_analyzer = CornerAnalyzer()
corner_analyzer.load_corner_results({
    'tt': 'results_tt.json',
    'ff': 'results_ff.json', 
    'ss': 'results_ss.json'
})

# Get corner statistics
stats = corner_analyzer.get_statistics()
print(f"Gain: {stats['gain']['mean']:.2f} ± {stats['gain']['std']:.2f} dB")
print(f"Bandwidth: {stats['bandwidth']['min']:.2e} to {stats['bandwidth']['max']:.2e} Hz")

# Generate corner plot
corner_analyzer.plot_corner_comparison()
```

### Monte Carlo Analysis
```python
from analyze_results import MonteCarloAnalyzer

mc_analyzer = MonteCarloAnalyzer('monte_carlo_results/')

# Load all Monte Carlo runs
mc_analyzer.load_runs()

# Get statistical distribution
distribution = mc_analyzer.get_distribution('gain')

# Calculate yield for specification
yield_ = mc_analyzer.calculate_yield('gain', min_spec=40, max_spec=60)

# Generate histogram
mc_analyzer.plot_histogram('gain', bins=20)
```

## Visualization

### Creating Publication-Quality Plots

**Basic Plot:**
```python
import matplotlib.pyplot as plt
from analyze_results import Plotter

plotter = Plotter(style='publication')
plotter.plot_bode(freq, gain_db, phase, title='Amplifier Frequency Response')
plotter.save('bode_plot.pdf', dpi=300)
```

**Comparison Plot:**
```python
plotter.plot_comparison(
    data_sets=[
        (freq1, gain1, 'Design 1'),
        (freq2, gain2, 'Design 2'),
        (freq3, gain3, 'Design 3')
    ],
    xlabel='Frequency (Hz)',
    ylabel='Gain (dB)',
    title='Design Comparison'
)
```

**Parameter Sweep Visualization:**
```python
from analyze_results import SweepVisualizer

visualizer = SweepVisualizer('sweep_results.json')
visualizer.plot_sweep_2d(
    x_param='W',
    y_param='L', 
    z_metric='gain',
    title='Gain vs Transistor Dimensions'
)
```

## Report Generation

### Automatic Report Creation
```bash
python3 analyze_results.py --report --format html results.json
```

**Report Sections:**
1. **Executive Summary**: Key metrics and pass/fail status
2. **Simulation Setup**: Circuit details and analysis settings
3. **Results**: Plots and extracted metrics
4. **Analysis**: Interpretation of results
5. **Conclusions**: Design recommendations
6. **Appendix**: Raw data and detailed calculations

### Custom Report Templates
Create custom report templates in `Analog_IC/templates/analysis_templates/`:

**HTML Template:**
```html
<!DOCTYPE html>
<html>
<head>
    <title>Analysis Report - {{ circuit_name }}</title>
    <style>
        /* Custom CSS */
    </style>
</head>
<body>
    <h1>{{ circuit_name }} Analysis Report</h1>
    <div class="metrics">
        <table>
            <tr><th>Metric</th><th>Value</th><th>Spec</th><th>Status</th></tr>
            {% for metric in metrics %}
            <tr>
                <td>{{ metric.name }}</td>
                <td>{{ metric.value }}</td>
                <td>{{ metric.spec }}</td>
                <td class="{{ metric.status }}">{{ metric.status }}</td>
            </tr>
            {% endfor %}
        </table>
    </div>
    <div class="plots">
        {% for plot in plots %}
        <img src="{{ plot.url }}" alt="{{ plot.title }}">
        {% endfor %}
    </div>
</body>
</html>
```

## Design Verification

### Specification Checking
```python
from analyze_results import DesignVerifier

verifier = DesignVerifier('design_specs.yaml')
results = load_results('simulation_results.json')

# Check all specifications
verification_report = verifier.verify_design(results)

# Print pass/fail summary
print(verification_report.summary())

# Generate verification report
verification_report.save('verification_report.md')
```

**Specification File Format (YAML):**
```yaml
specifications:
  gain:
    min: 40
    max: 60
    unit: dB
    description: "Voltage gain"
    
  bandwidth:
    min: 10e6
    max: 100e6
    unit: Hz
    description: "-3dB bandwidth"
    
  phase_margin:
    min: 60
    unit: degrees
    description: "Phase margin for stability"
    
  power:
    max: 10e-3
    unit: W
    description: "Maximum power consumption"
```

### Regression Testing
```python
from analyze_results import RegressionTester

tester = RegressionTester('golden_results/')
current_results = load_results('current_design.json')

# Compare with golden reference
comparison = tester.compare(current_results)

# Check for regressions
if comparison.has_regressions():
    print("Design regressions detected:")
    for regression in comparison.regressions:
        print(f"  {regression.metric}: {regression.change:.2%} change")
```

## Advanced Analysis Techniques

### Sensitivity Analysis
```python
from analyze_results import SensitivityAnalyzer

sensitivity_analyzer = SensitivityAnalyzer()
sensitivity_analyzer.load_sweep_results('sensitivity_sweep.json')

# Calculate sensitivity coefficients
sensitivities = sensitivity_analyzer.calculate_sensitivities(
    output_metric='gain',
    input_params=['W', 'L', 'Vdd', 'Temperature']
)

# Plot sensitivity
sensitivity_analyzer.plot_sensitivity_heatmap()
```

### Pareto Front Analysis
```python
from analyze_results import ParetoAnalyzer

pareto_analyzer = ParetoAnalyzer('optimization_results.json')

# Find Pareto-optimal designs
pareto_front = pareto_analyzer.find_pareto_front(
    objectives=['power', 'bandwidth'],
    constraints=['gain > 40', 'phase_margin > 60']
)

# Plot Pareto front
pareto_analyzer.plot_pareto_front()
```

### Time-Domain to Frequency-Domain Conversion
```python
from analyze_results import FFTAnalyzer

fft_analyzer = FFTAnalyzer('transient_results.json')

# Perform FFT on transient data
freq_response = fft_analyzer.calculate_fft(
    signal='v(out)',
    window='hamming'
)

# Compare with AC analysis
ac_results = load_results('ac_results.json')
fft_analyzer.compare_with_ac(ac_results)
```

## Integration with Design Flow

### Automated Analysis Pipeline
```python
# Example: Complete analysis pipeline
from analyze_results import AnalysisPipeline

pipeline = AnalysisPipeline(
    netlist='circuit.cir',
    analyses=['dc', 'ac', 'tran', 'noise'],
    metrics=['gain', 'bandwidth', 'phase_margin', 'power', 'noise'],
    report_format='html'
)

# Run complete analysis
results = pipeline.run()

# Generate report
pipeline.generate_report('design_report.html')
```

### Continuous Integration
```yaml
# GitHub Actions example for automated analysis
- name: Run analysis
  run: |
    cd Analog_IC/scripts/analysis
    python3 analyze_results.py --batch --report --format html ../simulation/results/
    
- name: Upload report
  uses: actions/upload-artifact@v2
  with:
    name: analysis-report
    path: analysis_report.html
```

## Best Practices

### 1. Data Management
- **Organize results**: Use consistent naming conventions
- **Version control**: Track results with git
- **Backup raw data**: Keep original simulation outputs
- **Document assumptions**: Note analysis parameters and assumptions

### 2. Analysis Validation
- **Cross-check**: Verify with hand calculations
- **Sanity checks**: Ensure results are physically plausible
- **Unit consistency**: Check all units are correct
- **Error estimation**: Quantify analysis errors

### 3. Visualization
- **Clear labels**: Always label axes with units
- **Consistent scales**: Use appropriate log/linear scales
- **Color coding**: Use consistent colors for comparisons
- **Accessibility**: Ensure plots are readable in black/white

### 4. Reporting
- **Executive summary**: Highlight key findings first
- **Visual emphasis**: Use plots to illustrate important points
- **Actionable insights**: Provide design recommendations
- **Traceability**: Reference simulation conditions and assumptions

## Troubleshooting

### Common Analysis Issues

**Noise Floor Problems:**
- Check simulation resolution
- Verify proper grounding
- Ensure adequate simulation time

**Convergence in Analysis:**
- Check numerical stability
- Verify data interpolation
- Ensure sufficient data points

**Metric Extraction Failures:**
- Verify signal names match
- Check data availability
- Ensure proper analysis type was run

### Debugging Tips
1. **Plot raw data**: Always visualize raw data first
2. **Check units**: Verify all calculations use consistent units
3. **Compare with expectations**: Check if results match hand calculations
4. **Simplify analysis**: Start with basic metrics before complex analysis
5. **Use multiple methods**: Cross-verify with different analysis techniques

---

*Effective analysis transforms simulation data into design insights. Master these techniques to make informed design decisions and optimize circuit performance.*