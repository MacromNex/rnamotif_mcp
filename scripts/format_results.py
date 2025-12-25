#!/usr/bin/env python3
"""
Script: format_results.py
Description: Format and process RNAMotif search results using rmfmt, rmprune, and rm2ct tools

Original Use Case: examples/use_case_5_format_results.py
Dependencies Removed: Inlined path finding and tool selection

Usage:
    python scripts/format_results.py <tool> <input_file> --output <output_file>

Examples:
    python scripts/format_results.py rmfmt results.txt --format view --output formatted.txt
    python scripts/format_results.py rmprune results.txt --output pruned.txt
    python scripts/format_results.py rm2ct results.txt --output structures.ct
"""

# ==============================================================================
# Minimal Imports (only essential packages)
# ==============================================================================
import argparse
from pathlib import Path
from typing import Union, Optional, Dict, Any, List
import json
import time

# Import from shared library
import sys
sys.path.insert(0, str(Path(__file__).parent))
from lib.rnamotif import run_rnamotif_tool
from lib.io import save_text, format_results_header
from lib.utils import generate_execution_metadata

# ==============================================================================
# Configuration (extracted from use case)
# ==============================================================================
DEFAULT_CONFIG = {
    "timeout": 120,
    "available_tools": ["rmfmt", "rmprune", "rm2ct"],
    "rmfmt": {
        "format": "view",  # Default format type
        "sort_max": 30     # Maximum file size for sorting (MB)
    }
}

# ==============================================================================
# Helper Functions
# ==============================================================================
def get_tool_description(tool: str) -> str:
    """Get description for formatting tool."""
    descriptions = {
        "rmfmt": "Format rnamotif output for viewing with line breaks and alignment",
        "rmprune": "Remove redundant solutions that differ only by 'unzipped' base pairs",
        "rm2ct": "Convert rnamotif output to CT format for structure visualization"
    }
    return descriptions.get(tool, f"RNAMotif tool: {tool}")

def validate_rmfmt_format(format_type: str) -> bool:
    """Validate rmfmt format type."""
    valid_formats = ["view", "align", "both"]
    return format_type in valid_formats

# ==============================================================================
# Core Functions (extracted from use case)
# ==============================================================================
def run_rmfmt(
    input_file: Union[str, Path],
    output_file: Optional[Union[str, Path]] = None,
    format_type: str = "view",
    sort_max: int = 30,
    timeout: int = 120,
    verbose: bool = False
) -> Dict[str, Any]:
    """Run rmfmt to format rnamotif output."""
    if not validate_rmfmt_format(format_type):
        return {
            'status': 'error',
            'error': f'Invalid format type: {format_type}. Valid options: view, align, both'
        }

    # Build arguments for rmfmt
    args = []
    if format_type == "view":
        args.append("-l")
    elif format_type == "align":
        args.append("-a")
    elif format_type == "both":
        args.extend(["-a", "-l"])

    args.extend(["-smax", str(sort_max)])

    result = run_rnamotif_tool(
        tool_name="rmfmt",
        input_file=input_file,
        output_file=output_file,
        args=args,
        timeout=timeout
    )

    if result['status'] == 'success':
        result['format_type'] = format_type
        result['sort_max'] = sort_max

    return result

def run_rmprune(
    input_file: Union[str, Path],
    output_file: Optional[Union[str, Path]] = None,
    timeout: int = 60,
    verbose: bool = False
) -> Dict[str, Any]:
    """Run rmprune to remove redundant solutions."""
    result = run_rnamotif_tool(
        tool_name="rmprune",
        input_file=input_file,
        output_file=output_file,
        timeout=timeout
    )

    # Count matches in output
    if result['status'] == 'success':
        matches = [line for line in result['stdout'].strip().split('\n') if line.strip()]
        result['num_matches'] = len(matches)

    return result

def run_rm2ct(
    input_file: Union[str, Path],
    output_file: Optional[Union[str, Path]] = None,
    timeout: int = 60,
    verbose: bool = False
) -> Dict[str, Any]:
    """Run rm2ct to convert to CT format."""
    return run_rnamotif_tool(
        tool_name="rm2ct",
        input_file=input_file,
        output_file=output_file,
        timeout=timeout
    )

# ==============================================================================
# Main Function (orchestrates tool execution)
# ==============================================================================
def run_format_results(
    tool: str,
    input_file: Union[str, Path],
    output_file: Optional[Union[str, Path]] = None,
    config: Optional[Dict[str, Any]] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Format RNAMotif search results using specified tool.

    Args:
        tool: Tool to run (rmfmt, rmprune, rm2ct)
        input_file: Path to input file (RNAMotif output)
        output_file: Path to save output (optional)
        config: Configuration dict (uses DEFAULT_CONFIG if not provided)
        **kwargs: Tool-specific parameters

    Returns:
        Dict containing:
            - result: Tool execution result
            - output_file: Path to output file (if saved)
            - metadata: Execution metadata

    Example:
        >>> result = run_format_results("rmfmt", "results.txt", "formatted.txt", format="view")
        >>> print(result['metadata']['tool'])
    """
    start_time = time.time()

    # Setup
    input_file = Path(input_file)
    config = {**DEFAULT_CONFIG, **(config or {}), **kwargs}

    if not input_file.exists():
        raise FileNotFoundError(f"Input file not found: {input_file}")

    if tool not in config['available_tools']:
        return {
            'status': 'error',
            'error': f'Unknown tool: {tool}. Available: {config["available_tools"]}',
            'result': None,
            'output_file': None,
            'metadata': generate_execution_metadata('format_results', str(input_file), 'invalid_tool')
        }

    # Run the specified tool
    if tool == 'rmfmt':
        tool_result = run_rmfmt(
            input_file=input_file,
            output_file=output_file,
            format_type=kwargs.get('format_type', config['rmfmt']['format']),
            sort_max=kwargs.get('sort_max', config['rmfmt']['sort_max']),
            timeout=config['timeout'],
            verbose=kwargs.get('verbose', False)
        )
    elif tool == 'rmprune':
        tool_result = run_rmprune(
            input_file=input_file,
            output_file=output_file,
            timeout=config['timeout'],
            verbose=kwargs.get('verbose', False)
        )
    elif tool == 'rm2ct':
        tool_result = run_rm2ct(
            input_file=input_file,
            output_file=output_file,
            timeout=config['timeout'],
            verbose=kwargs.get('verbose', False)
        )

    if tool_result['status'] != 'success':
        return {
            'status': 'error',
            'error': tool_result.get('error', f'Unknown error running {tool}'),
            'result': None,
            'output_file': None,
            'metadata': generate_execution_metadata('format_results', str(input_file), tool_result.get('command', ''))
        }

    execution_time = time.time() - start_time

    return {
        'status': 'success',
        'result': tool_result,
        'output_file': str(output_file) if output_file else None,
        'metadata': {
            **generate_execution_metadata(
                'format_results',
                str(input_file),
                tool_result.get('command', ''),
                execution_time
            ),
            'tool': tool,
            'tool_description': get_tool_description(tool),
            'config': config
        }
    }

# ==============================================================================
# CLI Interface
# ==============================================================================
def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('tool', choices=['rmfmt', 'rmprune', 'rm2ct'],
                       help='Tool to run')
    parser.add_argument('input', help='Input file (RNAMotif output)')
    parser.add_argument('--output', '-o',
                       help='Output file for results (default: stdout)')
    parser.add_argument('--config', '-c',
                       help='Config file (JSON)')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Verbose output')

    # rmfmt specific options
    parser.add_argument('--format', '-f', choices=['view', 'align', 'both'], default='view',
                       help='rmfmt format type (default: view)')
    parser.add_argument('--sort-max', '-s', type=int, default=30,
                       help='rmfmt maximum file size for sorting in MB (default: 30)')

    args = parser.parse_args()

    # Load config if provided
    config = None
    if args.config:
        with open(args.config) as f:
            config = json.load(f)

    # Prepare tool-specific kwargs
    kwargs = {
        'verbose': args.verbose
    }

    if args.tool == 'rmfmt':
        kwargs.update({
            'format_type': args.format,
            'sort_max': args.sort_max
        })

    # Run
    try:
        result = run_format_results(
            tool=args.tool,
            input_file=args.input,
            output_file=args.output,
            config=config,
            **kwargs
        )

        if result['status'] == 'success':
            metadata = result['metadata']
            tool_result = result['result']

            print(f"✅ Success: {metadata['tool_description']}")

            # Tool-specific output information
            if args.tool == 'rmfmt':
                print(f"📊 Format type: {tool_result.get('format_type', 'unknown')}")
            elif args.tool == 'rmprune':
                print(f"📊 Processed matches: {tool_result.get('num_matches', 'unknown')}")

            if result['output_file']:
                print(f"📄 Results saved to: {result['output_file']}")
            else:
                # Print to stdout
                print(f"\n# {args.tool.upper()} Output:")
                print(tool_result['stdout'])
        else:
            print(f"❌ Error: {result['error']}")
            return 1

    except Exception as e:
        print(f"❌ Error: {e}")
        return 1

    return 0

if __name__ == '__main__':
    exit(main())