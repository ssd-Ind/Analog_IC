# XSCHEM Tutorial for Analog IC Design

XSCHEM is a schematic capture program specifically designed for integrated circuit design. This tutorial covers the essential features for analog IC design with transistor-level circuits.

## Launching XSCHEM

### Basic Launch
```bash
xschem
```

### Launch with Custom Library
```bash
xschem -l Analog_IC/libraries/xschem_symbols/analog_components.sym
```

### Launch with Configuration
```bash
xschem -x Analog_IC/config/xschem_config/xschemrc
```

## User Interface Overview

### Main Window Components
1. **Menu Bar** - File, Edit, View, Insert, Options, Tools, Help
2. **Toolbar** - Common operations (save, copy, paste, zoom, etc.)
3. **Drawing Area** - Where you create and edit schematics
4. **Command Line** - Bottom area for entering commands
5. **Status Bar** - Shows current mode and coordinates

### Navigation
- **Zoom In/Out**: Mouse wheel or `+`/`-` keys
- **Pan**: Middle mouse button drag or arrow keys
- **Fit to Window**: `f` key
- **Redraw**: `r` key

## Creating a New Schematic

### Step 1: Create New File
1. Click `File → New` or press `Ctrl+N`
2. Save the file with `.sch` extension (e.g., `common_source.sch`)

### Step 2: Set Grid and Units
1. Go to `Options → Grid`
2. Set grid spacing to 0.01 (for IC design precision)
3. Enable snap to grid for accurate placement

## Placing Components

### Accessing the Component Library
1. Press `i` key or click `Insert → Component`
2. Navigate to the library path: `Analog_IC/libraries/xschem_symbols/`
3. Select the component you need

### Common Components for IC Design

#### Transistors
- **NMOS** - N-channel MOSFET
- **PMOS** - P-channel MOSFET
- **BJT_NPN** - NPN bipolar transistor
- **BJT_PNP** - PNP bipolar transistor

#### Passive Components
- **RES** - Resistor
- **CAP** - Capacitor
- **IND** - Inductor

#### Sources
- **VSOURCE** - Voltage source
- **ISOURCE** - Current source
- **VCCS** - Voltage-controlled current source
- **VCVS** - Voltage-controlled voltage source

#### Probes and Labels
- **IPROBE** - Current probe
- **VPROBE** - Voltage probe
- **LABEL** - Net label

### Placing a Component
1. Select the component from library
2. Click in the drawing area to place it
3. Press `Esc` to exit placement mode

### Editing Component Properties
1. Double-click on a component or press `q`
2. Edit parameters in the properties dialog:
   - **MOSFET**: W (width), L (length), model name
   - **Resistor**: Value (e.g., 10k)
   - **Capacitor**: Value (e.g., 1p)
   - **Voltage Source**: DC value, AC magnitude, transient parameters

## Connecting Components

### Drawing Wires
1. Press `w` key or click `Insert → Wire`
2. Click to start wire, click to add vertices, double-click to end
3. Press `Esc` to exit wire mode

### Net Labels
1. Place a `LABEL` component
2. Double-click to edit label text (e.g., `Vout`, `Vin`)
3. Connect the label to the net

### Bus Connections
1. Use `BUS` component for multi-bit signals
2. Label buses with `bus_name[0:7]` notation
3. Connect individual bits using `BUS_TAP`

## Hierarchical Design

### Creating Subcircuits
1. Design a schematic as usual
2. Add `PORT` components for inputs/outputs
3. Save the schematic (e.g., `opamp.sch`)

### Using Subcircuits
1. Create a new schematic
2. Insert the subcircuit using `Insert → Component`
3. Navigate to your saved `.sch` file
4. Place and connect like any other component

### Symbol Creation
1. Open your subcircuit schematic
2. Go to `Tools → Make Symbol`
3. Edit the symbol if needed
4. Save the symbol file (`.sym`)

## SPICE Netlist Generation

### Setting Simulation Parameters
1. Add a `.control` block for ngspice commands
2. Add analysis commands (`.ac`, `.dc`, `.tran`)
3. Add `.save` commands to specify which signals to save

### Generating Netlist
1. Go to `Tools → Netlist`
2. Select `SPICE` format
3. Choose output file (e.g., `simulation.cir`)
4. Click `Generate`

### Netlist Options
- **Flat netlist**: All components at top level
- **Hierarchical netlist**: Preserves subcircuit hierarchy
- **Include models**: Automatically includes model libraries

## Practical Example: Common-Source Amplifier

### Step-by-Step Design
1. **Place NMOS transistor**
   - Component: `NMOS`
   - Properties: W=10u, L=180n, model=nmos_tt

2. **Place resistors**
   - Rd: 10k (drain resistor)
   - Rs: 2k (source resistor)
   - Rg: 1M (gate bias resistor)

3. **Place capacitors**
   - Cin: 1u (input coupling)
   - Cout: 1u (output coupling)

4. **Place voltage sources**
   - Vdd: 1.8V DC
   - Vin: AC source with 1V magnitude
   - Vbias: DC bias voltage

5. **Connect all components**
   - Use wires to connect drain, gate, source
   - Add ground (GND) symbol

6. **Add labels**
   - Vin (input)
   - Vout (output)
   - Vdd (supply)

7. **Add simulation commands**
   - `.ac dec 10 1 1G` (AC analysis)
   - `.tran 10p 100n` (Transient analysis)
   - `.save V(Vout) V(Vin)`

### Complete Schematic Tips
- Keep schematic organized and readable
- Use consistent orientation (inputs left, outputs right)
- Add text annotations for clarity
- Group related components together

## Advanced Features

### Parameter Sweeps
1. Use `PARAM` component to define variables
2. Reference variables in component values: `{Rvalue}`
3. Use `.step` command in simulation block

### Monte Carlo Analysis
1. Define statistical parameters in models
2. Use `.mc` command for Monte Carlo runs
3. Analyze statistical distribution of results

### Temperature Analysis
1. Set `.temp` command for temperature sweeps
2. Models automatically include temperature effects
3. Analyze performance vs. temperature

## Keyboard Shortcuts

### Essential Shortcuts
- `i` - Insert component
- `w` - Draw wire
- `q` - Edit properties
- `c` - Copy
- `v` - Paste
- `x` - Cut
- `d` - Delete
- `m` - Move
- `r` - Rotate
- `h` - Mirror horizontally
- `v` - Mirror vertically
- `f` - Fit to window
- `z` - Zoom in
- `Z` - Zoom out
- `g` - Toggle grid
- `s` - Toggle snap to grid

### Selection Shortcuts
- Click - Select single object
- Shift+Click - Add to selection
- Drag - Select area
- Ctrl+A - Select all
- Esc - Clear selection

## Troubleshooting Common Issues

### Component Not Found
- Check library path in configuration
- Verify component name spelling
- Ensure symbol file exists

### Netlist Errors
- Check for unconnected pins
- Verify component parameter values
- Ensure proper ground connection

### Simulation Issues
- Check SPICE syntax in control blocks
- Verify model library inclusion
- Ensure proper analysis commands

## Best Practices

1. **Organization**
   - Use hierarchical design for complex circuits
   - Create reusable subcircuits
   - Maintain consistent naming conventions

2. **Documentation**
   - Add text annotations to explain circuit operation
   - Include design equations and assumptions
   - Document parameter values and constraints

3. **Simulation Readiness**
   - Include all necessary simulation commands
   - Add probe points for key signals
   - Save only essential signals to reduce file size

4. **Version Control**
   - Use meaningful filenames
   - Include version numbers in schematics
   - Maintain change logs

## Next Steps

1. Practice with the example circuits in `Analog_IC/examples/`
2. Experiment with different amplifier topologies
3. Learn advanced features like parameter sweeps and Monte Carlo analysis
4. Integrate with the simulation and analysis scripts for automated workflow

---

*XSCHEM is a powerful tool for IC design. Mastering it will significantly improve your productivity and design accuracy.*