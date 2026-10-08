#!/usr/bin/env python3
"""
Script: pseudoknot_search.py
Description: Search for pseudoknot motifs in RNA sequences using RNAMotif

Original Use Case: examples/use_case_3_pseudoknot_search.py
Dependencies Removed: Inlined path finding and descriptor selection

Usage:
    python scripts/pseudoknot_search.py --input <input_file> --output <output_file>

Example:
    python scripts/pseudoknot_search.py --input examples/data/test_sequences.fastn --output results/pk_results.txt --pk-type pk1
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
    "pk_type": "pk1",  # Default pseudoknot type
    "strict_mode": False,
    "timeout": 300,
    "motif_type": "Pseudoknot",
    "description": "RNA pseudoknot structure with crossing base pairs",
    "available_types": ["pk1", "pk_j1+2"]  # Available pseudoknot descriptors
}

# ==============================================================================
# Helper Functions
# ==============================================================================
def get_descriptor_for_pk_type(pk_type: str) -> str:
    """Get the descriptor file name for pseudoknot type."""
    descriptor_mapping = {
        "pk1": "pk1.descr",
        "pk_j1+2": "pk_j1+2.descr"
    }

    if pk_type not in descriptor_mapping:
        available = list(descriptor_mapping.keys())
        raise ValueError(f"Unknown pseudoknot type: {pk_type}. Available: {available}")

    return descriptor_mapping[pk_type]

# ==============================================================================
# Core Function (main logic extracted from use case)
# ==============================================================================
def run_pseudoknot_search(
    input_file: Union[str, Path],
    output_file: Optional[Union[str, Path]] = None,
    config: Optional[Dict[str, Any]] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Search for pseudoknot motifs in RNA sequences.

    Args:
        input_file: Path to input FASTA file
        output_file: Path to save output (optional)
        config: Configuration dict (uses DEFAULT_CONFIG if not provided)
        **kwargs: Override specific config parameters (pk_type, strict_mode, verbose)

    Returns:
        Dict containing:
            - result: Main computation result
            - output_file: Path to output file (if saved)
            - metadata: Execution metadata

    Example:
        >>> result = run_pseudoknot_search("input.fastn", "output.txt", pk_type="pk1")
        >>> print(result['result']['summary']['total_matches'])
    """
    start_time = time.time()

    # Setup
    input_file = Path(input_file)
    config = {**DEFAULT_CONFIG, **(config or {}), **kwargs}

    if not input_file.exists():
        raise FileNotFoundError(f"Input file not found: {input_file}")

    # Get descriptor for pseudoknot type
    try:
        descriptor = get_descriptor_for_pk_type(config['pk_type'])
    except ValueError as e:
        return {
            'status': 'error',
            'error': str(e),
            'result': None,
            'output_file': None,
            'metadata': generate_execution_metadata('pseudoknot_search', str(input_file), 'invalid_pk_type')
        }

    # Validate input file
    validation = validate_fasta_file(input_file)
    if not validation['valid']:
        return {
            'status': 'error',
            'error': validation['error'],
            'result': None,
            'output_file': None,
            'metadata': generate_execution_metadata('pseudoknot_search', str(input_file), 'validation_failed')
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
            'metadata': generate_execution_metadata('pseudoknot_search', str(input_file), search_result.get('command', ''))
        }

    # Process results
    matches = search_result['matches']
    processed_matches = [extract_sequence_info(line) for line in matches]

    # Generate summary
    summary = format_match_summary(processed_matches, f"{config['motif_type']} ({config['pk_type']})")
    summary.update({
        'pk_type': config['pk_type'],
        'descriptor_used': descriptor
    })

    # Prepare result
    result = {
        'matches': processed_matches,
        'summary': summary,
        'search_details': {
            'descriptor': search_result['descriptor_file'],
            'pk_type': config['pk_type'],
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
            'Pseudoknot Search',
            str(input_file),
            motif_type=f"{config['motif_type']} ({config['pk_type']})",
            descriptor=descriptor,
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
                'pseudoknot_search',
                str(input_file),
                search_result.get('command', ''),
                execution_time
            ),
            'num_matches': len(matches),
            'pk_type': config['pk_type'],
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
    parser.add_argument('--pk-type', '-t', choices=['pk1', 'pk_j1+2'], default='pk1',
                       help='Pseudoknot type (default: pk1)')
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
        'pk_type': args.pk_type,
        'strict_mode': args.strict,
        'verbose': args.verbose
    }

    # Batch mode: process multiple files into --output-dir.
    if args.input_files:
        files = split_input_files(args.input_files)
        if not files:
            print("❌ Error: --input-files is empty")
            return 1
        return run_batch_search(files, run_pseudoknot_search, args.output_dir, config=config, **kwargs)

    if not args.input:
        print("❌ Error: --input/-i is required (or use --input-files)")
        return 1

    # Run
    try:
        result = run_pseudoknot_search(
            input_file=args.input,
            output_file=args.output,
            config=config,
            **kwargs
        )

        if result['status'] == 'success':
            metadata = result['metadata']
            summary = result['result']['summary']
            print(f"✅ Success: Found {metadata['num_matches']} {args.pk_type} pseudoknot motifs")
            print(f"📊 Pseudoknot type: {summary['pk_type']}")
            if result['output_file']:
                print(f"📄 Results saved to: {result['output_file']}")
            else:
                # Print to stdout
                print(f"\n# Pseudoknot Search Results ({args.pk_type}):")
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