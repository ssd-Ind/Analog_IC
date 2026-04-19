#!/bin/bash
# Environment setup for analog IC design workflow

# Get the absolute path of the workspace
if [ -z "$ANALOG_IC_WORKSPACE" ]; then
    export ANALOG_IC_WORKSPACE="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
fi

echo "Setting up Analog IC Design Environment..."
echo "Workspace: $ANALOG_IC_WORKSPACE"

# Add workspace scripts to PATH
export PATH="$ANALOG_IC_WORKSPACE/scripts:$ANALOG_IC_WORKSPACE/scripts/simulation:$ANALOG_IC_WORKSPACE/scripts/analysis:$PATH"

# Add user's bin directory for XSchem
export PATH="$HOME/bin:$PATH"

# Set Python path
export PYTHONPATH="$ANALOG_IC_WORKSPACE/scripts:$ANALOG_IC_WORKSPACE/scripts/simulation:$ANALOG_IC_WORKSPACE/scripts/analysis:$PYTHONPATH"

# Set library paths
export XSCHEM_LIBRARY_PATH="$ANALOG_IC_WORKSPACE/libraries/xschem_symbols"
export SPICE_MODEL_PATH="$ANALOG_IC_WORKSPACE/libraries/spice_models"
export PDK_PATH="$ANALOG_IC_WORKSPACE/skywater-pdk"

# X11 Display for macOS with XQuartz
if [[ "$OSTYPE" == "darwin"* ]]; then
    export DISPLAY=:0
    # Set XSCHEM_SHAREDIR to point to XSchem Tcl scripts
    XSCHEM_SHARE="$ANALOG_IC_WORKSPACE/tools/xschem_share"
    if [ -d "$XSCHEM_SHARE" ]; then
        export XSCHEM_SHAREDIR="$XSCHEM_SHARE"
    elif [ -d "/tmp/xschem/src" ]; then
        export XSCHEM_SHAREDIR="/tmp/xschem/src"
    fi
fi

# Set XSCHEM configuration
export XSCHEM_START_WINDOW="tcl"
mkdir -p ~/.xschem
# Copy the full xschemrc configuration file
if [ -f "$ANALOG_IC_WORKSPACE/config/xschem_config/xschemrc" ]; then
    cp "$ANALOG_IC_WORKSPACE/config/xschem_config/xschemrc" ~/.xschem/xschemrc
    echo "Copied XSCHEM configuration to ~/.xschem/xschemrc"
fi

# Set ngspice configuration
export NGSPICE_INPUT_DIR="$ANALOG_IC_WORKSPACE/config/ngspice_config"
if [ -f "$NGSPICE_INPUT_DIR/spiceinit" ]; then
    cp "$NGSPICE_INPUT_DIR/spiceinit" ~/.spiceinit 2>/dev/null || true
fi

# Aliases for common commands
alias xsch="xschem"
alias spice="ngspice"
alias spicei="ngspice -i"
alias sim="python3 $ANALOG_IC_WORKSPACE/scripts/simulation/run_simulation.py"
alias analyze="python3 $ANALOG_IC_WORKSPACE/scripts/analysis/analyze_results.py"
alias plot="python3 $ANALOG_IC_WORKSPACE/scripts/analysis/plot_results.py"

# Function to create new project
new_ic_project() {
    if [ -z "$1" ]; then
        echo "Usage: new_ic_project <project_name> [template]"
        echo "Available templates: common_source, diff_pair, opamp, current_mirror"
        return 1
    fi
    
    PROJECT_NAME="$1"
    TEMPLATE="${2:-common_source}"
    
    echo "Creating new IC design project: $PROJECT_NAME"
    echo "Using template: $TEMPLATE"
    
    # Create project directory
    mkdir -p "$ANALOG_IC_WORKSPACE/projects/$PROJECT_NAME"
    cd "$ANALOG_IC_WORKSPACE/projects/$PROJECT_NAME"
    
    # Create subdirectories
    mkdir -p schematics simulations analysis layouts documentation
    
    # Copy template files
    case $TEMPLATE in
        common_source)
            cp "$ANALOG_IC_WORKSPACE/templates/amplifier_templates/common_source.sch" schematics/
            cp "$ANALOG_IC_WORKSPACE/templates/simulation_templates/common_source_analysis.cir" simulations/
            ;;
        diff_pair)
            cp "$ANALOG_IC_WORKSPACE/templates/amplifier_templates/differential_pair.sch" schematics/
            cp "$ANALOG_IC_WORKSPACE/templates/simulation_templates/diff_pair_analysis.cir" simulations/
            ;;
        opamp)
            cp "$ANALOG_IC_WORKSPACE/templates/amplifier_templates/two_stage_opamp.sch" schematics/
            cp "$ANALOG_IC_WORKSPACE/templates/simulation_templates/opamp_analysis.cir" simulations/
            ;;
        current_mirror)
            cp "$ANALOG_IC_WORKSPACE/templates/amplifier_templates/current_mirror.sch" schematics/
            cp "$ANALOG_IC_WORKSPACE/templates/simulation_templates/current_mirror_analysis.cir" simulations/
            ;;
        *)
            echo "Unknown template: $TEMPLATE"
            echo "Creating empty project structure"
            ;;
    esac
    
    # Create README
    cat > README.md << EOF
# $PROJECT_NAME

## Project Description
Analog IC design project created on $(date).

## Design Specifications
- **Circuit Type**: $TEMPLATE
- **Technology**: 
- **Supply Voltage**: 
- **Performance Targets**:
  - Gain: 
  - Bandwidth: 
  - Power: 
  - Area: 

## Directory Structure
- \`schematics/\`: XSCHEM schematic files
- \`simulations/\`: SPICE netlists and simulation files
- \`analysis/\`: Results and analysis scripts
- \`layouts/\`: Layout files (if applicable)
- \`documentation/\`: Design documentation

## Design Steps
1. Open schematic: \`xschem schematics/*.sch\`
2. Modify design as needed
3. Generate netlist: In XSCHEM, Tools → Generate Netlist → SPICE
4. Run simulation: \`ngspice -b simulations/*.cir\`
5. Analyze results: \`python3 analysis/analyze_results.py\`

## Notes
- Update this README with project-specific information
- Document design decisions and trade-offs
- Keep simulation results and analysis organized
EOF
    
    echo "Project created at: $ANALOG_IC_WORKSPACE/projects/$PROJECT_NAME"
    echo "To start designing: cd $ANALOG_IC_WORKSPACE/projects/$PROJECT_NAME && xschem schematics/*.sch"
}

# Function to run simulation
run_sim() {
    if [ -z "$1" ]; then
        echo "Usage: run_sim <netlist_file> [options]"
        echo "Options:"
        echo "  -i    Interactive mode"
        echo "  -b    Batch mode (default)"
        echo "  -o    Output file"
        return 1
    fi
    
    NETLIST="$1"
    shift
    OPTIONS="$@"
    
    if [ -z "$OPTIONS" ]; then
        OPTIONS="-b"
    fi
    
    echo "Running simulation: ngspice $OPTIONS $NETLIST"
    ngspice $OPTIONS "$NETLIST"
}

# Function to plot results
plot_results() {
    if [ -z "$1" ]; then
        echo "Usage: plot_results <data_file> [plot_type]"
        echo "Plot types: time, freq, bode, nyquist (default: time)"
        return 1
    fi
    
    DATA_FILE="$1"
    PLOT_TYPE="${2:-time}"
    
    python3 "$ANALOG_IC_WORKSPACE/scripts/analysis/plot_results.py" "$DATA_FILE" "$PLOT_TYPE"
}

# Source SkyWater PDK setup if available
SKYWATER_SETUP="$ANALOG_IC_WORKSPACE/scripts/setup/setup_skywater_pdk.sh"
if [ -f "$SKYWATER_SETUP" ]; then
    source "$SKYWATER_SETUP"
fi

echo "Environment setup complete."
echo ""
echo "Available commands:"
echo "  new_ic_project <name> [template]  - Create new IC design project"
echo "  run_sim <netlist> [options]       - Run SPICE simulation"
echo "  plot_results <data> [type]        - Plot simulation results"
echo "  xsch                              - Launch XSCHEM"
echo "  spice                             - Run ngspice"
echo "  spicei                            - Run ngspice interactively"
echo ""
echo "Current workspace: $ANALOG_IC_WORKSPACE"
echo "Library paths:"
echo "  XSCHEM: $XSCHEM_LIBRARY_PATH"
echo "  SPICE: $SPICE_MODEL_PATH"
echo "  PDK: $PDK_PATH"
echo ""
echo "SkyWater PDK: $ANALOG_IC_WORKSPACE/skywater-pdk"