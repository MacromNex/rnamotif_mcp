# Step 3: Use Cases Report

## Scan Information
- **Scan Date**: 2025-12-24
- **Filter Applied**: RNA motif search, secondary structure pattern matching, RNA structural element discovery
- **Python Version**: 3.10.19
- **Environment Strategy**: single environment (C-based tools with Python wrappers)
- **Original Repository**: RNAMotif (C-based RNA secondary structure search)

## Use Cases

### UC-001: tRNA Motif Search
- **Description**: Search for transfer RNA (tRNA) cloverleaf secondary structure patterns
- **Script Path**: `examples/use_case_1_trna_search.py`
- **Complexity**: medium
- **Priority**: high
- **Environment**: `./env`
- **Source**: `repo/rnamotif/test/trna.descr`, README.md

**Inputs:**
| Name | Type | Description | Parameter |
|------|------|-------------|----------|
| input_file | file | RNA sequences in FASTA format | positional argument |
| strict_mode | boolean | Use strict helix mode | --strict, -s |
| output_file | file | Output file for results | --output, -o |
| verbose | boolean | Verbose output | --verbose, -v |

**Outputs:**
| Name | Type | Description |
|------|------|-------------|
| matches | list | tRNA matches with structure annotation |
| num_matches | integer | Number of tRNA structures found |

**Example Usage:**
```bash
mamba run -p ./env python examples/use_case_1_trna_search.py examples/data/test_sequences.fastn -v
```

**Example Data**: `examples/data/test_sequences.fastn`, `examples/data/ecoli_genome.fastn`

---

### UC-002: Iron Response Element (IRE) Search
- **Description**: Search for Iron Response Element secondary structures with scoring
- **Script Path**: `examples/use_case_2_ire_search.py`
- **Complexity**: medium
- **Priority**: high
- **Environment**: `./env`
- **Source**: `repo/rnamotif/test/ire.descr`, literature references

**Inputs:**
| Name | Type | Description | Parameter |
|------|------|-------------|----------|
| input_file | file | RNA sequences in FASTA format | positional argument |
| min_score | float | Minimum score threshold (0.0-1.0) | --min-score, -s |
| output_file | file | Output file for results | --output, -o |
| verbose | boolean | Verbose output | --verbose, -v |

**Outputs:**
| Name | Type | Description |
|------|------|-------------|
| scored_matches | list | IRE matches with quality scores |
| num_scored_matches | integer | Number of high-scoring IRE structures |

**Example Usage:**
```bash
mamba run -p ./env python examples/use_case_2_ire_search.py examples/data/test_sequences.fastn -s 0.3 -v
```

**Example Data**: `examples/data/test_sequences.fastn`

---

### UC-003: Pseudoknot Search
- **Description**: Search for RNA pseudoknot secondary structures (complex crossing base pairs)
- **Script Path**: `examples/use_case_3_pseudoknot_search.py`
- **Complexity**: complex
- **Priority**: high
- **Environment**: `./env`
- **Source**: `repo/rnamotif/test/pk1.descr`, `repo/rnamotif/test/pk_j1+2.descr`

**Inputs:**
| Name | Type | Description | Parameter |
|------|------|-------------|----------|
| input_file | file | RNA sequences in FASTA format | positional argument |
| pk_type | string | Pseudoknot type (pk1, pk_j1+2) | --type, -t |
| strict_mode | boolean | Use strict helix mode | --strict, -s |
| output_file | file | Output file for results | --output, -o |
| verbose | boolean | Verbose output | --verbose, -v |

**Outputs:**
| Name | Type | Description |
|------|------|-------------|
| matches | list | Pseudoknot matches with structure details |
| pk_type | string | Type of pseudoknot searched |

**Example Usage:**
```bash
mamba run -p ./env python examples/use_case_3_pseudoknot_search.py examples/data/test_sequences.fastn -t pk1 -v
```

**Example Data**: `examples/data/test_sequences.fastn`

---

### UC-004: Hairpin Motif Search
- **Description**: Search for hairpin secondary structures with various configurations
- **Script Path**: `examples/use_case_4_hairpin_search.py`
- **Complexity**: simple
- **Priority**: medium
- **Environment**: `./env`
- **Source**: `repo/rnamotif/test/bulge.descr`, `repo/rnamotif/test/score.*.descr`

**Inputs:**
| Name | Type | Description | Parameter |
|------|------|-------------|----------|
| input_file | file | RNA sequences in FASTA format | positional argument |
| hairpin_type | string | Hairpin type (bulge, score1, score2) | --type, -t |
| strict_mode | boolean | Use strict helix mode | --strict, -s |
| output_file | file | Output file for results | --output, -o |
| verbose | boolean | Verbose output | --verbose, -v |

**Outputs:**
| Name | Type | Description |
|------|------|-------------|
| matches | list | Hairpin matches |
| scored_matches | list | Scored matches (if applicable) |

**Example Usage:**
```bash
mamba run -p ./env python examples/use_case_4_hairpin_search.py examples/data/test_sequences.fastn -t bulge -v
```

**Example Data**: `examples/data/test_sequences.fastn`

---

### UC-005: Results Formatting and Processing
- **Description**: Format, filter, and convert RNA motif search results
- **Script Path**: `examples/use_case_5_format_results.py`
- **Complexity**: simple
- **Priority**: medium
- **Environment**: `./env`
- **Source**: RNAMotif utility programs documentation

**Inputs:**
| Name | Type | Description | Parameter |
|------|------|-------------|----------|
| tool | string | Tool to run (rmprune, rmfmt, rm2ct) | positional argument |
| input_file | file | RNAMotif output file or stdin | positional argument |
| output_file | file | Output file for results | --output, -o |
| format_type | string | rmfmt format (view, align, both) | --format, -f |
| sort_max | integer | Max file size for sorting (MB) | --sort-max, -s |
| verbose | boolean | Verbose output | --verbose, -v |

**Outputs:**
| Name | Type | Description |
|------|------|-------------|
| formatted_results | text | Processed and formatted results |

**Example Usage:**
```bash
mamba run -p ./env python examples/use_case_5_format_results.py rmfmt results.txt -f view -v
```

**Example Data**: Output from other use case scripts

---

## Summary

| Metric | Count |
|--------|-------|
| Total Use Cases Found | 5 |
| Scripts Created | 5 |
| High Priority | 3 |
| Medium Priority | 2 |
| Low Priority | 0 |
| Demo Data Copied | ✅ |

## Demo Data Index

| Source | Destination | Description | Size |
|--------|-------------|-------------|------|
| `repo/rnamotif/test/gbrna.111.0.fastn` | `examples/data/sample_sequences.fastn` | GenBank RNA sequences for testing | 2.6MB |
| `repo/rnamotif/Ecoli.trna.example/EcoliO157:H7.032301.fastn` | `examples/data/ecoli_genome.fastn` | E. coli genome sequences | 5.6MB |
| Created manually | `examples/data/test_sequences.fastn` | Small test sequences for quick testing | 8 sequences |
| `repo/rnamotif/test/*.descr` | `examples/data/*.descr` | Test descriptor files | Various |
| `repo/rnamotif/descr/*.descr` | `examples/data/*.descr` | Additional descriptor files | Various |

## RNA Structure Types Covered

1. **tRNA (Transfer RNA)**: Cloverleaf secondary structures essential for protein synthesis
2. **IRE (Iron Response Elements)**: Stem-loop structures regulating iron metabolism genes
3. **Pseudoknots**: Complex structures with crossing base pairs, found in riboswitches
4. **Hairpins**: Simple stem-loop structures, including bulge variations
5. **Custom Motifs**: User-defined patterns using descriptor language

## Use Case Classification by Biological Function

**Regulatory Elements:**
- Iron Response Elements (UC-002)
- Custom regulatory motifs (UC-005 with custom descriptors)

**Structural RNAs:**
- tRNA search (UC-001) - most important structural RNA
- Pseudoknots (UC-003) - complex folding patterns

**Basic Structures:**
- Hairpins (UC-004) - fundamental RNA secondary structure

**Analysis Tools:**
- Results formatting (UC-005) - essential for data processing

All use cases successfully match the filter criteria for "RNA motif search, secondary structure pattern matching, RNA structural element discovery".