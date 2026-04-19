#!/bin/bash
# Run amplifier simulation with SkyWater PDK

# Set environment variables
source Analog_IC/config/environment/setup_env.sh

# Set paths
PDK_PATH="./skywater-pdk"
CIRCUIT="Analog_IC/templates/amplifier_templates/diff_pair_analysis.cir"
OUTPUT_DIR="Analog_IC/results"

# Create output directory
mkdir -p "$OUTPUT_DIR"

# Run simulation with ngspice
ngspice -b -o "$OUTPUT_DIR/diff_pair_simulation.log" "$CIRCUIT"

# Check simulation result
if [ $? -eq 0 ]; then
    echo "Simulation completed successfully. Results saved to $OUTPUT_DIR"
else
    echo "Simulation failed. Check $OUTPUT_DIR/diff_pair_simulation.log for errors"
fi

# Run results analysis
python3 Analog_IC/scripts/analysis/analyze_results.py "$OUTPUT_DIR/diff_pair_simulation.log"
