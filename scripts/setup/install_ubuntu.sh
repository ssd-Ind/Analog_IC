#!/bin/bash
# Installation script for Ubuntu/Debian
# Open-source analog IC design tools

set -e  # Exit on error

echo "========================================="
echo "Installing Open-Source Analog IC Design Tools"
echo "========================================="

# Update package lists
echo "Updating package lists..."
sudo apt-get update

# Install XSCHEM (schematic editor)
echo "Installing XSCHEM..."
sudo apt-get install -y xschem

# Install ngspice (SPICE simulator)
echo "Installing ngspice..."
sudo apt-get install -y ngspice

# Install gnuplot (plotting tool)
echo "Installing gnuplot..."
sudo apt-get install -y gnuplot gnuplot-x11

# Install Python and scientific packages
echo "Installing Python and scientific packages..."
sudo apt-get install -y python3 python3-pip python3-tk
sudo apt-get install -y python3-numpy python3-matplotlib python3-scipy python3-pandas python3-sympy

# Install additional Python packages
echo "Installing additional Python packages..."
pip3 install --upgrade pip
pip3 install PySpice

# Install optional tools
echo "Installing optional tools..."
echo "  - Magic VLSI (layout tool)..."
sudo apt-get install -y magic

echo "  - KLayout (GDSII viewer)..."
sudo apt-get install -y klayout

echo "  - QUCS (circuit simulator)..."
sudo apt-get install -y qucs

# Install development tools for building from source
echo "Installing development tools..."
sudo apt-get install -y build-essential automake autoconf libtool
sudo apt-get install -y git curl wget

# Set up environment
echo "Setting up environment..."
mkdir -p ~/.xschem
mkdir -p ~/.ngspice

# Create configuration files
echo "Creating configuration files..."
if [ -d "config/xschem_config" ]; then
    cp -r config/xschem_config/* ~/.xschem/ 2>/dev/null || true
fi

if [ -d "config/ngspice_config" ]; then
    cp -r config/ngspice_config/* ~/.ngspice/ 2>/dev/null || true
fi

# Make scripts executable
echo "Making scripts executable..."
chmod +x scripts/*.sh 2>/dev/null || true
chmod +x scripts/simulation/*.py 2>/dev/null || true
chmod +x scripts/analysis/*.py 2>/dev/null || true

echo "========================================="
echo "Installation Complete!"
echo "========================================="
echo ""
echo "Installed tools:"
echo "  - XSCHEM: $(which xschem 2>/dev/null || echo 'Not found in PATH')"
echo "  - ngspice: $(which ngspice 2>/dev/null || echo 'Not found in PATH')"
echo "  - Python: $(python3 --version 2>/dev/null || echo 'Not found')"
echo "  - gnuplot: $(which gnuplot 2>/dev/null || echo 'Not found in PATH')"
echo ""
echo "Verification tests:"
echo "  1. Test XSCHEM: xschem --version"
echo "  2. Test ngspice: ngspice --version"
echo "  3. Test Python: python3 -c \"import numpy, matplotlib; print('Python packages OK')\""
echo ""
echo "Next steps:"
echo "  1. Source the environment: source config/environment/setup_env.sh"
echo "  2. Run an example: cd examples/common_source_amp && ./run_example.sh"
echo "  3. Start designing: xschem &"
echo ""
echo "For troubleshooting, see documentation/troubleshooting/install_issues.md"
echo "========================================="

# Run quick verification
echo ""
echo "Running quick verification..."
if command -v xschem &> /dev/null; then
    echo "✓ XSCHEM installed successfully"
else
    echo "✗ XSCHEM not found in PATH"
fi

if command -v ngspice &> /dev/null; then
    echo "✓ ngspice installed successfully"
else
    echo "✗ ngspice not found in PATH"
fi

if python3 -c "import numpy, matplotlib" &> /dev/null; then
    echo "✓ Python packages installed successfully"
else
    echo "✗ Python packages not installed correctly"
fi