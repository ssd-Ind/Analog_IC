# Simulation Guide for Analog IC Design

This guide covers SPICE simulation using ngspice for analog IC design. It includes detailed instructions for running simulations, interpreting results, and using the provided automation scripts.

## ngspice Overview

ngspice is an open-source SPICE simulator that supports:
- DC operating point analysis
- AC small-signal analysis
- Transient analysis
- Noise analysis
- Parameter sweeps
- Monte Carlo analysis
- Temperature sweeps

## Basic Simulation Workflow

### 1. Create SPICE Netlist
Generate a netlist from your XSCHEM schematic:
```bash
xschem -n -o simulation.cir your_circuit.sch
```

Or create a netlist manually using the provided templates.

### 2. Run Simulation
```bash
ngspice simulation.cir
```

### 3. Interactive Mode
After launching ngspice:
```ngspice
ngspice 1 -> source simulation.cir
ngspice 2 -> run
ngspice 3 -> plot v(out)
```

## Simulation Types

### DC Analysis
Finds the DC operating point of the circuit.

**Syntax:**
```
.dc <source> <start> <stop> <step>
```

**Example:**
```
* DC sweep of Vgs from 0 to 1.8V
.dc Vgs 0 1.8 0.01
```

**Common Uses:**
- Transfer characteristics (Id vs Vgs)
- Output characteristics (Id vs Vds)
- Bias point determination

### AC Analysis
Performs small-signal frequency domain analysis.

**Syntax:**
```
.ac <sweep_type> <points_per_decade> <fstart> <fstop>
```

**Example:**
```
* AC analysis from 1Hz to 1GHz, 10 points per decade
.ac dec 10 1 1G
```

**Common Uses:**
- Frequency response (gain, phase)
- Bandwidth determination
- Stability analysis (phase margin)
- Impedance analysis

### Transient Analysis
Simulates circuit behavior over time.

**Syntax:**
```
.tran <time_step> <stop_time> [<start_time> <max_step>]
```

**Example:**
```
* Transient analysis with 10ps step, 100ns duration
.tran 10p 100n
```

**Common Uses:**
- Step response
- Slew rate measurement
- Settling time
- Large-signal behavior

### Noise Analysis
Calculates noise contributions.

**Syntax:**
```
.noise V(<output>) <source> <interval>
```

**Example:**
```
* Noise analysis at output, referenced to Vin
.noise V(Vout) Vin dec 10 1 1MEG
```

**Common Uses:**
- Input-referred noise
- Noise spectral density
- Total integrated noise

## Advanced Simulation Techniques

### Parameter Sweeps
Sweep component values or model parameters.

**Example:**
```
.param Wval=10u
.step param Wval list 5u 10u 20u 50u
```

### Monte Carlo Analysis
Statistical analysis with parameter variations.

**Example:**
```
.model nmos_tt nmos (Vth0=0.5 dev/gauss=0.05)
.mc 100 dc v(out) ...
```

### Temperature Analysis
Simulate at different temperatures.

**Example:**
```
.temp -40 27 85 125
```

## Using the Simulation Scripts

### run_simulation.py
Automates SPICE simulations with batch processing.

**Basic Usage:**
```bash
python3 Analog_IC/scripts/simulation/run_simulation.py simulation.cir
```

**Options:**
```bash
# Run with specific analysis
python3 run_simulation.py --analysis ac simulation.cir

# Batch simulation of multiple netlists
python3 run_simulation.py --batch netlist1.cir netlist2.cir

# Parameter sweep
python3 run_simulation.py --sweep "W=5u:50u:5u" simulation.cir

# Save results to custom file
python3 run_simulation.py --output my_results.json simulation.cir
```

**Configuration:**
Create a `simulation_config.json` file:
```json
{
  "ngspice_path": "/usr/bin/ngspice",
  "default_analysis": "ac",
  "save_raw": true,
  "parallel_jobs": 4,
  "timeout_seconds": 300
}
```

### Example: Complete Simulation Session

1. **Create netlist** from XSCHEM
2. **Run simulation** with script:
   ```bash
   cd Analog_IC/scripts/simulation
   python3 run_simulation.py ../../projects/my_amp/simulation.cir
   ```
3. **Results** are saved as JSON for analysis

## Simulation Control Blocks

### .control Block
Contains ngspice commands for interactive control.

**Example:**
```
.control
save v(out) v(in) i(vdd)
ac dec 10 1 1G
run
plot vdb(out)
.endc
```

### .measure Statements
Extract quantitative measurements from simulations.

**Example:**
```
.measure ac gain max vdb(out)
.measure ac bandwidth when vdb(out)=gain-3
.measure tran rise_time trig v(out) val=0.1 rise=1 targ v(out) val=0.9 rise=1
```

## Model Libraries

### Including Models
Add model library to your netlist:
```
.lib "Analog_IC/libraries/spice_models/basic_components.lib" tt
```

### Process Corners
Available corners:
- `tt` - Typical-typical
- `ff` - Fast-fast
- `ss` - Slow-slow
- `fs` - Fast-slow
- `sf` - Slow-fast

**Example:**
```
* Run simulation for all corners
.include "corners.cir"
.alter case ff
.include "corners.cir" ff
.alter case ss
.include "corners.cir" ss
```

## Common Simulation Issues

### Convergence Problems
**Symptoms:** Simulation fails with "no convergence" error.

**Solutions:**
1. Add `.options reltol=1e-3` to relax tolerance
2. Add `.options gmin=1e-12` to improve convergence
3. Use `.nodeset` to provide initial guesses
4. Add series resistance to ideal sources

### Memory Issues
**Symptoms:** Simulation runs out of memory.

**Solutions:**
1. Reduce number of saved signals (`.save`)
2. Increase simulation step size
3. Use `.options numdgt=4` to reduce precision
4. Split simulation into smaller segments

### Accuracy Problems
**Symptoms:** Results don't match expectations.

**Solutions:**
1. Check model parameters
2. Verify component values
3. Ensure proper biasing
4. Check for floating nodes

## Performance Optimization

### Simulation Speed
1. **Use appropriate models**: Simple models simulate faster
2. **Limit saved signals**: Only save what you need
3. **Adjust tolerances**: Looser tolerances = faster simulation
4. **Use .options method=gear**: Gear method can be faster for stiff circuits

### Memory Usage
1. **Use .options numdgt**: Lower precision reduces memory
2. **Avoid saving internal nodes**: Save only outputs
3. **Use compression**: ngspice supports compressed raw files

## Post-Processing

### Raw Files
ngspice saves results in `.raw` format:
```bash
ngspice -b -r results.raw simulation.cir
```

### Converting to Other Formats
Use the analysis script:
```bash
python3 Analog_IC/scripts/analysis/analyze_results.py --convert results.raw results.json
```

### Visualization
The analysis script includes plotting:
```bash
python3 analyze_results.py --plot results.json
```

## Example: Complete Amplifier Simulation

### Netlist Structure
```
* Common-Source Amplifier
.include "models.lib"

* Circuit definition
M1 drain gate source bulk nmos W=10u L=180n
Rd drain vdd 10k
Rs source 0 2k
C1 in gate 1u
C2 drain out 1u
Vdd vdd 0 1.8
Vin in 0 dc 0.9 ac 1

* Analysis
.ac dec 10 1 1G
.tran 10p 100n

* Control
.control
run
write results.raw
.endc

.end
```

### Running the Simulation
```bash
# Generate netlist from XSCHEM
xschem -n -o cs_amp.cir cs_amp.sch

# Run simulation
python3 run_simulation.py cs_amp.cir

# Analyze results
python3 analyze_results.py cs_amp_results.json
```

## Best Practices

1. **Start Simple**: Begin with DC analysis to verify bias points
2. **Incremental Testing**: Test subcircuits before full system
3. **Save Strategically**: Only save signals needed for analysis
4. **Document Assumptions**: Note model limitations and approximations
5. **Validate Models**: Compare simulation results with hand calculations
6. **Corner Analysis**: Always check performance across process corners
7. **Temperature Range**: Verify operation across temperature range
8. **Monte Carlo**: Include statistical variations for robust design

## Troubleshooting

### Common Error Messages

**"Error: no convergence in dc analysis"**
- Add `.nodeset` statements
- Increase `gmin` option
- Add series resistance to voltage sources

**"Warning: singular matrix"**
- Check for floating nodes
- Ensure proper ground connection
- Add high-value resistors to floating nodes

**"Fatal error: cannot allocate memory"**
- Reduce number of saved signals
- Increase simulation step size
- Use simpler models

### Debugging Techniques
1. **Simplify circuit**: Remove non-essential components
2. **Check connections**: Verify all nets are properly connected
3. **Verify models**: Ensure model parameters are correct
4. **Check units**: Confirm all values use correct units (u, n, p, etc.)

## Integration with Design Flow

### Automated Simulation
The workflow supports automated simulation runs:
```bash
# Run all simulations in a project
python3 run_simulation.py --project my_project/

# Generate report
python3 analyze_results.py --report my_project/results/
```

### Continuous Integration
Set up CI/CD for regression testing:
```yaml
# GitHub Actions example
- name: Run simulations
  run: |
    cd Analog_IC/scripts/simulation
    python3 run_simulation.py --batch test_circuits/*.cir
```

---

*Effective simulation is critical for successful analog IC design. Master these techniques to accurately predict circuit performance before fabrication.*