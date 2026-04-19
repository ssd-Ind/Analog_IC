# Troubleshooting Common Issues

This guide addresses common problems encountered during analog IC design using XSCHEM and ngspice, along with their solutions.

## Installation Issues

### XSCHEM Installation Problems

**Issue: XSCHEM not found after installation**
```bash
xschem: command not found
```

**Solutions:**
1. Check installation path:
   ```bash
   which xschem
   ```
2. Add to PATH if installed in non-standard location:
   ```bash
   export PATH=$PATH:/usr/local/bin
   ```
3. Reinstall with package manager:
   ```bash
   # Ubuntu
   sudo apt-get install --reinstall xschem
   
   # macOS
   brew reinstall xschem
   ```

**Issue: Missing dependencies**
```bash
error while loading shared libraries: libX11.so.6
```

**Solutions:**
1. Install missing libraries:
   ```bash
   # Ubuntu
   sudo apt-get install libx11-dev libxext-dev
   
   # macOS
   brew install xquartz
   ```
2. Set environment variables:
   ```bash
   export DISPLAY=:0
   ```

### XSCHEM macOS-Specific Launch Issues

**Issue: XSchem installed but not launching on macOS**
```bash
# XSchem starts but exits immediately with no error
# Or shows "cannot find /usr/local/share/xschem/xschem.tcl"
```

**Root Causes:**
1. **Missing DISPLAY environment variable**: XQuartz (X11) not running or DISPLAY not set
2. **Missing XSCHEM_SHAREDIR**: XSchem cannot find its Tcl script files
3. **XQuartz not properly installed**: X11 libraries missing

**Solutions:**

1. **Ensure XQuartz is running:**
   ```bash
   # Check if XQuartz is running
   ps aux | grep -i xquartz | grep -v grep
   
   # Start XQuartz if not running (launch from Applications or run)
   open -a XQuartz
   ```

2. **Set DISPLAY environment variable:**
   ```bash
   export DISPLAY=:0
   ```

3. **Set XSCHEM_SHAREDIR to point to Tcl scripts:**
   ```bash
   # If installed from source in /tmp
   export XSCHEM_SHAREDIR=/tmp/xschem/src
   
   # If using workspace copy
   export XSCHEM_SHAREDIR=/path/to/Analog_IC/tools/xschem_share
   ```

4. **Use the workspace environment setup:**
   ```bash
   source Analog_IC/config/environment/setup_env.sh
   ```
   This script automatically sets:
   - `DISPLAY=:0` on macOS
   - `XSCHEM_SHAREDIR` to the workspace copy
   - Library paths and configuration

5. **Verify installation:**
   ```bash
   # Check XSchem version
   ~/bin/xschem --version
   
   # Test launch (should not error)
   ~/bin/xschem -n -x "exit" 2>&1
   ```

**Permanent Fix:** Add the environment variables to your shell profile (`~/.bashrc`, `~/.zshrc`):
```bash
# X11 for macOS
export DISPLAY=:0

# XSchem Tcl scripts
export XSCHEM_SHAREDIR="$HOME/Analog_IC/tools/xschem_share"

# Add ~/bin to PATH if XSchem installed there
export PATH="$HOME/bin:$PATH"
```

### ngspice Installation Problems

**Issue: ngspice compilation errors**
```bash
configure: error: No X11 libraries found
```

**Solutions:**
1. Install X11 development packages:
   ```bash
   sudo apt-get install libx11-dev libxext-dev libxaw7-dev
   ```
2. Use precompiled binaries:
   ```bash
   # Ubuntu
   sudo apt-get install ngspice
   
   # macOS
   brew install ngspice
   ```

**Issue: ngspice not recognizing models**
```bash
Model nmos_tt not found
```

**Solutions:**
1. Check model library path:
   ```bash
   .include "/full/path/to/models.lib"
   ```
2. Verify model syntax:
   ```bash
   .model nmos_tt nmos (level=54 ...)
   ```

## XSCHEM Issues

### Schematic Capture Problems

**Issue: Components not appearing in library**
```
Component 'nmos' not found
```

**Solutions:**
1. Check library path in xschemrc:
   ```bash
   grep "symbol" ~/.xschem/xschemrc
   ```
2. Add library path:
   ```bash
   append symbol_path {Analog_IC/libraries/xschem_symbols}
   ```
3. Reload XSCHEM with library flag:
   ```bash
   xschem -l Analog_IC/libraries/xschem_symbols/analog_components.sym
   ```

**Issue: Wires not connecting properly**
```
Components appear connected but netlist shows open circuit
```

**Solutions:**
1. Enable snap to grid (press `g`):
   ```bash
   Options → Grid → Snap to grid
   ```
2. Check wire connection points:
   - Wires must touch component pins exactly
   - Use zoom to verify connections
3. Reconnect wires:
   - Delete and redraw connections
   - Use `Insert → Wire` mode

**Issue: Netlist generation errors**
```
Error: Unknown component type
```

**Solutions:**
1. Check component properties:
   - Double-click component (press `q`)
   - Verify SPICE model name
   - Check parameter values
2. Update component definitions:
   - Ensure symbol has proper SPICE template
   - Check `.sym` file for correct syntax

### Performance Issues

**Issue: XSCHEM runs slowly with large schematics**
```
UI becomes unresponsive with complex circuits
```

**Solutions:**
1. Use hierarchical design:
   - Break circuit into subcircuits
   - Use symbol instances instead of flat design
2. Disable real-time netlisting:
   ```bash
   Options → Netlist → Disable auto-netlist
   ```
3. Increase memory allocation:
   ```bash
   xschem -m 2048  # Allocate 2GB memory
   ```

## ngspice Simulation Issues

### Convergence Problems

**Issue: DC analysis fails to converge**
```
Error: no convergence in dc analysis
```

**Solutions:**
1. Add initial conditions:
   ```spice
   .nodeset V(node)=value
   ```
2. Relax convergence criteria:
   ```spice
   .options reltol=1e-3 abstol=1e-9 vntol=1e-6
   ```
3. Add Gmin stepping:
   ```spice
   .options gmin=1e-12 gminsteps=10
   ```
4. Add series resistance to ideal sources:
   ```spice
   Vdd vdd 0 1.8 Rser=1
   ```

**Issue: Transient analysis fails**
```
Timestep too small
```

**Solutions:**
1. Increase maximum timestep:
   ```spice
   .tran 10p 100n 0 10p
   ```
2. Use different integration method:
   ```spice
   .options method=gear
   ```
3. Add parallel conductance:
   ```spice
   .options gmin=1e-12
   ```
4. Check for floating nodes:
   - Add high-value resistors (1e12) to floating nodes
   - Ensure all nodes have DC path to ground

### Accuracy Problems

**Issue: Simulation results don't match expectations**
```
Gain is 20dB lower than calculated
```

**Solutions:**
1. Check model parameters:
   - Verify W/L values
   - Check bias conditions
   - Ensure transistors in saturation
2. Verify simulation setup:
   - Check AC source magnitude (typically 1V)
   - Verify analysis frequency range
   - Confirm proper grounding
3. Check component values:
   - Verify resistor/capacitor values
   - Check units (u, n, p, etc.)
   - Ensure proper connections

**Issue: Unstable oscillations in simulation**
```
Circuit oscillates when it shouldn't
```

**Solutions:**
1. Check stability:
   - Run .pz analysis for pole-zero locations
   - Check phase margin
   - Add compensation if needed
2. Reduce simulation accuracy temporarily:
   ```spice
   .options reltol=1e-2
   ```
3. Add small damping:
   ```spice
   .options cshunt=1f  # Add small shunt capacitors
   ```

### Memory and Performance Issues

**Issue: Simulation runs out of memory**
```
Fatal error: cannot allocate memory
```

**Solutions:**
1. Reduce saved signals:
   ```spice
   .save V(out) V(in)  # Only save essential signals
   ```
2. Increase simulation step:
   ```spice
   .tran 100p 1u  # Larger timestep
   ```
3. Use simpler models:
   - Switch from BSIM4 to BSIM3 if possible
   - Use simplified diode models
4. Split simulation:
   - Run DC, AC, transient separately
   - Use `.savebias` and `.loadbias`

**Issue: Simulation takes too long**
```
Hours for simple circuit
```

**Solutions:**
1. Optimize simulation parameters:
   ```spice
   .options numdgt=4  # Reduce precision
   .options maxord=2  # Lower integration order
   ```
2. Use faster models:
   - Simple MOS models instead of BSIM
   - Ideal components where possible
3. Parallel processing:
   ```bash
   ngspice -p -o output.log circuit.cir
   ```

## Python Script Issues

### run_simulation.py Problems

**Issue: Script can't find ngspice**
```
Error: ngspice not found in PATH
```

**Solutions:**
1. Specify ngspice path:
   ```bash
   python3 run_simulation.py --ngspice-path /usr/bin/ngspice circuit.cir
   ```
2. Create configuration file:
   ```json
   {
     "ngspice_path": "/usr/local/bin/ngspice",
     "default_timeout": 300
   }
   ```
3. Add to PATH:
   ```bash
   export PATH=$PATH:/path/to/ngspice
   ```

**Issue: Simulation timeout**
```
Timeout after 60 seconds
```

**Solutions:**
1. Increase timeout:
   ```bash
   python3 run_simulation.py --timeout 600 circuit.cir
   ```
2. Check for infinite loops:
   - Review .control blocks
   - Check for recursive .measure statements
3. Simplify circuit:
   - Remove unnecessary components
   - Use simpler models

**Issue: Output file not created**
```
No results.json file generated
```

**Solutions:**
1. Check write permissions:
   ```bash
   ls -la output_directory/
   ```
2. Specify output path:
   ```bash
   python3 run_simulation.py --output /full/path/results.json circuit.cir
   ```
3. Check disk space:
   ```bash
   df -h .
   ```

### analyze_results.py Problems

**Issue: Can't parse simulation results**
```
Error: Invalid JSON format
```

**Solutions:**
1. Check file format:
   ```bash
   file results.json
   head -5 results.json
   ```
2. Regenerate results:
   ```bash
   python3 run_simulation.py --force circuit.cir
   ```
3. Convert from raw format:
   ```bash
   python3 analyze_results.py --convert results.raw results.json
   ```

**Issue: Missing data for analysis**
```
Error: Signal 'v(out)' not found in results
```

**Solutions:**
1. Check saved signals:
   ```spice
   .save v(out) v(in)  # Ensure signals are saved
   ```
2. Regenerate netlist with proper .save statements
3. Use interactive mode to list available signals:
   ```bash
   python3 -i analyze_results.py results.json
   >>> print(results.get_signals())
   ```

**Issue: Plot generation fails**
```
Error: No display or matplotlib backend
```

**Solutions:**
1. Use non-interactive backend:
   ```bash
   python3 analyze_results.py --plot --backend Agg results.json
   ```
2. Save plots to file:
   ```bash
   python3 analyze_results.py --plot --save plots/ results.json
   ```
3. Install required dependencies:
   ```bash
   pip3 install matplotlib numpy scipy
   ```

## Model and Library Issues

### SPICE Model Problems

**Issue: Model parameters incorrect**
```
Warning: parameter 'vth0' out of range
```

**Solutions:**
1. Check model card:
   ```spice
   .model nmos_tt nmos (
     level=54
     vth0=0.5     # Typical value for 180nm
     u0=350e-4
     ...
   )
   ```
2. Verify technology parameters:
   - Consult PDK documentation
   - Check typical values for your process
3. Use provided model libraries:
   ```spice
   .lib "Analog_IC/libraries/spice_models/basic_components.lib" tt
   ```

**Issue: Convergence with BSIM models**
```
No convergence with BSIM4, works with simple models
```

**Solutions:**
1. Add initial conditions for all nodes
2. Use .options for BSIM:
   ```spice
   .options bsim4_accurate=1
   ```
3. Try different solver:
   ```spice
   .options solver=1
   ```

### Library Path Issues

**Issue: Can't find library files**
```
Error: Cannot open library file
```

**Solutions:**
1. Use absolute paths:
   ```spice
   .include "/Users/ssd/VSCode_Proj/Analog_IC/libraries/spice_models/basic_components.lib"
   ```
2. Set environment variable:
   ```bash
   export SPICE_LIB_PATH=/path/to/libraries
   ```
3. Create symlink:
   ```bash
   ln -s /path/to/libraries ./libraries
   ```

## Workflow Integration Issues

### Directory Structure Problems

**Issue: Scripts can't find templates**
```
Error: Template file not found
```

**Solutions:**
1. Check current directory:
   ```bash
   pwd
   ```
2. Use absolute paths in scripts
3. Set workspace root:
   ```bash
   export ANALOG_IC_ROOT=/Users/ssd/VSCode_Proj/Analog_IC
   ```

**Issue: Permission denied errors**
```
Permission denied: cannot write to directory
```

**Solutions:**
1. Check permissions:
   ```bash
   ls -la directory/
   ```
2. Fix permissions:
   ```bash
   chmod 755 directory
   chown user:group directory
   ```
3. Run with appropriate privileges

### Environment Configuration Issues

**Issue: Environment variables not set**
```
Error: ANALOG_IC_HOME not defined
```

**Solutions:**
1. Source environment script:
   ```bash
   source Analog_IC/config/environment/setup_env.sh
   ```
2. Add to shell profile:
   ```bash
   echo "source /path/to/setup_env.sh" >> ~/.bashrc
   ```
3. Set manually:
   ```bash
   export ANALOG_IC_HOME=/path/to/Analog_IC
   ```

**Issue: Aliases not working**
```
Command 'new_ic_project' not found
```

**Solutions:**
1. Check shell type:
   ```bash
   echo $SHELL
   ```
2. Source for correct shell:
   ```bash
   # For bash
   source setup_env.sh
   
   # For zsh
   source setup_env.zsh
   ```
3. Define function manually:
   ```bash
   new_ic_project() {
     mkdir -p ~/ic_projects/$1
     cp -r Analog_IC/templates/* ~/ic_projects/$1/
   }
   ```

## Performance Optimization

### Simulation Speed

**Slow transient simulations:**
1. **Increase timestep**: Use largest stable timestep
2. **Simplify models**: Use LEVEL=1 instead of BSIM
3. **Reduce saved data**: Only save essential signals
4. **Use .options**: Set numdgt=4, method=gear

**Large memory usage:**
1. **Compress output**: Use binary raw format
2. **Downsample**: Save every Nth point
3. **Split simulations**: Run analyses separately
4. **Increase swap**: Add more virtual memory

### Script Performance

**Python scripts slow:**
1. **Use numpy**: Vectorized operations instead of loops
2. **Cache results**: Don't reload data repeatedly
3. **Multiprocessing**: Use parallel processing for batch runs
4. **Optimize I/O**: Read/write in chunks

## Debugging Techniques

### Systematic Debugging Approach

1. **Simplify the Problem**
   - Start with minimal working example
   - Remove non-essential components
   - Use ideal models initially

2. **Isolate the Issue**
   - Test subcircuits independently
   - Verify interfaces between blocks
   - Check signal flow step by step

3. **Add Debugging Aids**
   - Insert probe points
   - Add .print statements
   - Save intermediate results

4. **Compare with Known Good**
   - Compare with textbook examples
   - Verify with hand calculations
   - Check against similar designs

### Diagnostic Commands

**Check XSCHEM configuration:**
```bash
xschem --version
xschem --list-libs
```

**Check ngspice installation:**
```bash
ngspice --version
ngspice --help
```

**Test Python environment:**
```bash
python3 --version
pip3 list | grep -E "numpy|matplotlib|scipy"
```

**Verify file permissions:**
```bash
ls -la /path/to/file
file /path/to/file
```

## Getting Help

### Online Resources
- **XSCHEM**: https://xschem.sourceforge.io/
- **ngspice**: http://ngspice.sourceforge.io/
- **Python**: https://docs.python.org/3/

### Community Support
- **Stack Exchange**: Electrical Engineering
- **GitHub Issues**: Project repositories
- **Mailing Lists**: ngspice-user, xschem-user

### Local Help
```bash
# Manual pages
man xschem
man ngspice

# Built-in help
xschem --help
ngspice --help

# Documentation
less Analog_IC/documentation/*.md
```

## Prevention Best Practices

### Regular Maintenance
1. **Update software**: Keep tools up to date
2. **Backup configurations**: Save working setups
3. **Document issues**: Keep troubleshooting log
4. **Test regularly**: Verify workflow periodically

### Proactive Measures
1. **Use version control**: Track changes to schematics and scripts
2. **Create test suites**: Automated testing of common circuits
3. **Maintain clean environment**: Regular cleanup of temporary files
4. **Follow naming conventions**: Consistent naming avoids confusion

### Documentation
1. **Record solutions**: Document fixes for future reference
2. **Share knowledge**: Team knowledge base
3. **Update guides**: Keep documentation current
4. **Create examples**: Working examples for common tasks

---

*Most issues can be resolved by systematic debugging. Start with the simplest possible case, verify each component works independently, then gradually build up complexity while testing at each step.*