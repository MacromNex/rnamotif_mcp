# rnamotif MCP

> Model Context Protocol server for RNA secondary structure motif search and analysis using RNAMotif tools

## Table of Contents
- [Overview](#overview)
- [Installation](#installation)
- [Local Usage (Scripts)](#local-usage-scripts)
- [MCP Server Installation](#mcp-server-installation)
- [Using with Claude Code](#using-with-claude-code)
- [Using with Gemini CLI](#using-with-gemini-cli)
- [Available Tools](#available-tools)
- [Examples](#examples)
- [Troubleshooting](#troubleshooting)
- [Development](#development)

## Overview

The rnamotif MCP provides access to RNA secondary structure search and analysis tools through both direct script usage and Model Context Protocol (MCP) integration. It enables searching for specific RNA motifs like tRNA cloverleafs, Iron Response Elements (IRE), pseudoknots, and hairpins in RNA sequences.

### Features
- **tRNA Search**: Find transfer RNA cloverleaf secondary structure patterns
- **IRE Search**: Search for Iron Response Element stem-loop motifs with scoring
- **Pseudoknot Search**: Detect pseudoknot structures with crossing base pairs
- **Hairpin Search**: Find hairpin structures with stem and loop regions
- **Result Formatting**: Process and format search results using rmfmt, rmprune, rm2ct
- **Batch Processing**: Handle multiple files and comprehensive analysis workflows
- **MCP Integration**: Use with Claude Code, Gemini CLI, and other MCP clients

### Directory Structure
```
./
├── README.md               # This file
├── env/                    # Conda environment (Python 3.10)
├── src/
│   └── server.py           # MCP server with 15 tools
├── scripts/
│   ├── trna_search.py      # tRNA motif search
│   ├── ire_search.py       # IRE motif search with scoring
│   ├── pseudoknot_search.py# Pseudoknot structure search
│   ├── hairpin_search.py   # Hairpin structure search
│   ├── format_results.py   # Results formatting and processing
│   ├── comprehensive_search.py # Combined analysis workflows
│   └── lib/                # Shared utilities
├── examples/
│   └── data/               # Demo RNA sequences and descriptors
├── configs/                # Configuration files
├── repo/                   # Original RNAMotif repository
└── reports/                # Step reports and documentation
```

---

## Installation

### Prerequisites
- Conda or Mamba (mamba recommended for faster installation)
- Python 3.10+
- GCC, GNU make, flex and bison (to build the RNAMotif C tools;
  `quick_setup.sh` installs flex/bison into `./env` for you)

### Quick Setup

The easiest way to set up the environment is using the provided setup script:

```bash
cd rnamotif_mcp
bash quick_setup.sh
```

This will automatically create the environment and install all dependencies.

### Manual Installation (Alternative)

If you prefer manual installation:

```bash
# Create conda environment
mamba create -p ./env python=3.10 -y
mamba activate ./env

# Install MCP dependencies
pip install fastmcp loguru click pandas numpy tqdm

# Install the C build toolchain (lexer/parser generators)
mamba install -p ./env -c conda-forge flex bison -y

# Build RNAMotif C tools
cd repo/rnamotif
make
cd ../..
```

---

## Local Usage (Scripts)

You can use the scripts directly without MCP for local processing.

### Available Scripts

| Script | Description | Example |
|--------|-------------|---------|
| `scripts/trna_search.py` | Search for tRNA cloverleaf structures | See below |
| `scripts/ire_search.py` | Search for IRE motifs with scoring | See below |
| `scripts/pseudoknot_search.py` | Search for pseudoknot structures | See below |
| `scripts/hairpin_search.py` | Search for hairpin structures | See below |
| `scripts/format_results.py` | Format and process search results | See below |
| `scripts/comprehensive_search.py` | Combined analysis workflows | See below |

### Script Examples

#### tRNA Search

```bash
# Activate environment
mamba activate ./env

# Basic tRNA search
python scripts/trna_search.py \
  --input examples/data/ecoli_test.fastn \
  --output results/trna_output.txt \
  --verbose

# Using alternative descriptor for better matches
python scripts/trna_search.py \
  --input examples/data/ecoli_test.fastn \
  --descriptor trna.general.descr \
  --output results/trna_general.txt
```

**Parameters:**
- `--input, -i`: Input FASTA file with RNA sequences (required)
- `--output, -o`: Output file for results (default: prints to stdout)
- `--descriptor`: Descriptor file name (default: trna.descr)
- `--strict`: Use strict search mode
- `--verbose, -v`: Enable verbose output

#### IRE Search

```bash
# IRE search with scoring
python scripts/ire_search.py \
  --input examples/data/ecoli_test.fastn \
  --min-score 0.5 \
  --max-results 10 \
  --output results/ire_scored.txt \
  --verbose
```

**Parameters:**
- `--input, -i`: Input FASTA file (required)
- `--min-score`: Minimum score threshold 0.0-1.0 (default: 0.0)
- `--max-results`: Maximum number of results (default: unlimited)
- `--output, -o`: Output file for results
- `--verbose, -v`: Enable verbose output

#### Format Results

```bash
# Format results for viewing
python scripts/format_results.py rmfmt results.txt \
  --format view \
  --output formatted_view.txt \
  --verbose

# Prune redundant results
python scripts/format_results.py rmprune results.txt \
  --output pruned_results.txt

# Convert to CT format
python scripts/format_results.py rm2ct results.txt \
  --output structures.ct
```

**Parameters:**
- `tool`: Tool name (rmfmt, rmprune, rm2ct) (required)
- `input_file`: RNAMotif output file to process (required)
- `--format`: Format type for rmfmt (view, align, both)
- `--sort-max`: Maximum memory for sorting in MB
- `--output, -o`: Output file for results
- `--verbose, -v`: Enable verbose output

---

## MCP Server Installation

### Option 1: Using fastmcp (Recommended)

```bash
# Install MCP server for Claude Code
fastmcp install claude-code src/server.py --name rnamotif --with loguru
```

### Option 2: Manual Installation for Claude Code

```bash
# Add MCP server to Claude Code
claude mcp add rnamotif -- $(pwd)/env/bin/python $(pwd)/src/server.py

# Verify installation
claude mcp list
```

### Option 3: Configure via project `.mcp.json`

Claude Code does not read `mcpServers` from `~/.claude/settings.json`. Add the
entry to `.mcp.json` at the repository root (replace `<ABS_PATH>` with the
absolute path of this repository), then approve the server once in Claude Code:

```json
{
  "mcpServers": {
    "rnamotif": {
      "command": "<ABS_PATH>/rnamotif_mcp/env/bin/python",
      "args": ["<ABS_PATH>/rnamotif_mcp/src/server.py"]
    }
  }
}
```

---

## Using with Claude Code

After installing the MCP server, you can use it directly in Claude Code.

### Quick Start

```bash
# Start Claude Code
claude
```

### Example Prompts

#### Tool Discovery
```
What tools are available from rnamotif?
```

#### Basic Usage
```
Use search_trna_motifs with input_file @examples/data/ecoli_test.fastn and descriptor "trna.general.descr"
```

#### With Scoring
```
Use search_ire_motifs on @examples/data/ecoli_test.fastn with min_score 0.5 and max_results 10
```

#### Format Results
```
Use format_search_results with tool "rmfmt", input_file @results/trna_output.txt, and format_type "view"
```

#### Long-Running Tasks (Submit API)
```
Submit comprehensive motif search for @examples/data/ecoli_large.fastn
Then check the job status
```

#### Batch Processing
```
Process these files in batch for tRNA motifs:
- @examples/data/ecoli_test.fastn
- @examples/data/ecoli_small.fastn
- @examples/data/test_sequences.fastn
```

### Using @ References

In Claude Code, use `@` to reference files and directories:

| Reference | Description |
|-----------|-------------|
| `@examples/data/ecoli_test.fastn` | Reference a specific FASTA file |
| `@configs/trna_search_config.json` | Reference a config file |
| `@results/` | Reference output directory |

---

## Using with Gemini CLI

### Configuration

Add to `~/.gemini/settings.json` (replace `<ABS_PATH>` with the absolute path of this repository):

```json
{
  "mcpServers": {
    "rnamotif": {
      "command": "<ABS_PATH>/rnamotif_mcp/env/bin/python",
      "args": ["<ABS_PATH>/rnamotif_mcp/src/server.py"]
    }
  }
}
```

### Example Prompts

```bash
# Start Gemini CLI
gemini

# Example prompts (same as Claude Code)
> What tools are available?
> Use search_trna_motifs with file examples/data/ecoli_test.fastn
```

---

## Available Tools

### Quick Operations (Sync API)

These tools return results immediately (< 10 minutes):

| Tool | Description | Parameters |
|------|-------------|------------|
| `search_trna_motifs` | Search for tRNA cloverleaf structures | `input_file`, `descriptor`, `output_file`, `strict`, `verbose` |
| `search_ire_motifs` | Search for IRE stem-loop motifs with scoring | `input_file`, `min_score`, `max_results`, `output_file`, `verbose` |
| `search_pseudoknot_motifs` | Search for pseudoknot structures | `input_file`, `pk_type`, `output_file`, `strict`, `verbose` |
| `search_hairpin_motifs` | Search for hairpin structures | `input_file`, `hairpin_type`, `output_file`, `strict`, `verbose` |
| `format_search_results` | Format RNAMotif results | `tool`, `input_file`, `format_type`, `sort_max`, `output_file`, `verbose` |

### Long-Running Tasks (Submit API)

These tools return a job_id for tracking (> 10 minutes or batch processing):

| Tool | Description | Parameters |
|------|-------------|------------|
| `submit_batch_trna_search` | Batch tRNA search for multiple files | `input_files`, `descriptor`, `output_dir`, `job_name` |
| `submit_batch_ire_search` | Batch IRE search for multiple files | `input_files`, `min_score`, `max_results`, `output_dir`, `job_name` |
| `submit_batch_pseudoknot_search` | Batch pseudoknot search | `input_files`, `pk_type`, `output_dir`, `job_name` |
| `submit_batch_hairpin_search` | Batch hairpin search | `input_files`, `hairpin_type`, `output_dir`, `job_name` |
| `submit_comprehensive_motif_search` | Run all search types on one file | `input_file`, `search_types`, `output_dir`, `job_name` |

### Job Management Tools

| Tool | Description |
|------|-------------|
| `get_job_status` | Check job progress and status |
| `get_job_result` | Get results when completed |
| `get_job_log` | View execution logs |
| `cancel_job` | Cancel running job |
| `list_jobs` | List all jobs with optional filtering |

---

## Examples

### Example 1: tRNA Analysis

**Goal:** Find tRNA cloverleaf structures in E. coli sequences

**Using Script:**
```bash
python scripts/trna_search.py \
  --input examples/data/ecoli_test.fastn \
  --descriptor trna.general.descr \
  --output results/ecoli_trna.txt \
  --verbose
```

**Using MCP (in Claude Code):**
```
Use search_trna_motifs to process @examples/data/ecoli_test.fastn with descriptor "trna.general.descr" and save results to results/ecoli_trna/
```

**Expected Output:**
- tRNA matches with structure annotation
- Cloverleaf secondary structure patterns
- Match positions and confidence scores

### Example 2: IRE Motif Discovery

**Goal:** Find high-scoring Iron Response Elements

**Using Script:**
```bash
python scripts/ire_search.py \
  --input examples/data/ecoli_test.fastn \
  --min-score 0.5 \
  --max-results 20 \
  --output results/ire_analysis.txt \
  --verbose
```

**Using MCP (in Claude Code):**
```
Run search_ire_motifs on @examples/data/ecoli_test.fastn with min_score 0.5 and max_results 20
```

**Expected Output:**
- IRE stem-loop structures with quality scores
- Filtered results above minimum threshold
- Score distribution statistics

### Example 3: Comprehensive Motif Analysis

**Goal:** Run all search types on a sequence set

**Using Script:**
```bash
python scripts/comprehensive_search.py \
  --input examples/data/test_sequences.fastn \
  --search-types trna,ire,pseudoknot,hairpin \
  --output results/comprehensive/
```

**Using MCP (in Claude Code):**
```
Submit comprehensive motif search for @examples/data/test_sequences.fastn with all search types
```

**Expected Output:**
- Results from all motif search algorithms
- Comparative analysis across motif types
- Summary statistics and visualizations

### Example 4: Batch Processing

**Goal:** Process multiple files at once

**Using Script:**
```bash
python scripts/trna_search.py \
  --input-files examples/data/ecoli_test.fastn,examples/data/ecoli_small.fastn \
  --descriptor trna.general.descr \
  --output-dir results/batch/
```

**Using MCP (in Claude Code):**
```
Submit batch tRNA search for all FASTA files in @examples/data/
```

**Expected Output:**
- Results for each input file
- Aggregated statistics across all files
- Job tracking and progress monitoring

### Workflow Examples

#### Quick Analysis (Sync API)
```
1. Use search_trna_motifs with input_file "examples/data/ecoli_test.fastn"
   → Returns: {"status": "success", "result": {...}, "metadata": {...}}

2. Use format_search_results with tool "rmfmt" and input_file from step 1
   → Returns: Formatted view of tRNA matches
```

#### Long-Running Batch Job (Submit API)
```
1. Submit: Use submit_batch_trna_search with input_files ["file1.fastn", "file2.fastn", "file3.fastn"]
   → Returns: {"job_id": "abc123", "status": "submitted"}

2. Check: Use get_job_status with job_id "abc123"
   → Returns: {"status": "running", "job_id": "abc123", ...}

3. Monitor: Use get_job_log with job_id "abc123"
   → Returns: {"log_lines": ["Processing file1.fastn...", ...]}

4. Result: Use get_job_result with job_id "abc123"
   → Returns: {"status": "success", "result": {...}} when completed
```

#### Comprehensive Analysis
```
1. Submit: Use submit_comprehensive_motif_search with input_file "large_genome.fastn"
   → Returns: {"job_id": "xyz789", "status": "submitted"}

2. Monitor: Use get_job_status with job_id "xyz789" (check periodically)
   → Returns: Status updates as each search completes

3. Result: Use get_job_result with job_id "xyz789"
   → Returns: Complete analysis with all motif types found
```

---

## Demo Data

The `examples/data/` directory contains sample data for testing:

| File | Description | Use With | Size |
|------|-------------|----------|------|
| `ecoli_test.fastn` | E. coli genome (same file as ecoli_genome.fastn) | All search tools | ~5.6MB |
| `ecoli_small.fastn` | Small E. coli sequence subset | Batch testing | ~60KB |
| `ecoli_large.fastn` | Medium E. coli sequence set | Submit API testing | ~3MB |
| `ecoli_genome.fastn` | Full E. coli genome sequences | Comprehensive analysis | ~5.6MB |
| `test_sequences.fastn` | General test sequences | Quick validation | ~1KB |
| `sample_sequences.fastn` | GenBank RNA sequences | General testing | ~2.6MB |
| `*.descr` | Descriptor files for motif definitions | Search configuration | Various |

---

## Configuration Files

The `configs/` directory contains configuration templates:

| Config | Description | Parameters |
|--------|-------------|------------|
| `default_config.json` | Base settings for all scripts | Common timeouts, paths, validation |
| `trna_search_config.json` | tRNA-specific settings | Descriptor options, performance notes |
| `ire_search_config.json` | IRE-specific settings | Scoring parameters, filtering options |
| `pseudoknot_search_config.json` | Pseudoknot settings | Type mappings, complexity notes |
| `hairpin_search_config.json` | Hairpin settings | Type descriptions, scoring variants |
| `format_results_config.json` | Formatting tool settings | Tool parameters, workflow recommendations |

### Config Example

```json
{
  "timeout": 300,
  "max_filesize_mb": 100,
  "descriptor_search_paths": [
    "examples/data/",
    "repo/rnamotif/test/",
    "repo/rnamotif/descr/",
    "repo/rnamotif/Ecoli.trna.example/"
  ],
  "output_format": "text",
  "verbose": false
}
```

---

## Troubleshooting

### Environment Issues

**Problem:** Environment not found
```bash
# Recreate environment
mamba create -p ./env python=3.10 -y
mamba activate ./env
pip install fastmcp loguru click pandas numpy tqdm
# NOTE: mamba create resets an existing ./env, so reinstall the C build
# toolchain (flex/bison) before rebuilding the RNAMotif tools below.
mamba install -p ./env -c conda-forge flex bison -y
```

**Problem:** Import errors
```bash
# Verify installation
python -c "from src.server import mcp"
```

**Problem:** RNAMotif tools not found
```bash
# Rebuild C tools
cd repo/rnamotif
make clean && make
cd ../..
```

### MCP Issues

**Problem:** Server not found in Claude Code
```bash
# Check MCP registration
claude mcp list

# Re-add if needed
claude mcp remove rnamotif
claude mcp add rnamotif -- $(pwd)/env/bin/python $(pwd)/src/server.py
```

**Problem:** Tools not working
```bash
# Test server directly
mamba run -p ./env python -c "
from src.server import mcp
print('Server loaded successfully')
"
```

### Job Issues

**Problem:** Job stuck in pending
```bash
# Check job directory
ls -la jobs/

# View job log
Use get_job_log with job_id "<job_id>" to see details
```

**Problem:** Job failed
```bash
# Check logs for error details
Use get_job_log with job_id "<job_id>" and tail 100 to see error details
```

### Common Error Messages

**"File not found"**: Check that input file path is correct and file exists
**"Invalid descriptor"**: Ensure descriptor file exists in search paths
**"Timeout exceeded"**: Large files may need submit API instead of sync API
**"Invalid FASTA format"**: Verify input file contains valid RNA/DNA sequences

---

## Development

### Running Tests

```bash
# Activate environment
mamba activate ./env

# Test individual scripts
python scripts/trna_search.py --help
python scripts/trna_search.py --input examples/data/ecoli_test.fastn --verbose

# Test MCP server
mamba run -p ./env fastmcp dev inspector src/server.py
```

### Starting Dev Server

```bash
# Run MCP server in development mode
fastmcp dev inspector src/server.py
```

### Test with Claude Code

```bash
# Add development server
claude mcp add rnamotif-dev -- $(pwd)/env/bin/python $(pwd)/src/server.py

# Test tools
claude
# Then: "What tools are available from rnamotif?"
```

---

## Performance Notes

### Expected Execution Times
- **Small files** (<100 sequences): < 30 seconds
- **Medium files** (100-1000 sequences): 30 seconds - 5 minutes
- **Large files** (>1000 sequences): Use submit API for background processing

### Memory Usage
- **Typical usage**: 40-50MB per search
- **Large datasets**: Up to 200MB
- **Environment**: ~450MB for `./env` (Python 3.10 + fastmcp + flex/bison)

### Optimization Tips
1. Use specific descriptors (e.g., "trna.general.descr") for better performance
2. Set reasonable min_score values for IRE searches to reduce results
3. Use batch operations for multiple files to leverage parallelization
4. Monitor job logs for progress updates on long-running tasks

---

## License

Based on [RNAMotif](https://github.com/dacase/rnamotif) by David A. Case et al.

## Credits

- **RNAMotif**: Original C-based RNA secondary structure search tools
- **FastMCP**: Model Context Protocol framework for tool integration
- **NucleicMCP**: Comprehensive suite for nucleic acid sequence analysis tools
