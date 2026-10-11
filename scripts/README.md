# RNAMotif MCP Scripts

Clean, self-contained scripts extracted from use cases for MCP tool wrapping.

## Design Principles

1. **Minimal Dependencies**: Only essential packages imported (standard library)
2. **Self-Contained**: Functions inlined where possible, shared library for common code
3. **Configurable**: Parameters in config files, not hardcoded
4. **MCP-Ready**: Each script has a main function ready for MCP wrapping

## Scripts

| Script | Description | Dependencies | Config | Tested |
|--------|-------------|-------------|--------|--------|
| `trna_search.py` | Search for tRNA motifs | Standard lib + shared | `configs/trna_search_config.json` | ✅ Yes |
| `ire_search.py` | Search for IRE motifs with scoring | Standard lib + shared | `configs/ire_search_config.json` | ✅ Yes |
| `pseudoknot_search.py` | Search for pseudoknot structures | Standard lib + shared | `configs/pseudoknot_search_config.json` | ✅ Yes |
| `hairpin_search.py` | Search for hairpin structures | Standard lib + shared | `configs/hairpin_search_config.json` | ✅ Yes |
| `format_results.py` | Format and process results | Standard lib + shared | `configs/format_results_config.json` | ✅ Yes |

## Shared Library

**Path**: `scripts/lib/`

| Module | Functions | Description |
|--------|-----------|-------------|
| `rnamotif.py` | 2 classes, 2 functions | Core RNAMotif functionality |
| `io.py` | 7 functions | File I/O utilities |
| `utils.py` | 8 functions | General utilities |

**Total Functions**: 17

## Usage

### Prerequisites

```bash
# Activate environment (prefer mamba over conda)
mamba activate ./env  # or: conda activate ./env
```

### Basic Usage

```bash
# Search for tRNA motifs
python scripts/trna_search.py --input examples/data/ecoli_test.fastn --output results/trna_results.txt

# Search for IRE motifs with scoring
python scripts/ire_search.py --input examples/data/ecoli_test.fastn --min-score 0.5 --output results/ire_results.txt

# Search for pseudoknots
python scripts/pseudoknot_search.py --input examples/data/test_sequences.fastn --pk-type pk1 --output results/pk_results.txt

# Search for hairpins
python scripts/hairpin_search.py --input examples/data/test_sequences.fastn --hairpin-type bulge --output results/hairpin_results.txt

# Format results
python scripts/format_results.py rmfmt results/trna_results.txt --format view --output results/formatted.txt
```

### With Custom Config

```bash
python scripts/trna_search.py --input FILE --output FILE --config configs/trna_search_config.json
```

### Command-line Options

All scripts support these common options:
- `--input`, `-i`: Input FASTA file (required)
- `--output`, `-o`: Output file (optional, defaults to stdout)
- `--config`, `-c`: JSON config file (optional)
- `--verbose`, `-v`: Verbose output
- `--help`, `-h`: Show help

The four search scripts (`trna_search.py`, `ire_search.py`, `pseudoknot_search.py`,
`hairpin_search.py`) additionally support batch mode:
- `--input-files`: Comma-separated list of FASTA files (each is searched in turn)
- `--output-dir`: Directory to write one `<stem>_results.txt` per input file

### Script-specific Options

#### tRNA Search (`trna_search.py`)
- `--descriptor`, `-d`: Descriptor file name (default: trna.descr)
- `--strict`, `-s`: Use strict helix mode

**Recommended**: Use `trna.general.descr` for better match rates

#### IRE Search (`ire_search.py`)
- `--descriptor`, `-d`: Descriptor file name (default: ire.descr)
- `--min-score`, `-s`: Minimum score threshold (0.0-1.0, default: 0.0)
- `--max-results`, `-m`: Maximum number of results

#### Pseudoknot Search (`pseudoknot_search.py`)
- `--pk-type`, `-t`: Pseudoknot type (pk1, pk_j1+2, default: pk1)
- `--strict`, `-s`: Use strict helix mode

#### Hairpin Search (`hairpin_search.py`)
- `--hairpin-type`, `-t`: Hairpin type (bulge, score1, score2, default: bulge)
- `--strict`, `-s`: Use strict helix mode

#### Format Results (`format_results.py`)
- First argument: Tool name (rmfmt, rmprune, rm2ct)
- Second argument: Input file path
- `--format`, `-f`: Format type for rmfmt (view, align, both, default: view)
- `--sort-max`, `-s`: Maximum file size for sorting (MB, default: 30)

## Examples

### Complete Workflow

```bash
# 1. Search for tRNA motifs
python scripts/trna_search.py \\
    --input examples/data/ecoli_test.fastn \\
    --descriptor trna.general.descr \\
    --output results/step1_trna.txt \\
    --verbose

# 2. Remove redundant matches
python scripts/format_results.py rmprune results/step1_trna.txt \\
    --output results/step2_pruned.txt \\
    --verbose

# 3. Format for viewing
python scripts/format_results.py rmfmt results/step2_pruned.txt \\
    --format view \\
    --output results/step3_formatted.txt \\
    --verbose

# 4. Search for IRE motifs
python scripts/ire_search.py \\
    --input examples/data/ecoli_test.fastn \\
    --min-score 0.0 \\
    --output results/ire_results.txt \\
    --verbose
```

### Testing Scripts

```bash
# Test all scripts with minimal data
python scripts/trna_search.py --input examples/data/test_sequences.fastn --verbose
python scripts/ire_search.py --input examples/data/test_sequences.fastn --verbose
python scripts/pseudoknot_search.py --input examples/data/test_sequences.fastn --verbose
python scripts/hairpin_search.py --input examples/data/test_sequences.fastn --verbose
python scripts/format_results.py rmfmt results/uc_001/working_trna_results.txt --verbose
```

## Configuration

### Default Configuration

Each script ships its own defaults in code. Pass a JSON file with `--config` to override them;
`configs/default_config.json` documents the shared defaults (it is not auto-loaded). A config file may be
flat (`{"timeout": 600}`) or use the shipped sections (`common`, `search_parameters`, ...), which are
flattened automatically. Precedence: built-in defaults < `--config` file < explicit CLI flags.

### Custom Configuration Example

```json
{
  "descriptor": "trna.general.descr",
  "search_parameters": {
    "strict_mode": false,
    "timeout": 600,
    "verbose": true
  },
  "output": {
    "include_header": true,
    "include_metadata": true
  }
}
```

## For MCP Wrapping (Step 6)

Each script exports a main function that can be wrapped:

```python
from scripts.trna_search import run_trna_search
from scripts.ire_search import run_ire_search

# In MCP tool:
@mcp.tool()
def search_trna_motifs(input_file: str, output_file: str = None):
    result = run_trna_search(input_file, output_file)
    return result

@mcp.tool()
def search_ire_motifs(input_file: str, min_score: float = 0.0, output_file: str = None):
    result = run_ire_search(input_file, output_file, min_score=min_score)
    return result
```

### Main Functions

| Script | Main Function | Key Parameters |
|--------|---------------|----------------|
| `trna_search.py` | `run_trna_search(input_file, output_file=None, config=None, **kwargs)` | descriptor, strict_mode |
| `ire_search.py` | `run_ire_search(input_file, output_file=None, config=None, **kwargs)` | min_score, max_results |
| `pseudoknot_search.py` | `run_pseudoknot_search(input_file, output_file=None, config=None, **kwargs)` | pk_type, strict_mode |
| `hairpin_search.py` | `run_hairpin_search(input_file, output_file=None, config=None, **kwargs)` | hairpin_type, strict_mode |
| `format_results.py` | `run_format_results(tool, input_file, output_file=None, config=None, **kwargs)` | format_type, sort_max |

### Return Format

All main functions return a standardized dict:

```python
{
    'status': 'success' | 'error',
    'result': {...},           # Main computation result
    'output_file': str | None, # Path to output file if saved
    'metadata': {             # Execution metadata
        'tool': str,
        'input_file': str,
        'command': str,
        'execution_time_seconds': float,
        'num_matches': int,
        'config': dict
    }
}
```

## Performance Notes

- All scripts complete within 30 seconds on test data
- Memory usage is reasonable (~100MB per search)
- Larger files (5MB+) take proportionally longer but are manageable
- Scripts are optimized for single-threaded execution

## Dependencies

### Repository Dependencies

All scripts require access to the RNAMotif repository:
- `repo/rnamotif/src/` - Contains executables (rnamotif, rmfmt, rmprune, rm2ct)
- `repo/rnamotif/efndata/` - Energy data files
- `repo/rnamotif/test/` - Descriptor files
- `repo/rnamotif/Ecoli.trna.example/` - Alternative descriptors

### Python Dependencies

Only standard library packages:
- `argparse`, `pathlib`, `json`, `time`, `subprocess`, `os`, `sys`
- `typing` (for type hints)

### Environment

- Designed for Python 3.7+
- Tested with mamba/conda environment in `./env`
- No external Python packages required beyond standard library

## Troubleshooting

### Common Issues

1. **"Descriptor file not found"** - Check that the descriptor exists in test/ or Ecoli.trna.example/ directories
2. **"Input file not found"** - Verify FASTA file path and format
3. **"Tool not found"** - Ensure RNAMotif tools are compiled in repo/rnamotif/src/
4. **No matches found** - Try different descriptors or larger input files

### Debug Mode

Run scripts with `--verbose` for detailed execution information:

```bash
python scripts/trna_search.py --input FILE --verbose
```

### Validation

All scripts validate:
- Input file existence and FASTA format
- Descriptor file availability
- Tool executable paths
- Environment variables (EFNDATA)

## Notes

- Scripts are independent and can run without the original use case files
- Shared library (`scripts/lib/`) provides common functionality
- Configuration files are optional - scripts have sensible defaults
- All scripts are tested and produce correct outputs
- Path resolution automatically finds descriptors in multiple locations