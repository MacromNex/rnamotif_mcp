#!/usr/bin/env python3
"""
RNA Pseudoknot Motif Search
Searches for RNA pseudoknot secondary structure patterns.
Pseudoknots are complex RNA structures with crossing base pairs.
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

def run_pseudoknot_search(input_file, output_file=None, strict_mode=False, pk_type="pk1", verbose=False):
    """
    Run pseudoknot motif search using rnamotif

    Args:
        input_file (str): Path to input FASTA file
        output_file (str): Path to output file (optional)
        strict_mode (bool): Use strict helix mode
        pk_type (str): Type of pseudoknot descriptor ("pk1" or "pk_j1+2")
        verbose (bool): Print verbose output

    Returns:
        dict: Results containing matches and metadata
    """
    rnamotif_path = get_rnamotif_path()
    efndata_path = get_efndata_path()

    # Set environment variable for energy data
    env = os.environ.copy()
    env['EFNDATA'] = efndata_path

    # Choose descriptor based on pk_type
    script_dir = Path(__file__).parent
    mcp_root = script_dir.parent

    if pk_type == "pk1":
        descr_file = mcp_root / "repo" / "rnamotif" / "test" / "pk1.descr"
        descr_description = "Simple pseudoknot (H-type)"
    elif pk_type == "pk_j1+2":
        descr_file = mcp_root / "repo" / "rnamotif" / "test" / "pk_j1+2.descr"
        descr_description = "Complex pseudoknot with junctions"
    else:
        raise ValueError(f"Unknown pseudoknot type: {pk_type}. Use 'pk1' or 'pk_j1+2'")

    if not os.path.exists(descr_file):
        raise FileNotFoundError(f"Pseudoknot descriptor not found: {descr_file}")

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
            print(f"Pseudoknot type: {pk_type}")

        result = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=300)

        # Parse results
        matches = []
        for line in result.stdout.strip().split('\n'):
            if line.strip() and not line.startswith('#'):
                matches.append(line)

        # Save output if requested
        if output_file:
            with open(output_file, 'w') as f:
                f.write(f"# Pseudoknot Motif Search Results\n")
                f.write(f"# Descriptor type: {pk_type}\n")
                f.write(f"# Description: {descr_description}\n")
                f.write(f"# Strict mode: {strict_mode}\n")
                f.write(result.stdout)

        return {
            'status': 'success' if result.returncode == 0 else 'error',
            'matches': matches,
            'num_matches': len(matches),
            'pk_type': pk_type,
            'stdout': result.stdout,
            'stderr': result.stderr,
            'returncode': result.returncode,
            'input_file': input_file,
            'descriptor': f'Pseudoknot motif ({descr_description})',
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
    parser = argparse.ArgumentParser(description='Search for pseudoknot motifs in RNA sequences')
    parser.add_argument('input', help='Input FASTA file containing RNA sequences')
    parser.add_argument('-o', '--output', help='Output file for results (default: stdout)')
    parser.add_argument('-t', '--type', choices=['pk1', 'pk_j1+2'], default='pk1',
                       help='Pseudoknot type (default: pk1)')
    parser.add_argument('-s', '--strict', action='store_true', help='Use strict helix mode')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')

    args = parser.parse_args()

    # Run the search
    results = run_pseudoknot_search(args.input, args.output, args.strict, args.type, args.verbose)

    if results['status'] == 'success':
        if args.verbose:
            print(f"Search completed successfully!")
            print(f"Found {results['num_matches']} pseudoknot matches")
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