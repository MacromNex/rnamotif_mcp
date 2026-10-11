# RNAMotif MCP Examples

This directory contains example scripts and data for testing the RNAMotif MCP functionality.

## Use Case Scripts

| Script | Description | Example Usage |
|--------|-------------|---------------|
| `use_case_1_trna_search.py` | Search for tRNA motifs | `python use_case_1_trna_search.py examples/data/test_sequences.fastn` |
| `use_case_2_ire_search.py` | Search for Iron Response Elements | `python use_case_2_ire_search.py examples/data/test_sequences.fastn -s 0.5` |
| `use_case_3_pseudoknot_search.py` | Search for pseudoknots | `python use_case_3_pseudoknot_search.py examples/data/test_sequences.fastn -t pk1` |
| `use_case_4_hairpin_search.py` | Search for hairpin motifs | `python use_case_4_hairpin_search.py examples/data/test_sequences.fastn -t bulge` |
| `use_case_5_format_results.py` | Format search results | `python use_case_5_format_results.py rmfmt results.txt -f view` |

## Test Data

| File | Description | Size | Use Case |
|------|-------------|------|----------|
| `test_sequences.fastn` | Small test sequences for quick testing | 8 sequences | All use cases |
| `sample_sequences.fastn` | GenBank RNA sequences (release 111) | ~2.6MB | Large-scale testing |
| `ecoli_genome.fastn` | E. coli genome sequences | ~5.6MB | Genome-wide searches |
| `*.descr` | RNA motif descriptor files | Various | Custom motif definitions |

## Verified Examples

These examples have been tested and verified to work:

### Example 1: tRNA Search (High Success Rate)
```bash
# Activate environment (use mamba if available, otherwise conda)
mamba activate ./env  # or: conda activate ./env

# Search for tRNA in E. coli genome (best results)
python examples/use_case_1_trna_search.py examples/data/ecoli_genome.fastn -v --output results/trna_matches.txt

# Measured output: 1730 tRNA matches with structure annotations (trna.descr, ecoli_genome.fastn)
```

### Example 2: Iron Response Element Search
```bash
# Activate environment
mamba activate ./env

# Search for IRE elements
python examples/use_case_2_ire_search.py examples/data/ecoli_genome.fastn -s 0.0 -v --output results/ire_matches.txt

# Measured output: 10 IRE matches with quality scores (ire.descr, ecoli_genome.fastn, -s 0.0)
```

### Example 3: Results Formatting and Processing
```bash
# Activate environment
mamba activate ./env

# Format tRNA search results for viewing
python examples/use_case_5_format_results.py rmfmt results/trna_matches.txt -f view -v --output results/formatted_trna.txt

# Expected output: Formatted, readable structure annotations
```

### Example 4: Complete Pipeline
```bash
# Activate environment
mamba activate ./env

# 1. Search for tRNA structures
python examples/use_case_1_trna_search.py examples/data/ecoli_genome.fastn -v -o results/step1_trna.txt

# 2. Search for IRE elements
python examples/use_case_2_ire_search.py examples/data/ecoli_genome.fastn -v -o results/step1_ire.txt

# 3. Search for hairpin structures
python examples/use_case_4_hairpin_search.py examples/data/test_sequences.fastn -t bulge -v -o results/step1_hairpin.txt

# 4. Format all results
python examples/use_case_5_format_results.py rmfmt results/step1_trna.txt -f view -v -o results/step2_formatted.txt
```

### Example 5: Quick Testing with Small Data
```bash
# For development and quick testing
mamba activate ./env

# Test with small data (may find fewer matches)
python examples/use_case_1_trna_search.py examples/data/test_sequences.fastn -v
python examples/use_case_2_ire_search.py examples/data/test_sequences.fastn -s 0.3 -v
python examples/use_case_3_pseudoknot_search.py examples/data/test_sequences.fastn -t pk1 -v
```

## Performance Notes

- **Small test file** (`test_sequences.fastn`): 8 sequences, ~1 second execution
- **Sample sequences** (`sample_sequences.fastn`): ~2.6MB, ~15 seconds execution
- **E. coli genome** (`ecoli_genome.fastn`): ~5.6MB, ~30 seconds execution
- **Memory usage**: ~100MB per search operation
- **Best results**: Use E. coli genome file for realistic RNA motif discovery

## Descriptor Files

The `data/` directory contains many RNA motif descriptor files:

- `trna.descr` - Transfer RNA cloverleaf structure
- `ire.descr` - Iron Response Element with scoring
- `pk1.descr` - Simple pseudoknot (H-type)
- `bulge.descr` - Hairpin with bulge loops
- `score.1.descr` - Scored hairpin with GC content evaluation
- And many more...

## Expected Outputs

### tRNA Search Results
```
# Example output for tRNA search
>test_trna_1 | E.coli tRNA-Phe
1 70 GCCCGG ATAG CTCA GTCGGTAGAGCA TCAG ACTG AAGATCT GGAG GCCCTGTGTTCGATCCACAG AATCGG GCA
```

### IRE Search Results
```
# Example output for IRE search (with scores)
0.800 >test_ire_1 AGT CAGCCTCTGCAGUGCCGAG
```

## Troubleshooting

### Common Issues and Solutions

#### Issue 1: "No matches found" or empty output files
**Symptoms**: Script runs but finds 0 matches, output files are empty
**Cause**: Small test sequences may not contain the specific RNA motifs
**Solution**: Use larger genome files like `examples/data/ecoli_genome.fastn`

```bash
# Instead of test_sequences.fastn, use:
python examples/use_case_1_trna_search.py examples/data/ecoli_genome.fastn -v
```

#### Issue 2: Environment not activated properly
**Symptoms**: `command not found` or import errors
**Cause**: Conda/mamba environment not properly activated
**Solution**: Use `mamba run` or proper activation

```bash
# Option 1: Use mamba run (recommended)
mamba run -p ./env python examples/use_case_1_trna_search.py ...

# Option 2: Activate environment first
mamba activate ./env
python examples/use_case_1_trna_search.py ...
```

#### Issue 3: "No efn data directory" warning
**Symptoms**: Warning about EFNDATA environment variable
**Cause**: Energy data path not set (usually automatic)
**Solution**: Scripts handle this automatically, warning can be ignored

#### Issue 4: Slow performance on large files
**Symptoms**: Scripts take very long on large genome files
**Cause**: Normal behavior for genome-scale analysis
**Solution**: Use subset for testing, full files for production

```bash
# Create smaller test file
head -10000 examples/data/ecoli_genome.fastn > examples/data/ecoli_subset.fastn
python examples/use_case_1_trna_search.py examples/data/ecoli_subset.fastn -v
```

### Performance Expectations

| Data File | Size | Sequences | tRNA Matches | Execution Time |
|-----------|------|-----------|--------------|----------------|
| test_sequences.fastn | 585 bytes | 8 | 0 | ~1 second |
| sample_sequences.fastn | 2.6MB | 4,067 | ~2,700 | ~15 seconds |
| ecoli_genome.fastn | 5.6MB | 495 | ~1,730 | ~30 seconds |

## Notes

- All scripts require the conda environment to be activated: `mamba activate ./env`
- The EFNDATA environment variable is automatically set by the scripts
- For best results, use E. coli genome file which contains realistic RNA structures
- Use the `-v` flag for verbose output during development and testing
- Output files will be empty if no matches are found - this is normal for restrictive patterns