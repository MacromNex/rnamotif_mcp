#!/usr/bin/env python3
"""
Script: ire_search.py
Description: Search for Iron Response Element (IRE) motifs in RNA sequences using RNAMotif

Original Use Case: examples/use_case_2_ire_search.py
Dependencies Removed: Inlined path finding and scoring logic

Usage:
    python scripts/ire_search.py --input <input_file> --output <output_file>

Example:
    python scripts/ire_search.py --input examples/data/ecoli_test.fastn --output results/ire_results.txt --min-score 0.5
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
from lib.utils import parse_scored_matches, filter_matches_by_criteria, format_match_summary, generate_execution_metadata, validate_score_range, split_input_files, run_batch_search

# ==============================================================================
# Configuration (extracted from use case)
# ==============================================================================
DEFAULT_CONFIG = {
    "descriptor": "ire.descr",  # IRE descriptor file
    "min_score": 0.0,
    "max_results": None,
    "timeout": 300,
    "motif_type": "IRE",
    "description": "Iron Response Element stem-loop structure"
}

# ==============================================================================
# Core Function (main logic extracted from use case)
# ==============================================================================
def run_ire_search(
    input_file: Union[str, Path],
    output_file: Optional[Union[str, Path]] = None,
    config: Optional[Dict[str, Any]] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Search for Iron Response Element (IRE) motifs in RNA sequences with scoring.

    Args:
        input_file: Path to input FASTA file
        output_file: Path to save output (optional)
        config: Configuration dict (uses DEFAULT_CONFIG if not provided)
        **kwargs: Override specific config parameters (min_score, max_results, verbose)

    Returns:
        Dict containing:
            - result: Main computation result with scored matches
            - output_file: Path to output file (if saved)
            - metadata: Execution metadata

    Example:
        >>> result = run_ire_search("input.fastn", "output.txt", min_score=0.5)
        >>> print(result['result']['summary']['scored_matches'])
    """
    start_time = time.time()

    # Setup
    input_file = Path(input_file)
    config = {**DEFAULT_CONFIG, **(config or {}), **kwargs}

    if not input_file.exists():
        raise FileNotFoundError(f"Input file not found: {input_file}")

    # Validate score range
    min_score = config['min_score']
    if not validate_score_range(min_score, 0.0, 1.0):
        return {
            'status': 'error',
            'error': f'Minimum score must be between 0.0 and 1.0, got: {min_score}',
            'result': None,
            'output_file': None,
            'metadata': generate_execution_metadata('ire_search', str(input_file), 'validation_failed')
        }

    # Validate input file
    validation = validate_fasta_file(input_file)
    if not validation['valid']:
        return {
            'status': 'error',
            'error': validation['error'],
            'result': None,
            'output_file': None,
            'metadata': generate_execution_metadata('ire_search', str(input_file), 'validation_failed')
        }

    # Run RNAMotif search
    search_result = run_rnamotif_search(
        input_file=input_file,
        descriptor=config['descriptor'],
        timeout=config['timeout'],
        verbose=kwargs.get('verbose', False)
    )

    if search_result['status'] != 'success':
        return {
            'status': 'error',
            'error': search_result.get('error', 'Unknown search error'),
            'result': None,
            'output_file': None,
            'metadata': generate_execution_metadata('ire_search', str(input_file), search_result.get('command', ''))
        }

    # Process and score results
    raw_output = search_result['stdout']
    scored_matches = parse_scored_matches(raw_output, min_score)

    # Apply additional filtering
    filtered_matches = filter_matches_by_criteria(
        scored_matches,
        min_score=config['min_score'],
        max_results=config['max_results']
    )

    # Generate summary
    summary = format_match_summary(filtered_matches, config['motif_type'])
    summary.update({
        'min_score_threshold': config['min_score'],
        'total_raw_matches': len(search_result['matches']),
        'filtered_matches': len(filtered_matches)
    })

    # Prepare result
    result = {
        'matches': filtered_matches,
        'summary': summary,
        'search_details': {
            'descriptor': search_result['descriptor_file'],
            'min_score': config['min_score'],
            'input_validation': validation
        }
    }

    # Save output if requested
    output_path = None
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Create formatted output with header
        header = format_results_header(
            'IRE Search',
            str(input_file),
            motif_type=config['motif_type'],
            descriptor=config['descriptor'],
            min_score=config['min_score'],
            scored_matches=len(filtered_matches)
        )

        # Add the filtered matches
        content_lines = [header]
        content_lines.append("# Format: score sequence_info structure\n")

        for match in filtered_matches:
            content_lines.append(match['line'] + '\n')

        save_text(''.join(content_lines), output_path)

    execution_time = time.time() - start_time

    return {
        'status': 'success',
        'result': result,
        'output_file': str(output_path) if output_path else None,
        'metadata': {
            **generate_execution_metadata(
                'ire_search',
                str(input_file),
                search_result.get('command', ''),
                execution_time
            ),
            'num_matches': len(search_result['matches']),
            'scored_matches': len(filtered_matches),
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
    parser.add_argument('--descriptor', '-d', default='ire.descr',
                       help='Descriptor file name (default: ire.descr)')
    parser.add_argument('--min-score', '-s', type=float, default=0.0,
                       help='Minimum score threshold (0.0-1.0, default: 0.0)')
    parser.add_argument('--max-results', '-m', type=int,
                       help='Maximum number of results to return')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Verbose output')

    args = parser.parse_args()

    # Validate arguments
    if not 0.0 <= args.min_score <= 1.0:
        print("❌ Error: Minimum score must be between 0.0 and 1.0")
        return 1

    # Load config if provided
    config = None
    if args.config:
        with open(args.config) as f:
            config = json.load(f)

    # Override config with CLI args
    kwargs = {
        'descriptor': args.descriptor,
        'min_score': args.min_score,
        'max_results': args.max_results,
        'verbose': args.verbose
    }

    # Batch mode: process multiple files into --output-dir.
    if args.input_files:
        files = split_input_files(args.input_files)
        if not files:
            print("❌ Error: --input-files is empty")
            return 1
        return run_batch_search(files, run_ire_search, args.output_dir, config=config, **kwargs)

    if not args.input:
        print("❌ Error: --input/-i is required (or use --input-files)")
        return 1

    # Run
    try:
        result = run_ire_search(
            input_file=args.input,
            output_file=args.output,
            config=config,
            **kwargs
        )

        if result['status'] == 'success':
            metadata = result['metadata']
            summary = result['result']['summary']
            print(f"✅ Success: Found {summary['total_raw_matches']} total matches")
            print(f"📊 Scored matches above {args.min_score}: {summary['scored_matches']}")
            if summary.get('score_range'):
                score_range = summary['score_range']
                print(f"📈 Score range: {score_range['min']:.3f} - {score_range['max']:.3f}")

            if result['output_file']:
                print(f"📄 Results saved to: {result['output_file']}")
            else:
                # Print to stdout
                print("\n# IRE Search Results (scored matches):")
                for match in result['result']['matches']:
                    score_info = f" (score: {match['score']:.3f})" if match['score'] is not None else ""
                    print(f"{match['line']}{score_info}")
        else:
            print(f"❌ Error: {result['error']}")
            return 1

    except Exception as e:
        print(f"❌ Error: {e}")
        return 1

    return 0

if __name__ == '__main__':
    exit(main())