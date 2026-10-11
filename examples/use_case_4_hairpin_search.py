#!/usr/bin/env python3
"""
RNA Hairpin Motif Search
Searches for various types of hairpin secondary structure patterns.
Includes bulge hairpins, scored hairpins, and variable-length hairpins.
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

def run_hairpin_search(input_file, output_file=None, hairpin_type="bulge",
                      strict_mode=False, verbose=False):
    """
    Run hairpin motif search using rnamotif

    Args:
        input_file (str): Path to input FASTA file
        output_file (str): Path to output file (optional)
        hairpin_type (str): Type of hairpin ("bulge", "score1", "score2")
        strict_mode (bool): Use strict helix mode
        verbose (bool): Print verbose output

    Returns:
        dict: Results containing matches and metadata
    """
    rnamotif_path = get_rnamotif_path()
    efndata_path = get_efndata_path()

    # Set environment variable for energy data
    env = os.environ.copy()
    env['EFNDATA'] = efndata_path

    # Choose descriptor based on hairpin_type
    script_dir = Path(__file__).parent
    mcp_root = script_dir.parent

    if hairpin_type == "bulge":
        descr_file = mcp_root / "repo" / "rnamotif" / "test" / "bulge.descr"
        descr_description = "Hairpin with bulge loops"
    elif hairpin_type == "score1":
        descr_file = mcp_root / "repo" / "rnamotif" / "test" / "score.1.descr"
        descr_description = "Scored hairpin with GC content evaluation"
    elif hairpin_type == "score2":
        descr_file = mcp_root / "repo" / "rnamotif" / "test" / "score.2.descr"
        descr_description = "Scored hairpin rejecting consecutive mismatches"
    else:
        raise ValueError(f"Unknown hairpin type: {hairpin_type}. Use 'bulge', 'score1', or 'score2'")

    if not os.path.exists(descr_file):
        raise FileNotFoundError(f"Hairpin descriptor not found: {descr_file}")

    if not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file not found: {input_file}")

    # Build command
    cmd = [rnamotif_path, "-descr", str(descr_file)]

    if strict_mode:
        cmd.append("-sh")

    # NB: rnamotif's -v means "print version information" and skips the
    # search entirely, so it must never be used for verbosity.

    cmd.append(input_file)

    try:
        if verbose:
            print(f"Running command: {' '.join(cmd)}")
            print(f"Environment EFNDATA: {env.get('EFNDATA', 'Not set')}")
            print(f"Hairpin type: {hairpin_type}")

        result = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=300)

        # Parse results
        matches = []
        scored_matches = []
        for line in result.stdout.strip().split('\n'):
            if line.strip() and not line.startswith('#'):
                matches.append(line)
                # Try to parse score if it's a scored hairpin
                if hairpin_type in ["score1", "score2"]:
                    try:
                        parts = line.split()
                        if len(parts) >= 2:
                            score = float(parts[1])
                            scored_matches.append({
                                'line': line,
                                'score': score,
                                'sequence_id': parts[0] if len(parts) > 0 else 'unknown'
                            })
                    except (ValueError, IndexError):
                        scored_matches.append({
                            'line': line,
                            'score': None,
                            'sequence_id': 'unknown'
                        })

        # Save output if requested
        if output_file:
            with open(output_file, 'w') as f:
                f.write(f"# Hairpin Motif Search Results\n")
                f.write(f"# Descriptor type: {hairpin_type}\n")
                f.write(f"# Description: {descr_description}\n")
                f.write(f"# Strict mode: {strict_mode}\n")
                if hairpin_type in ["score1", "score2"]:
                    f.write("# Format includes scores in second column\n")
                f.write(result.stdout)

        return {
            'status': 'success' if result.returncode == 0 else 'error',
            'matches': matches,
            'scored_matches': scored_matches if hairpin_type in ["score1", "score2"] else None,
            'num_matches': len(matches),
            'num_scored_matches': len(scored_matches) if hairpin_type in ["score1", "score2"] else None,
            'hairpin_type': hairpin_type,
            'stdout': result.stdout,
            'stderr': result.stderr,
            'returncode': result.returncode,
            'input_file': input_file,
            'descriptor': f'Hairpin motif ({descr_description})',
            'strict_mode': strict_mode
        }

    except subprocess.TimeoutExpired:
        return {
            'status': 'error',
            'error': 'Search timed out after 300 seconds',
            'matches': [],
            'num_matches': 0
        }
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e),
            'matches': [],
            'num_matches': 0
        }

def main():
    parser = argparse.ArgumentParser(description='Search for hairpin motifs in RNA sequences')
    parser.add_argument('input', help='Input FASTA file containing RNA sequences')
    parser.add_argument('-o', '--output', help='Output file for results (default: stdout)')
    parser.add_argument('-t', '--type', choices=['bulge', 'score1', 'score2'], default='bulge',
                       help='Hairpin type (default: bulge)')
    parser.add_argument('-s', '--strict', action='store_true', help='Use strict helix mode')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')

    args = parser.parse_args()

    # Run the search
    results = run_hairpin_search(args.input, args.output, args.type, args.strict, args.verbose)

    if results['status'] == 'success':
        if args.verbose:
            print(f"Search completed successfully!")
            print(f"Found {results['num_matches']} hairpin matches")
            if results['num_scored_matches'] is not None:
                print(f"Found {results['num_scored_matches']} scored matches")
            print(f"Descriptor: {results['descriptor']}")

        if not args.output:
            print(results['stdout'])
    else:
        print(f"Error: {results.get('error', 'Unknown error')}", file=sys.stderr)
        if results.get('stderr'):
            print(results['stderr'], file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()