# Step 6: MCP Tools Documentation

## Server Information
- **Server Name**: rnamotif
- **Version**: 1.0.0
- **Created Date**: 2024-12-24
- **Server Path**: `src/server.py`
- **API Framework**: FastMCP
- **Python Version**: 3.10+

## Job Management Tools

| Tool | Description | Return Format |
|------|-------------|---------------|
| `get_job_status` | Check job progress and status | Status object with timestamps |
| `get_job_result` | Get completed job results | Full result data or error |
| `get_job_log` | View job execution logs | Log lines with tail support |
| `cancel_job` | Cancel running job | Success/error confirmation |
| `list_jobs` | List all jobs with filtering | Array of job summaries |

---

## Sync Tools (Fast Operations < 10 min)

### Summary Table

| Tool | Description | Source Script | Est. Runtime | Input Type |
|------|-------------|---------------|--------------|------------|
| `search_trna_motifs` | Search tRNA cloverleaf structures | `scripts/trna_search.py` | ~30 sec | FASTA |
| `search_ire_motifs` | Search IRE stem-loop motifs with scoring | `scripts/ire_search.py` | ~15 sec | FASTA |
| `search_pseudoknot_motifs` | Search pseudoknot structures | `scripts/pseudoknot_search.py` | ~10 sec | FASTA |
| `search_hairpin_motifs` | Search hairpin structures | `scripts/hairpin_search.py` | ~8 sec | FASTA |
| `format_search_results` | Format RNAMotif results | `scripts/format_results.py` | ~5 sec | RNAMotif output |

### Tool Details

#### search_trna_motifs
- **Description**: Search for transfer RNA (tRNA) cloverleaf structure motifs in RNA sequences
- **Source Script**: `scripts/trna_search.py`
- **Estimated Runtime**: ~30 seconds for typical sequences

**Parameters:**
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| input_file | str | Yes | - | Path to FASTA file with RNA sequences |
| descriptor | str | No | "trna.descr" | Descriptor file name |
| output_file | str | No | None | Path to save search results |
| strict | bool | No | False | Use strict search mode |
| verbose | bool | No | False | Enable verbose output |

**Returns:**
```python
{
  "status": "success",
  "result": {
    "matches": [...],  # List of tRNA matches found
    "num_matches": 5,
    "sequences_processed": 3
  },
  "output_file": "path/to/results.txt",
  "metadata": {
    "tool": "trna_search",
    "execution_time_seconds": 12.5,
    "descriptor_used": "trna.general.descr"
  }
}
```

**Example:**
```
Use search_trna_motifs with input_file "examples/data/ecoli_test.fastn" and descriptor "trna.general.descr"
```

---

#### search_ire_motifs
- **Description**: Search for Iron Response Element (IRE) stem-loop motifs with scoring
- **Source Script**: `scripts/ire_search.py`
- **Estimated Runtime**: ~15 seconds for typical sequences

**Parameters:**
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| input_file | str | Yes | - | Path to FASTA file with RNA sequences |
| min_score | float | No | 0.0 | Minimum score threshold (0.0-1.0) |
| max_results | int | No | None | Maximum number of results |
| output_file | str | No | None | Path to save scored results |
| verbose | bool | No | False | Enable verbose output |

**Returns:**
```python
{
  "status": "success",
  "result": {
    "scored_matches": [...],  # Matches with scores
    "num_matches": 3,
    "score_range": [0.45, 0.87],
    "filtered_matches": 2  # After min_score filter
  },
  "metadata": {
    "min_score_applied": 0.5,
    "execution_time_seconds": 8.2
  }
}
```

**Example:**
```
Use search_ire_motifs with input_file "examples/data/ecoli_test.fastn", min_score 0.5, and max_results 10
```

---

#### search_pseudoknot_motifs
- **Description**: Search for pseudoknot structures with crossing base pairs
- **Source Script**: `scripts/pseudoknot_search.py`
- **Estimated Runtime**: ~10 seconds for typical sequences

**Parameters:**
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| input_file | str | Yes | - | Path to FASTA file with RNA sequences |
| pk_type | str | No | "pk1" | Pseudoknot type (pk1, pk_j1+2) |
| output_file | str | No | None | Path to save structures |
| strict | bool | No | False | Use strict search mode |
| verbose | bool | No | False | Enable verbose output |

**Example:**
```
Use search_pseudoknot_motifs with input_file "examples/data/test_sequences.fastn" and pk_type "pk1"
```

---

#### search_hairpin_motifs
- **Description**: Search for hairpin structures with stem and loop regions
- **Source Script**: `scripts/hairpin_search.py`
- **Estimated Runtime**: ~8 seconds for typical sequences

**Parameters:**
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| input_file | str | Yes | - | Path to FASTA file with RNA sequences |
| hairpin_type | str | No | "bulge" | Hairpin type (bulge, score1, score2) |
| output_file | str | No | None | Path to save structures |
| strict | bool | No | False | Use strict search mode |
| verbose | bool | No | False | Enable verbose output |

**Example:**
```
Use search_hairpin_motifs with input_file "examples/data/test_sequences.fastn" and hairpin_type "bulge"
```

---

#### format_search_results
- **Description**: Format and process RNAMotif search results using rmfmt, rmprune, or rm2ct
- **Source Script**: `scripts/format_results.py`
- **Estimated Runtime**: ~5 seconds for typical results

**Parameters:**
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| tool | str | Yes | - | Formatting tool (rmfmt, rmprune, rm2ct) |
| input_file | str | Yes | - | Path to RNAMotif output file |
| format_type | str | No | "view" | Format type for rmfmt (view, align, both) |
| sort_max | int | No | None | Maximum memory for sorting in MB |
| output_file | str | No | None | Path to save formatted output |
| verbose | bool | No | False | Enable verbose output |

**Examples:**
```
Use format_search_results with tool "rmfmt", input_file "results.txt", and format_type "view"
Use format_search_results with tool "rmprune" and input_file "results.txt"
Use format_search_results with tool "rm2ct" and input_file "results.txt"
```

---

## Submit Tools (Batch Processing and Background Jobs)

### Summary Table

| Tool | Description | Batch Support | Est. Runtime |
|------|-------------|---------------|--------------|
| `submit_batch_trna_search` | Batch tRNA search for multiple files | ✅ Multiple files | Variable |
| `submit_batch_ire_search` | Batch IRE search for multiple files | ✅ Multiple files | Variable |
| `submit_batch_pseudoknot_search` | Batch pseudoknot search | ✅ Multiple files | Variable |
| `submit_batch_hairpin_search` | Batch hairpin search | ✅ Multiple files | Variable |
| `submit_comprehensive_motif_search` | Run all search types on one file | ✅ All algorithms | Variable |

### Tool Details

#### submit_batch_trna_search
- **Description**: Submit batch tRNA motif search for multiple files
- **Source Script**: `scripts/trna_search.py`
- **Supports Batch**: ✅ Yes - Multiple files

**Parameters:**
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| input_files | List[str] | Yes | - | List of FASTA file paths |
| descriptor | str | No | "trna.descr" | Descriptor file for all searches |
| output_dir | str | No | auto | Directory for all outputs |
| job_name | str | No | auto | Custom job name |

**Returns:**
```python
{
  "status": "submitted",
  "job_id": "abc12345",
  "message": "Job submitted. Use get_job_status('abc12345') to check progress."
}
```

**Example:**
```
Use submit_batch_trna_search with input_files ["file1.fastn", "file2.fastn"] and descriptor "trna.general.descr"
```

---

#### submit_comprehensive_motif_search
- **Description**: Submit comprehensive motif search combining all search types
- **Source Script**: `scripts/comprehensive_search.py`
- **Supports Batch**: ✅ Yes - All algorithms

**Parameters:**
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| input_file | str | Yes | - | Path to FASTA file |
| search_types | List[str] | No | ["trna", "ire", "pseudoknot", "hairpin"] | Search types to run |
| output_dir | str | No | auto | Directory for outputs |
| job_name | str | No | auto | Custom job name |

**Runs:**
1. tRNA cloverleaf search
2. IRE stem-loop search
3. Pseudoknot structure search
4. Hairpin structure search
5. Results formatting and comparison

**Example:**
```
Use submit_comprehensive_motif_search with input_file "sequences.fastn" and search_types ["trna", "ire"]
```

---

## Workflow Examples

### Quick Analysis (Sync API)
```
1. Use search_trna_motifs with input_file "examples/data/ecoli_test.fastn"
   → Returns: {"status": "success", "result": {...}, "metadata": {...}}

2. Use format_search_results with tool "rmfmt" and input_file from step 1
   → Returns: Formatted view of tRNA matches
```

### Long-Running Batch Job (Submit API)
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

### Comprehensive Analysis
```
1. Submit: Use submit_comprehensive_motif_search with input_file "large_genome.fastn"
   → Returns: {"job_id": "xyz789", "status": "submitted"}

2. Monitor: Use get_job_status with job_id "xyz789" (check periodically)
   → Returns: Status updates as each search completes

3. Result: Use get_job_result with job_id "xyz789"
   → Returns: Complete analysis with all motif types found
```

---

## Error Handling

All tools return structured error responses:

```python
{
  "status": "error",
  "error": "Detailed error message",
  "error_type": "FileNotFoundError"  # When applicable
}
```

### Common Error Types
- **FileNotFoundError**: Input file doesn't exist
- **ValueError**: Invalid parameter values (e.g., negative scores)
- **TimeoutError**: Operation exceeded time limit
- **ValidationError**: Invalid FASTA format or content

---

## Performance Notes

### Sync Tool Performance
- **Small files** (<100 sequences): < 30 seconds
- **Medium files** (100-1000 sequences): 30 seconds - 5 minutes
- **Large files** (>1000 sequences): Use batch submission

### Memory Usage
- **Typical usage**: 40-50MB per search
- **Large datasets**: Up to 200MB
- **Concurrent jobs**: Managed automatically

### Optimization Tips
1. Use specific descriptors (e.g., "trna.general.descr") for better performance
2. Set reasonable min_score values for IRE searches
3. Use batch operations for multiple files
4. Monitor job logs for progress updates

---

## Development and Testing

### Running Tests
```bash
# Test basic functionality
mamba run -p ./env python test_server.py

# Test individual scripts
mamba run -p ./env python scripts/trna_search.py --input examples/data/ecoli_test.fastn --verbose

# Start development server
mamba run -p ./env fastmcp dev src/server.py
```

### Example Data Files
- `examples/data/ecoli_test.fastn` - E. coli sequences for testing
- `examples/data/test_sequences.fastn` - General test sequences
- Results available in `results/` directories

---

## Integration Notes

### Claude Desktop Configuration
```json
{
  "mcpServers": {
    "rnamotif": {
      "command": "mamba",
      "args": ["run", "-p", "./env", "python", "src/server.py"]
    }
  }
}
```

### FastMCP Installation
```bash
fastmcp install claude-code src/server.py
```

### Environment Requirements
- **Python**: 3.10+
- **Package Manager**: mamba (preferred) or conda
- **Key Dependencies**: fastmcp, loguru
- **RNAMotif**: 3.1.1 (included in environment)

---

## Success Criteria Verification

✅ **MCP Server Created**: `src/server.py` with 15 tools
✅ **Job Management**: Complete async job system
✅ **Sync Tools**: 5 tools for fast operations (<10 min)
✅ **Submit Tools**: 5 tools for batch processing
✅ **Error Handling**: Structured responses for all failure modes
✅ **Documentation**: Complete tool descriptions for LLM use
✅ **Testing**: All tools tested with example data
✅ **Server Startup**: No errors on `fastmcp dev src/server.py`

### Tool Count Summary
- **Job Management**: 5 tools (status, result, log, cancel, list)
- **Sync API**: 5 tools (trna, ire, pseudoknot, hairpin, format)
- **Submit API**: 5 tools (batch versions + comprehensive)
- **Total**: 15 tools

All tools have clear descriptions optimized for LLM understanding and include comprehensive examples and error handling.