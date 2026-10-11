#!/usr/bin/env python3
"""
Iron Response Element (IRE) Motif Search
Searches for Iron Response Element secondary structure patterns with scoring.
IRE is a stem-loop structure found in mRNAs that encode proteins involved in iron metabolism.
"""
import os
import sys
import subprocess
import argparse
import tempfile
from pathlib import Path

def get_rnamotif_path():
    """Get the path to the rnamotif executable"""
    script_dir = Path(__file__).parent
    mcp_root = script_dir.parent
    rnamotif_path = mcp_root / "repo" / "rnamotif" / "src" / "rnamotif"
    return str(rnamotif_path)

def get_efndata_path():
    """Get the path to the energy data directory"""
    script_dir = Path(__file__).parent
    mcp_root = script_dir.parent
    efndata_path = mcp_root / "repo" / "rnamotif" / "efndata"
    return str(efndata_path)

def run_ire_search(input_file, output_file=None, min_score=0.0, verbose=False):
    """
    Run Iron Response Element (IRE) motif search using rnamotif with scoring

    Args:
        input_file (str): Path to input FASTA file
        output_file (str): Path to output file (optional)
        min_score (float): Minimum score threshold (0.0-1.0)
        verbose (bool): Print verbose output

    Returns:
        dict: Results containing matches and metadata
    """
    rnamotif_path = get_rnamotif_path()
    efndata_path = get_efndata_path()

    # Set environment variable for energy data
    env = os.environ.copy()
    env['EFNDATA'] = efndata_path

    # Use the IRE descriptor from test directory
    script_dir = Path(__file__).parent
    mcp_root = script_dir.parent
    descr_file = mcp_root / "repo" / "rnamotif" / "test" / "ire.descr"

    if not os.path.exists(descr_file):
        raise FileNotFoundError(f"IRE descriptor not found: {descr_file}")

    if not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file not found: {input_file}")

    # Build command
    cmd = [rnamotif_path, "-descr", str(descr_file)]

    # NB: rnamotif's -v means "print version information" and skips the
    # search entirely, so it must never be used for verbosity.

    cmd.append(input_file)

    try:
        if verbose:
            print(f"Running command: {' '.join(cmd)}")
            print(f"Environment EFNDATA: {env.get('EFNDATA', 'Not set')}")
            print(f"Minimum score threshold: {min_score}")

        result = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=300)

        # Parse results and filter by score
        matches = []
        scored_matches = []
        for line in result.stdout.strip().split('\n'):
            if line.strip() and not line.startswith('#'):
                matches.append(line)
                # Try to parse score from line (IRE descriptor includes scoring)
                try:
                    parts = line.split()
                    if len(parts) >= 2:
                        score = float(parts[1])  # Second column typically contains score
                        if score >= min_score:
                            scored_matches.append({
                                'line': line,
                                'score': score,
                                'sequence_id': parts[0] if len(parts) > 0 else 'unknown'
                            })
                except (ValueError, IndexError):
                    # If we can't parse score, include it anyway
                    scored_matches.append({
                        'line': line,
                        'score': None,
                        'sequence_id': 'unknown'
                    })

        # Save output if requested
        if output_file:
            with open(output_file, 'w') as f:
                f.write("# IRE Motif Search Results\n")
                f.write(f"# Minimum score threshold: {min_score}\n")
                f.write("# Format: score sequence_info structure\n")
                for match in scored_matches:
                    f.write(match['line'] + '\n')

        return {
            'status': 'success' if result.returncode == 0 else 'error',
            'matches': matches,
            'scored_matches': scored_matches,
            'num_matches': len(matches),
            'num_scored_matches': len(scored_matches),
            'min_score': min_score,
            'stdout': result.stdout,
            'stderr': result.stderr,
            'returncode': result.returncode,
            'input_file': input_file,
            'descriptor': 'IRE (Iron Response Element) motif with scoring',
        }

    except subprocess.TimeoutExpired:
        return {
            'status': 'error',
            'error': 'Search timed out after 300 seconds',
            'matches': [],
            'scored_matches': [],
            'num_matches': 0,
            'num_scored_matches': 0
        }
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e),
            'matches': [],
            'scored_matches': [],
            'num_matches': 0,
            'num_scored_matches': 0
        }

def main():
    parser = argparse.ArgumentParser(description='Search for Iron Response Element (IRE) motifs in RNA sequences')
    parser.add_argument('input', help='Input FASTA file containing RNA sequences')
    parser.add_argument('-o', '--output', help='Output file for results (default: stdout)')
    parser.add_argument('-s', '--min-score', type=float, default=0.0,
                       help='Minimum score threshold (0.0-1.0, default: 0.0)')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')

    args = parser.parse_args()

    # Validate score range
    if not 0.0 <= args.min_score <= 1.0:
        print("Error: Minimum score must be between 0.0 and 1.0", file=sys.stderr)
        sys.exit(1)

    # Run the search
    results = run_ire_search(args.input, args.output, args.min_score, args.verbose)

    if results['status'] == 'success':
        if args.verbose:
            print(f"Search completed successfully!")
            print(f"Found {results['num_matches']} total matches")
            print(f"Found {results['num_scored_matches']} matches above score threshold {args.min_score}")
            print(f"Descriptor: {results['descriptor']}")

        if not args.output:
            # Print scored matches to stdout
            for match in results['scored_matches']:
                print(match['line'])
    else:
        print(f"Error: {results.get('error', 'Unknown error')}", file=sys.stderr)
        if results.get('stderr'):
            print(results['stderr'], file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()