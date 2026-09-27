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

# Build RNAMotif if repo exists
if [ -d repo/rnamotif ]; then
    cd repo/rnamotif && make && cd ../..
fi

# Install MCP dependencies
./env/bin/pip install --ignore-installed fastmcp

echo "Setup complete for RNAMotif MCP!"
echo "To activate: conda activate ./env"
