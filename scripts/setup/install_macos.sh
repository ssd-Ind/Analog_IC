#!/bin/bash
# Installation script for macOS
# Open-source analog IC design tools
# Follows official XSchem macOS guide: https://github.com/StefanSchippers/xschem/blob/master/README_MacOS.md

set -e  # Exit on error

echo "========================================="
echo "Installing Open-Source Analog IC Design Tools"
echo "========================================="

# Check if Homebrew is installed
if ! command -v brew &> /dev/null; then
    echo "Homebrew not found. Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    
    # Add Homebrew to PATH for Apple Silicon
    if [[ $(uname -m) == "arm64" ]]; then
        echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zshrc
        source ~/.zshrc
    fi
fi

echo "Updating Homebrew..."
brew update

echo "Installing XQuartz (X11 window system)..."
if ! brew list --cask | grep -q xquartz; then
    echo "XQuartz not found. Installing via Homebrew..."
    brew install --cask xquartz
    echo "XQuartz installed. Please log out and log back in for X11 to be fully available."
    echo "You can also start XQuartz manually from Applications > Utilities > XQuartz"
else
    echo "XQuartz already installed."
fi

echo "Installing build dependencies..."
brew install automake autoconf libtool pkg-config
brew install cairo jpeg-turbo

echo "Checking Tcl/Tk installation..."
# Check if Tcl/Tk development libraries are available
if ! pkg-config --exists tcl 2>/dev/null || ! pkg-config --exists tk 2>/dev/null; then
    echo "Tcl/Tk development libraries not found via pkg-config."
    echo "Options:"
    echo "  1. Install via Homebrew (recommended for simplicity)"
    echo "  2. Build from source (follows official guide)"
    echo ""
    echo "Installing Tcl/Tk via Homebrew..."
    brew install tcl-tk
    # Add Tcl/Tk to pkg-config path
    export PKG_CONFIG_PATH="/opt/homebrew/opt/tcl-tk/lib/pkgconfig:$PKG_CONFIG_PATH"
fi

echo "Installing XSCHEM (schematic editor)..."
# Try Homebrew first (if available)
if brew list --formula | grep -q xschem; then
    brew upgrade xschem
    echo "XSCHEM installed via Homebrew."
else
    echo "XSCHEM not available in Homebrew. Building from source following official macOS guide..."
    
    # Clone XSchem repository
    XSCHEM_SRC="/tmp/xschem-$(date +%s)"
    git clone https://github.com/StefanSchippers/xschem.git "$XSCHEM_SRC"
    cd "$XSCHEM_SRC"
    
    # Set installation prefix to user directory (avoid sudo)
    INSTALL_PREFIX="$HOME/xschem-macos"
    
    # Configure with proper flags for macOS
    echo "Configuring XSchem for macOS with XQuartz support..."
    
    # Set CFLAGS and LDFLAGS for X11 and Tcl/Tk
    export CFLAGS="-I/opt/X11/include -I/opt/X11/include/cairo"
    export LDFLAGS="-L/opt/X11/lib"
    
    # Add Tcl/Tk paths if available via Homebrew
    if brew list --formula | grep -q tcl-tk; then
        TCLTK_PREFIX="$(brew --prefix tcl-tk)"
        export CFLAGS="$CFLAGS -I$TCLTK_PREFIX/include"
        export LDFLAGS="$LDFLAGS -L$TCLTK_PREFIX/lib"
    fi
    
    # Run configure with user prefix
    ./configure --prefix="$INSTALL_PREFIX" \
                --with-tcl=/usr/lib \
                --with-tk=/usr/lib \
                --with-x
    
    # For newer macOS versions, we may need to manually adjust Makefile.conf
    if [[ -f "src/Makefile.conf" ]]; then
        echo "Adjusting Makefile.conf for macOS..."
        # Backup original
        cp src/Makefile.conf src/Makefile.conf.backup
        
        # Update CFLAGS and LDFLAGS in Makefile.conf
        sed -i.bak "s|^CFLAGS=.*|CFLAGS=$CFLAGS -O2|" src/Makefile.conf
        sed -i.bak "s|^LDFLAGS=.*|LDFLAGS=$LDFLAGS -lm -lcairo -lX11 -lXrender -lxcb -lxcb-render -lX11-xcb -lXpm -ltcl8.6 -ltk8.6|" src/Makefile.conf
    fi
    
    echo "Building XSchem..."
    make -j$(sysctl -n hw.ncpu)
    
    echo "Installing XSchem to $INSTALL_PREFIX..."
    make install
    
    # Create symlink in ~/bin for easy access
    mkdir -p ~/bin
    ln -sf "$INSTALL_PREFIX/bin/xschem" ~/bin/xschem 2>/dev/null || true
    
    # Copy Tcl script files to workspace for persistence
    echo "Copying XSchem Tcl scripts to workspace..."
    XSCHEM_SHARE_DIR="$INSTALL_PREFIX/share/xschem"
    WORKSPACE_SHARE="$PWD/../../tools/xschem_share"
    mkdir -p "$WORKSPACE_SHARE"
    
    if [ -d "$XSCHEM_SHARE_DIR" ]; then
        cp -r "$XSCHEM_SHARE_DIR"/* "$WORKSPACE_SHARE"/ 2>/dev/null || true
        echo "Copied Tcl scripts to $WORKSPACE_SHARE"
    elif [ -d "src" ]; then
        # Fallback to source directory
        cp -r src/*.tcl "$WORKSPACE_SHARE"/ 2>/dev/null || true
        echo "Copied Tcl scripts from source to $WORKSPACE_SHARE"
    fi
    
    cd -
    echo "XSchem installed to $INSTALL_PREFIX"
    echo "Binary available at ~/bin/xschem (symlink)"
fi

echo "Installing ngspice (SPICE simulator)..."
brew install ngspice

echo "Installing gnuplot (plotting tool)..."
brew install gnuplot

echo "Installing Python and scientific packages..."
brew install python
pip3 install --upgrade pip
pip3 install numpy matplotlib scipy pandas sympy

echo "Installing Python SPICE interface..."
pip3 install PySpice

echo "Installing optional tools..."
echo "  - Magic VLSI (layout tool)..."
brew install magic

echo "  - KLayout (GDSII viewer)..."
brew install --cask klayout

echo "Setting up environment..."
mkdir -p ~/.xschem
mkdir -p ~/.ngspice

echo "Creating configuration files..."
cp -r config/xschem_config/* ~/.xschem/ 2>/dev/null || true
cp -r config/ngspice_config/* ~/.ngspice/ 2>/dev/null || true

echo "========================================="
echo "Installation Complete!"
echo "========================================="
echo ""
echo "Installed tools:"
echo "  - XSCHEM: $(which xschem 2>/dev/null || echo 'Not found in PATH')"
echo "  - ngspice: $(which ngspice 2>/dev/null || echo 'Not found in PATH')"
echo "  - Python: $(python3 --version 2>/dev/null || echo 'Not found')"
echo ""
echo "IMPORTANT for macOS:"
echo "  1. Ensure XQuartz is running (check Applications > Utilities > XQuartz)"
echo "  2. Set DISPLAY environment variable: export DISPLAY=:0"
echo "  3. Source the environment: source config/environment/setup_env.sh"
echo "     This sets DISPLAY, XSCHEM_SHAREDIR, and other required variables."
echo ""
echo "Next steps:"
echo "  1. Start XQuartz (if not already running)"
echo "  2. Source the environment: source config/environment/setup_env.sh"
echo "  3. Test XSchem: xschem --version"
echo "  4. Run an example: cd examples/common_source_amp && ./run_example.sh"
echo ""
echo "For troubleshooting, see documentation/troubleshooting/common_issues.md"