#!/usr/bin/env python3
"""
RNA Motif Results Formatting and Processing
Uses rmfmt, rmprune, and rm2ct to format and process rnamotif search results.
Demonstrates the complete RNA motif search pipeline.
"""
import os
import sys
import subprocess
import argparse
import tempfile
from pathlib import Path

def get_tool_path(tool_name):
    """Get the path to a specific rnamotif tool executable"""
    script_dir = Path(__file__).parent
    mcp_root = script_dir.parent
    tool_path = mcp_root / "repo" / "rnamotif" / "src" / tool_name
    return str(tool_path)

def run_rmprune(input_file, output_file=None, verbose=False):
    """
    Run rmprune to remove redundant solutions that differ only by 'unzipped' base pairs

    Args:
        input_file (str): Path to rnamotif output file or stdin
        output_file (str): Path to output file (optional)
        verbose (bool): Print verbose output

    Returns:
        dict: Results containing processed matches
    """
    rmprune_path = get_tool_path("rmprune")

    if input_file != "-" and not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file not found: {input_file}")

    cmd = [rmprune_path]

    if input_file != "-":
        cmd.append(input_file)

    try:
        if verbose:
            print(f"Running rmprune: {' '.join(cmd)}")

        if input_file == "-":
            result = subprocess.run(cmd, input=sys.stdin.read(), capture_output=True, text=True, timeout=60)
        else:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

        # Save output if requested
        if output_file:
            with open(output_file, 'w') as f:
                f.write(result.stdout)

        # Count matches
        matches = [line for line in result.stdout.strip().split('\n') if line.strip()]

        return {
            'status': 'success' if result.returncode == 0 else 'error',
            'stdout': result.stdout,
            'stderr': result.stderr,
            'num_matches': len(matches),
            'returncode': result.returncode
        }

    except subprocess.TimeoutExpired:
        return {'status': 'error', 'error': 'rmprune timed out'}
    except Exception as e:
        return {'status': 'error', 'error': str(e)}

def run_rmfmt(input_file, output_file=None, format_type="view", sort_max_size=30, verbose=False):
    """
    Run rmfmt to format rnamotif output

    Args:
        input_file (str): Path to rnamotif output file or stdin
        output_file (str): Path to output file (optional)
        format_type (str): Format type ("view" for -l, "align" for -a, "both" for -a -l)
        sort_max_size (int): Maximum file size for sorting (MB)
        verbose (bool): Print verbose output

    Returns:
        dict: Results containing formatted output
    """
    rmfmt_path = get_tool_path("rmfmt")

    if input_file != "-" and not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file not found: {input_file}")

    cmd = [rmfmt_path]

    # Add format options
    if format_type == "view":
        cmd.append("-l")
    elif format_type == "align":
        cmd.append("-a")
    elif format_type == "both":
        cmd.extend(["-a", "-l"])

    # Set sort limit
    cmd.extend(["-smax", str(sort_max_size)])

    if input_file != "-":
        cmd.append(input_file)

    try:
        if verbose:
            print(f"Running rmfmt: {' '.join(cmd)}")

        if input_file == "-":
            result = subprocess.run(cmd, input=sys.stdin.read(), capture_output=True, text=True, timeout=120)
        else:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

        # Save output if requested
        if output_file:
            with open(output_file, 'w') as f:
                f.write(result.stdout)

        return {
            'status': 'success' if result.returncode == 0 else 'error',
            'stdout': result.stdout,
            'stderr': result.stderr,
            'returncode': result.returncode,
            'format_type': format_type
        }

    except subprocess.TimeoutExpired:
        return {'status': 'error', 'error': 'rmfmt timed out'}
    except Exception as e:
        return {'status': 'error', 'error': str(e)}

def run_rm2ct(input_file, output_file=None, verbose=False):
    """
    Run rm2ct to convert rnamotif output to CT format for structure visualization

    Args:
        input_file (str): Path to rnamotif output file or stdin
        output_file (str): Path to output file (optional)
        verbose (bool): Print verbose output

    Returns:
        dict: Results containing CT format output
    """
    rm2ct_path = get_tool_path("rm2ct")

    if input_file != "-" and not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file not found: {input_file}")

    cmd = [rm2ct_path]

    if input_file != "-":
        cmd.append(input_file)

    try:
        if verbose:
            print(f"Running rm2ct: {' '.join(cmd)}")

        if input_file == "-":
            result = subprocess.run(cmd, input=sys.stdin.read(), capture_output=True, text=True, timeout=60)
        else:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

        # Save output if requested
        if output_file:
            with open(output_file, 'w') as f:
                f.write(result.stdout)

        return {
            'status': 'success' if result.returncode == 0 else 'error',
            'stdout': result.stdout,
            'stderr': result.stderr,
            'returncode': result.returncode
        }

    except subprocess.TimeoutExpired:
        return {'status': 'error', 'error': 'rm2ct timed out'}
    except Exception as e:
        return {'status': 'error', 'error': str(e)}

def main():
    parser = argparse.ArgumentParser(description='Format and process rnamotif search results')
    parser.add_argument('tool', choices=['rmprune', 'rmfmt', 'rm2ct'],
                       help='Tool to run')
    parser.add_argument('input', nargs='?', default='-',
                       help='Input file (rnamotif output) or - for stdin')
    parser.add_argument('-o', '--output', help='Output file (default: stdout)')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')

    # rmfmt specific options
    parser.add_argument('-f', '--format', choices=['view', 'align', 'both'], default='view',
                       help='rmfmt format type (default: view)')
    parser.add_argument('-s', '--sort-max', type=int, default=30,
                       help='rmfmt maximum file size for sorting in MB (default: 30)')

    args = parser.parse_args()

    # Run the specified tool
    if args.tool == 'rmprune':
        results = run_rmprune(args.input, args.output, args.verbose)
        if results['status'] == 'success':
            if args.verbose:
                print(f"rmprune completed successfully! Processed {results['num_matches']} matches")
            if not args.output:
                print(results['stdout'])
        else:
            print(f"Error running rmprune: {results.get('error', 'Unknown error')}", file=sys.stderr)
            sys.exit(1)

    elif args.tool == 'rmfmt':
        results = run_rmfmt(args.input, args.output, args.format, args.sort_max, args.verbose)
        if results['status'] == 'success':
            if args.verbose:
                print(f"rmfmt completed successfully! Format: {results['format_type']}")
            if not args.output:
                print(results['stdout'])
        else:
            print(f"Error running rmfmt: {results.get('error', 'Unknown error')}", file=sys.stderr)
            sys.exit(1)

    elif args.tool == 'rm2ct':
        results = run_rm2ct(args.input, args.output, args.verbose)
        if results['status'] == 'success':
            if args.verbose:
                print("rm2ct completed successfully! Generated CT format output")
            if not args.output:
                print(results['stdout'])
        else:
            print(f"Error running rm2ct: {results.get('error', 'Unknown error')}", file=sys.stderr)
            sys.exit(1)

if __name__ == '__main__':
    main()