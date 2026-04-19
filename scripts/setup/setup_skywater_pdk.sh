#!/bin/bash

# Setup SkyWater PDK paths for analog IC design workflow

# Get the absolute path of the workspace
if [ -z "$ANALOG_IC_WORKSPACE" ]; then
    export ANALOG_IC_WORKSPACE="$(cd "$(dirname "${BASH_SOURCE[0]}")"/../.. && pwd)"
fi

PDK_PATH="$ANALOG_IC_WORKSPACE/skywater-pdk"

# Add SkyWater PDK models to SPICE_MODEL_PATH
export SPICE_MODEL_PATH="$SPICE_MODEL_PATH:$PDK_PATH/libraries/sky130_fd_sc_hd/latest/models"

# Add SkyWater PDK symbols to XSCHEM_LIBRARY_PATH
export XSCHEM_LIBRARY_PATH="$XSCHEM_LIBRARY_PATH:$PDK_PATH/libraries/sky130_fd_sc_hd/latest/cells/xschem"

# Update ngspice configuration
if [ -f "$NGSPICE_INPUT_DIR/spiceinit" ]; then
    echo "*.include $PDK_PATH/libraries/sky130_fd_sc_hd/latest/models/sky130.lib.spice" >> "$NGSPICE_INPUT_DIR/spiceinit"
fi

# Update xschem configuration
XSCH_RC="$ANALOG_IC_WORKSPACE/config/xschem_config/xschemrc"
if [ -f "$XSCH_RC" ]; then
    # Add SkyWater PDK library path
    sed -i '' "s|set xschem_library_paths|set xschem_library_paths \\\\
    $PDK_PATH/libraries/sky130_fd_sc_hd/latest/cells/xschem|g" "$XSCH_RC"
    
    # Update default models
    sed -i '' "s|set default_nmos_model \"nmos\"|set default_nmos_model \"sky130_fd_pr__nfet_01v8\"|g" "$XSCH_RC"
    sed -i '' "s|set default_pmos_model \"pmos\"|set default_pmos_model \"sky130_fd_pr__pfet_01v8\"|g" "$XSCH_RC"
fi

echo "SkyWater PDK setup complete"
echo "SPICE_MODEL_PATH: $SPICE_MODEL_PATH"
echo "XSCHEM_LIBRARY_PATH: $XSCHEM_LIBRARY_PATH"