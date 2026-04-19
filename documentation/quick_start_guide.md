# Quick Start Guide for Analog IC Design Workflow

This guide will help you get started with the analog IC design workflow using XSCHEM and ngspice.

## Prerequisites

- macOS or Linux (Ubuntu/Debian recommended)
- Basic understanding of analog circuit design
- Familiarity with SPICE simulation concepts

## Installation

### Option 1: Automated Installation (Recommended)
Run the appropriate installation script for your system:

```bash
# For macOS
cd Analog_IC/scripts/setup
chmod +x install_macos.sh
./install_macos.sh

# For Ubuntu/Debian
cd Analog_IC/scripts/setup
chmod +x install_ubuntu.sh
sudo ./install_ubuntu.sh
```

### Option 2: Manual Installation
Install the required tools manually:

1. **XSCHEM** - Schematic capture tool
   ```bash
   # Ubuntu/Debian
   sudo apt-get install xschem
   
   # macOS (using Homebrew)
   brew install xschem
   ```

2. **ngspice** - SPICE simulator
   ```bash
   # Ubuntu/Debian
   sudo apt-get install ngspice
   
   # macOS
   brew install ngspice
   ```

3. **Python 3** with required packages
   ```bash
   pip3 install numpy matplotlib scipy pandas
   ```

## Environment Setup

Source the environment setup script to configure your workspace:

```bash
source Analog_IC/config/environment/setup_env.sh
```

This script:
- Sets up environment variables
- Creates useful aliases
- Adds the `new_ic_project` function for creating new projects

## Your First Project

### 1. Create a New Project
```bash
new_ic_project my_first_amplifier
cd ~/ic_projects/my_first_amplifier
```

### 2. Create a Schematic
Launch XSCHEM with the analog components library:
```bash
xschem -l Analog_IC/libraries/xschem_symbols/analog_components.sym
```

### 3. Design a Simple Common-Source Amplifier
1. Place an NMOS transistor from the library
2. Add resistors for biasing
3. Add capacitors for coupling
4. Add voltage sources
5. Connect all components

### 4. Simulate the Circuit
Use the provided template as a starting point:
```bash
cp Analog_IC/templates/amplifier_templates/common_source_analysis.cir simulation.cir
```

Edit the netlist to match your component values, then run the simulation:
```bash
python3 Analog_IC/scripts/simulation/run_simulation.py simulation.cir
```

### 5. Analyze Results
```bash
python3 Analog_IC/scripts/analysis/analyze_results.py simulation_results.json
```

## Directory Structure

```
Analog_IC/
├── README.md                    # Main documentation
├── config/                      # Configuration files
├── libraries/                   # Symbol and model libraries
├── templates/                   # Circuit and analysis templates
├── scripts/                     # Automation scripts
├── documentation/               # This documentation
├── examples/                    # Example circuits
└── projects/                    # Your design projects
```

## Next Steps

1. **Learn XSCHEM**: Read `xschem_tutorial.md` for detailed schematic capture instructions
2. **Explore Examples**: Study the example circuits in `Analog_IC/examples/`
3. **Design Methodology**: Read `design_methodology.md` for best practices
4. **Advanced Topics**: Check the troubleshooting guide for common issues

## Getting Help

- Check the troubleshooting guide for common problems
- Refer to the tool references for detailed tool documentation
- Study the example circuits for practical implementations

## Quick Commands Reference

```bash
# Create new project
new_ic_project <project_name>

# Launch XSCHEM with library
xschem -l Analog_IC/libraries/xschem_symbols/analog_components.sym

# Run simulation
python3 Analog_IC/scripts/simulation/run_simulation.py <netlist>

# Analyze results
python3 Analog_IC/scripts/analysis/analyze_results.py <results_file>

# Generate report
python3 Analog_IC/scripts/analysis/analyze_results.py --report <results_file>
```

---

*This workflow is designed for analog IC designers working with transistor-level circuits. The tools and templates support amplifiers, filters, and other analog building blocks.*