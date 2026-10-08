#!/usr/bin/env python3
"""
Script: hairpin_search.py
Description: Search for hairpin motifs in RNA sequences using RNAMotif

Original Use Case: examples/use_case_4_hairpin_search.py
Dependencies Removed: Inlined path finding and hairpin type selection

Usage:
    python scripts/hairpin_search.py --input <input_file> --output <output_file>

Example:
    python scripts/hairpin_search.py --input examples/data/test_sequences.fastn --output results/hairpin_results.txt --hairpin-type bulge
"""

# ==============================================================================
# Minimal Imports (only essential packages)
# ==============================================================================
import argparse
from pathlib import Path
from typing import Union, Optional, Dict, Any
import json
import time

# Import from shared library
import sys
sys.path.insert(0, str(Path(__file__).parent))
from lib.rnamotif import run_rnamotif_search
from lib.io import validate_fasta_file, format_results_header, save_text
from lib.utils import extract_sequence_info, format_match_summary, generate_execution_metadata, split_input_files, run_batch_search

# ==============================================================================
# Configuration (extracted from use case)
# ==============================================================================
DEFAULT_CONFIG = {
    "hairpin_type": "bulge",  # Default hairpin type
    "strict_mode": False,
    "timeout": 300,
    "motif_type": "Hairpin",
    "description": "RNA hairpin structure with stem and loop",
    "available_types": ["bulge", "score1", "score2"]  # Available hairpin descriptors
}

# ==============================================================================
# Helper Functions
# ==============================================================================
def get_descriptor_for_hairpin_type(hairpin_type: str) -> str:
    """Get the descriptor file name for hairpin type."""
    descriptor_mapping = {
        "bulge": "bulge.descr",      # Hairpin with bulge loop
        "score1": "score1.descr",   # Scored hairpin variant 1
        "score2": "score2.descr"    # Scored hairpin variant 2
    }

    if hairpin_type not in descriptor_mapping:
        available = list(descriptor_mapping.keys())
        raise ValueError(f"Unknown hairpin type: {hairpin_type}. Available: {available}")

    return descriptor_mapping[hairpin_type]

def get_hairpin_description(hairpin_type: str) -> str:
    """Get description for hairpin type."""
    descriptions = {
        "bulge": "Hairpin with bulge loop",
        "score1": "Scored hairpin structure (variant 1)",
        "score2": "Scored hairpin structure (variant 2)"
    }
    return descriptions.get(hairpin_type, f"Hairpin type: {hairpin_type}")

# ==============================================================================
# Core Function (main logic extracted from use case)
# ==============================================================================
def run_hairpin_search(
    input_file: Union[str, Path],
    output_file: Optional[Union[str, Path]] = None,
    config: Optional[Dict[str, Any]] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Search for hairpin motifs in RNA sequences.

    Args:
        input_file: Path to input FASTA file
        output_file: Path to save output (optional)
        config: Configuration dict (uses DEFAULT_CONFIG if not provided)
        **kwargs: Override specific config parameters (hairpin_type, strict_mode, verbose)

    Returns:
        Dict containing:
            - result: Main computation result
            - output_file: Path to output file (if saved)
            - metadata: Execution metadata

    Example:
        >>> result = run_hairpin_search("input.fastn", "output.txt", hairpin_type="bulge")
        >>> print(result['result']['summary']['total_matches'])
    """
    start_time = time.time()

    # Setup
    input_file = Path(input_file)
    config = {**DEFAULT_CONFIG, **(config or {}), **kwargs}

    if not input_file.exists():
        raise FileNotFoundError(f"Input file not found: {input_file}")

    # Get descriptor for hairpin type
    try:
        descriptor = get_descriptor_for_hairpin_type(config['hairpin_type'])
        hairpin_description = get_hairpin_description(config['hairpin_type'])
    except ValueError as e:
        return {
            'status': 'error',
            'error': str(e),
            'result': None,
            'output_file': None,
            'metadata': generate_execution_metadata('hairpin_search', str(input_file), 'invalid_hairpin_type')
        }

    # Validate input file
    validation = validate_fasta_file(input_file)
    if not validation['valid']:
        return {
            'status': 'error',
            'error': validation['error'],
            'result': None,
            'output_file': None,
            'metadata': generate_execution_metadata('hairpin_search', str(input_file), 'validation_failed')
        }

    # Run RNAMotif search
    search_result = run_rnamotif_search(
        input_file=input_file,
        descriptor=descriptor,
        strict_mode=config['strict_mode'],
        timeout=config['timeout'],
        verbose=kwargs.get('verbose', False)
    )

    if search_result['status'] != 'success':
        return {
            'status': 'error',
            'error': search_result.get('error', 'Unknown search error'),
            'result': None,
            'output_file': None,
            'metadata': generate_execution_metadata('hairpin_search', str(input_file), search_result.get('command', ''))
        }

    # Process results
    matches = search_result['matches']
    processed_matches = [extract_sequence_info(line) for line in matches]

    # Generate summary
    summary = format_match_summary(processed_matches, f"{config['motif_type']} ({config['hairpin_type']})")
    summary.update({
        'hairpin_type': config['hairpin_type'],
        'descriptor_used': descriptor,
        'hairpin_description': hairpin_description
    })

    # Prepare result
    result = {
        'matches': processed_matches,
        'summary': summary,
        'search_details': {
            'descriptor': search_result['descriptor_file'],
            'hairpin_type': config['hairpin_type'],
            'hairpin_description': hairpin_description,
            'strict_mode': config['strict_mode'],
            'input_validation': validation
        }
    }

    # Save output if requested
    output_path = None
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Create formatted output
        header = format_results_header(
            'Hairpin Search',
            str(input_file),
            motif_type=f"{config['motif_type']} ({config['hairpin_type']})",
            descriptor=descriptor,
            hairpin_description=hairpin_description,
            num_matches=len(matches)
        )

        output_content = header + search_result['stdout']
        save_text(output_content, output_path)

    execution_time = time.time() - start_time

    return {
        'status': 'success',
        'result': result,
        'output_file': str(output_path) if output_path else None,
        'metadata': {
            **generate_execution_metadata(
                'hairpin_search',
                str(input_file),
                search_result.get('command', ''),
                execution_time
            ),
            'num_matches': len(matches),
            'hairpin_type': config['hairpin_type'],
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
    parser.add_argument('--input', '-i',
                       help='Input FASTA file containing RNA sequences')
    parser.add_argument('--input-files',
                       help='Comma-separated list of FASTA files for batch mode')
    parser.add_argument('--output-dir',
                       help='Output directory for batch mode results')
    parser.add_argument('--output', '-o',
                       help='Output file for results (default: stdout)')
    parser.add_argument('--config', '-c',
                       help='Config file (JSON)')
    parser.add_argument('--hairpin-type', '-t', choices=['bulge', 'score1', 'score2'], default='bulge',
                       help='Hairpin type (default: bulge)')
    parser.add_argument('--strict', '-s', action='store_true',
                       help='Use strict helix mode')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Verbose output')

    args = parser.parse_args()

    # Load config if provided
    config = None
    if args.config:
        with open(args.config) as f:
            config = json.load(f)

    # Override config with CLI args
    kwargs = {
        'hairpin_type': args.hairpin_type,
        'strict_mode': args.strict,
        'verbose': args.verbose
    }

    # Batch mode: process multiple files into --output-dir.
    if args.input_files:
        files = split_input_files(args.input_files)
        if not files:
            print("❌ Error: --input-files is empty")
            return 1
        return run_batch_search(files, run_hairpin_search, args.output_dir, config=config, **kwargs)

    if not args.input:
        print("❌ Error: --input/-i is required (or use --input-files)")
        return 1

    # Run
    try:
        result = run_hairpin_search(
            input_file=args.input,
            output_file=args.output,
            config=config,
            **kwargs
        )

        if result['status'] == 'success':
            metadata = result['metadata']
            summary = result['result']['summary']
            print(f"✅ Success: Found {metadata['num_matches']} {args.hairpin_type} hairpin motifs")
            print(f"📊 Hairpin type: {summary['hairpin_type']} - {summary.get('hairpin_description', '')}")
            if result['output_file']:
                print(f"📄 Results saved to: {result['output_file']}")
            else:
                # Print to stdout
                print(f"\n# Hairpin Search Results ({args.hairpin_type}):")
                for match in result['result']['matches']:
                    print(match['raw_line'])
        else:
            print(f"❌ Error: {result['error']}")
            return 1

    except Exception as e:
        print(f"❌ Error: {e}")
        return 1

    return 0

if __name__ == '__main__':
    exit(main())