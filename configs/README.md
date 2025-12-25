# RNAMotif MCP Configuration Files

Configuration files for the RNAMotif MCP scripts extracted from use cases.

## Configuration Hierarchy

1. **`default_config.json`** - Base settings for all scripts
2. **Script-specific configs** - Override defaults for each script
3. **Runtime parameters** - Command-line arguments override config files

## Configuration Files

| File | Purpose | Used By |
|------|---------|---------|
| `default_config.json` | Base configuration for all scripts | All scripts |
| `trna_search_config.json` | tRNA search specific settings | `scripts/trna_search.py` |
| `ire_search_config.json` | IRE search specific settings | `scripts/ire_search.py` |
| `pseudoknot_search_config.json` | Pseudoknot search settings | `scripts/pseudoknot_search.py` |
| `hairpin_search_config.json` | Hairpin search settings | `scripts/hairpin_search.py` |
| `format_results_config.json` | Results formatting settings | `scripts/format_results.py` |

## Usage

### Using Default Configuration

Scripts will automatically use default settings:

```bash
python scripts/trna_search.py --input data.fastn
```

### Using Custom Configuration

```bash
python scripts/trna_search.py --input data.fastn --config configs/trna_search_config.json
```

### Runtime Overrides

Command-line arguments override config file settings:

```bash
# This will use IRE config but override min_score
python scripts/ire_search.py --input data.fastn --config configs/ire_search_config.json --min-score 0.8
```

## Configuration Structure

### Common Settings (in default_config.json)

```json
{
  "common": {
    "timeout": 300,           // Execution timeout in seconds
    "verbose": false,         // Enable verbose output
    "strict_mode": false,     // Use strict helix mode
    "include_metadata": true  // Include execution metadata
  },
  "paths": {
    "descriptors_dir": "repo/rnamotif/test",
    "efndata_dir": "repo/rnamotif/efndata",
    "tools_dir": "repo/rnamotif/src"
  },
  "validation": {
    "check_input_files": true,
    "validate_fasta": true
  }
}
```

### Script-Specific Settings

Each script config can override defaults and add specific settings:

```json
{
  "descriptor": "trna.descr",
  "motif_type": "tRNA",
  "search_parameters": {
    "timeout": 600          // Override default timeout
  }
}
```

## Customization Examples

### High-Performance Configuration

```json
{
  "_description": "High-performance settings for large datasets",
  "search_parameters": {
    "timeout": 1800,        // 30 minutes
    "verbose": true
  },
  "performance": {
    "max_file_size_mb": 1000,
    "memory_limit_mb": 2048
  }
}
```

### Quick Testing Configuration

```json
{
  "_description": "Fast settings for testing",
  "search_parameters": {
    "timeout": 60,          // 1 minute
    "verbose": true
  },
  "output": {
    "include_header": false,
    "format_results": false
  }
}
```

### Strict Search Configuration

```json
{
  "_description": "Strict matching for high-quality results",
  "search_parameters": {
    "strict_mode": true
  },
  "scoring": {
    "min_score": 0.8,       // High threshold
    "max_results": 10       // Limit to top results
  }
}
```

## Parameter Reference

### Search Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `timeout` | int | 300 | Execution timeout in seconds |
| `verbose` | bool | false | Enable verbose output |
| `strict_mode` | bool | false | Use strict helix mode |

### Output Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `include_header` | bool | true | Add header to output files |
| `include_metadata` | bool | true | Include execution metadata |
| `format_results` | bool | true | Format output for readability |

### Scoring Parameters (IRE Search)

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `min_score` | float | 0.0 | Minimum score threshold (0.0-1.0) |
| `max_results` | int | null | Maximum number of results |
| `sort_by_score` | bool | true | Sort results by score |

### Type Parameters (Pseudoknot/Hairpin)

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pk_type` | string | "pk1" | Pseudoknot type (pk1, pk_j1+2) |
| `hairpin_type` | string | "bulge" | Hairpin type (bulge, score1, score2) |

### Formatting Parameters (Format Results)

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `format` | string | "view" | Format type (view, align, both) |
| `sort_max` | int | 30 | Max file size for sorting (MB) |

## Best Practices

### 1. Use Hierarchical Configuration

Start with defaults, override for specific needs:

```json
{
  "_extends": "default_config.json",
  "descriptor": "trna.general.descr",
  "search_parameters": {
    "timeout": 600
  }
}
```

### 2. Document Custom Configs

Always include description and source:

```json
{
  "_description": "Custom config for large genome analysis",
  "_created_by": "researcher_name",
  "_date": "2024-12-24"
}
```

### 3. Environment-Specific Configs

Create configs for different environments:

```
configs/
├── production_config.json
├── development_config.json
└── testing_config.json
```

### 4. Validate Configuration

Test custom configs before use:

```bash
# Test with small data first
python scripts/trna_search.py --input small_test.fastn --config custom_config.json --verbose
```

## Common Use Cases

### 1. Large Genome Analysis

```json
{
  "search_parameters": {
    "timeout": 3600,
    "verbose": true
  },
  "performance": {
    "max_file_size_mb": 500
  }
}
```

### 2. High-Quality Filtering

```json
{
  "scoring": {
    "min_score": 0.7,
    "max_results": 50
  },
  "search_parameters": {
    "strict_mode": true
  }
}
```

### 3. Batch Processing

```json
{
  "output": {
    "include_header": false,
    "format_results": false
  },
  "search_parameters": {
    "verbose": false,
    "timeout": 1800
  }
}
```

### 4. Development/Testing

```json
{
  "search_parameters": {
    "timeout": 30,
    "verbose": true
  },
  "validation": {
    "check_input_files": true,
    "validate_fasta": true
  }
}
```

## Validation Rules

### Required Fields
- All configs must be valid JSON
- Timeout must be positive integer
- Score values must be between 0.0 and 1.0

### Recommended Fields
- `_description`: Purpose of the configuration
- `_source`: Where settings came from
- Field comments for complex configurations

### Invalid Combinations
- `strict_mode: true` with very short timeouts
- `min_score > 0.9` with `max_results: 1` (too restrictive)
- Negative timeout or score values

## Troubleshooting

### Common Issues

1. **JSON Syntax Errors**
   ```bash
   # Validate JSON syntax
   python -m json.tool configs/my_config.json
   ```

2. **Invalid Parameter Values**
   - Check score ranges (0.0-1.0)
   - Verify timeout is positive
   - Ensure file paths exist

3. **Configuration Not Loading**
   - Verify file path is correct
   - Check file permissions
   - Use absolute paths if needed

### Debug Configuration

```bash
# Run with verbose to see loaded config
python scripts/trna_search.py --input test.fastn --config my_config.json --verbose
```

## Migration from Use Cases

Original use case scripts had hardcoded parameters. Here's how they map to configurations:

| Use Case Parameter | Config Location | Notes |
|-------------------|----------------|-------|
| `strict_mode=False` | `search_parameters.strict_mode` | Now configurable |
| `timeout=300` | `search_parameters.timeout` | Can be adjusted |
| `min_score=0.0` | `scoring.min_score` | IRE search only |
| Hardcoded paths | `paths.*` | Now relative to repo |

## Notes

- Configuration files are optional - scripts have sensible defaults
- Runtime parameters always override config file settings
- Use JSON format for easy parsing and validation
- Keep configurations simple and well-documented
- Test configurations with small data before production use