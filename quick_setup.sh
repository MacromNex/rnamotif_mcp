#!/bin/bash
# Quick setup script for RNAMotif MCP
# RNA secondary structure motif search and analysis using RNAMotif

set -e
cd "$(dirname "$0")"

echo "Setting up RNAMotif MCP..."

# Create conda/mamba environment with Python 3.10
(command -v mamba >/dev/null 2>&1 && mamba create -p ./env python=3.10 -y) || \
(command -v conda >/dev/null 2>&1 && conda create -p ./env python=3.10 -y) || \
(echo "Warning: Neither mamba nor conda found, creating venv instead" && python3 -m venv ./env)

# Install Python dependencies
./env/bin/pip install fastmcp loguru click pandas numpy tqdm

# Build RNAMotif if the sources are present. flex/bison generate the lexer and
# parser; without them the C build fails, so make sure they are available in
# the environment before invoking make.
if [ -d repo/rnamotif ]; then
    if [ ! -x ./env/bin/flex ] || [ ! -x ./env/bin/bison ]; then
        (mamba install -p ./env -c conda-forge flex bison -y) || \
        (conda install -p ./env -c conda-forge flex bison -y) || \
        echo "Warning: could not install flex/bison; the build below may fail"
    fi
    # Use the environment toolchain and build in a subshell so a failure cannot
    # leave this script in the wrong working directory.
    if (export PATH="$(pwd)/env/bin:$PATH"; cd repo/rnamotif && make); then
        echo "RNAMotif C tools built in repo/rnamotif/src"
    else
        echo "Error: failed to build the RNAMotif C tools" >&2
        exit 1
    fi
else
    echo "Note: repo/rnamotif not found - clone dacase/rnamotif there and rebuild to enable real searches"
fi

# Install MCP dependencies
./env/bin/pip install --ignore-installed fastmcp

echo "Setup complete for RNAMotif MCP!"
echo "To activate: conda activate ./env"
