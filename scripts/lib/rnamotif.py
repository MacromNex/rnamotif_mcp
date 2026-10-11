"""Core RNAMotif functionality for MCP scripts.

This module contains the core functions for running RNAMotif tools,
extracted and simplified from the use case scripts.
"""
import os
import subprocess
from pathlib import Path
from typing import Union, Optional, Dict, Any, List


class RNAMotifPaths:
    """Manages paths to RNAMotif tools and data."""

    def __init__(self, mcp_root: Optional[Union[str, Path]] = None):
        if mcp_root is None:
            # Auto-detect from script location
            self.mcp_root = Path(__file__).parent.parent.parent
        else:
            self.mcp_root = Path(mcp_root)

        self.repo_path = self.mcp_root / "repo" / "rnamotif"
        self.src_path = self.repo_path / "src"
        self.efndata_path = self.repo_path / "efndata"
        self.descriptors_path = self.repo_path / "test"

    def get_tool_path(self, tool_name: str) -> str:
        """Get path to a specific RNAMotif tool."""
        return str(self.src_path / tool_name)

    def get_descriptor_path(self, descriptor_name: str) -> str:
        """Get path to a descriptor file.

        Searches in multiple locations:
        1. test/ directory
        2. Ecoli.trna.example/ directory
        3. descr/ directory
        """
        # Common search paths for descriptors
        search_paths = [
            self.descriptors_path / descriptor_name,
            self.repo_path / "Ecoli.trna.example" / descriptor_name,
            self.repo_path / "descr" / descriptor_name
        ]

        for path in search_paths:
            if path.exists():
                return str(path)

        # If not found, return the default path for better error messages
        return str(self.descriptors_path / descriptor_name)

    def get_environment(self) -> Dict[str, str]:
        """Get environment variables needed for RNAMotif."""
        env = os.environ.copy()
        env['EFNDATA'] = str(self.efndata_path)
        return env

    def validate_paths(self) -> Dict[str, bool]:
        """Validate that all required paths exist."""
        return {
            'mcp_root': self.mcp_root.exists(),
            'repo_path': self.repo_path.exists(),
            'src_path': self.src_path.exists(),
            'efndata_path': self.efndata_path.exists(),
            'descriptors_path': self.descriptors_path.exists(),
            'rnamotif_executable': (self.src_path / "rnamotif").exists()
        }


def run_rnamotif_search(
    input_file: Union[str, Path],
    descriptor: Union[str, Path],
    output_file: Optional[Union[str, Path]] = None,
    strict_mode: bool = False,
    verbose: bool = False,
    timeout: int = 300,
    mcp_root: Optional[Union[str, Path]] = None
) -> Dict[str, Any]:
    """Run RNAMotif search with specified descriptor.

    Args:
        input_file: Path to input FASTA file
        descriptor: Path to descriptor file or name in test directory
        output_file: Path to save output (optional)
        strict_mode: Use strict helix mode
        verbose: Enable verbose output
        timeout: Command timeout in seconds
        mcp_root: Path to MCP root directory

    Returns:
        Dict containing search results and metadata
    """
    paths = RNAMotifPaths(mcp_root)

    # Validate paths
    path_status = paths.validate_paths()
    if not all(path_status.values()):
        missing = [k for k, v in path_status.items() if not v]
        return {
            'status': 'error',
            'error': f'Missing required paths: {missing}',
            'matches': [],
            'num_matches': 0
        }

    # Handle descriptor path
    descriptor_path = Path(descriptor)
    if not descriptor_path.is_absolute():
        # Use the enhanced descriptor search
        descriptor_path = Path(paths.get_descriptor_path(descriptor))

    if not descriptor_path.exists():
        return {
            'status': 'error',
            'error': f'Descriptor file not found: {descriptor_path}',
            'matches': [],
            'num_matches': 0
        }

    # Validate input file
    input_path = Path(input_file)
    if not input_path.exists():
        return {
            'status': 'error',
            'error': f'Input file not found: {input_path}',
            'matches': [],
            'num_matches': 0
        }

    # Build command
    cmd = [paths.get_tool_path("rnamotif"), "-descr", str(descriptor_path)]

    if strict_mode:
        cmd.append("-sh")

    # NB: rnamotif's -v means "print version information" and skips the
    # search entirely, so it must never be used for verbosity.

    cmd.append(str(input_path))

    try:
        if verbose:
            print(f"Running command: {' '.join(cmd)}")
            print(f"Environment EFNDATA: {paths.efndata_path}")

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            env=paths.get_environment(),
            timeout=timeout
        )

        # Parse matches
        matches = []
        for line in result.stdout.strip().split('\n'):
            if line.strip() and not line.startswith('#'):
                matches.append(line.strip())

        # Save output if requested
        if output_file:
            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w') as f:
                f.write(result.stdout)

        return {
            'status': 'success' if result.returncode == 0 else 'error',
            'matches': matches,
            'num_matches': len(matches),
            'stdout': result.stdout,
            'stderr': result.stderr,
            'returncode': result.returncode,
            'input_file': str(input_path),
            'descriptor_file': str(descriptor_path),
            'strict_mode': strict_mode,
            'command': ' '.join(cmd)
        }

    except subprocess.TimeoutExpired:
        return {
            'status': 'error',
            'error': f'Search timed out after {timeout} seconds',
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


def run_rnamotif_tool(
    tool_name: str,
    input_file: Union[str, Path],
    output_file: Optional[Union[str, Path]] = None,
    args: Optional[List[str]] = None,
    timeout: int = 120,
    mcp_root: Optional[Union[str, Path]] = None
) -> Dict[str, Any]:
    """Run any RNAMotif tool (rmfmt, rmprune, rm2ct, etc.).

    Args:
        tool_name: Name of the tool (rmfmt, rmprune, rm2ct)
        input_file: Path to input file or "-" for stdin
        output_file: Path to save output (optional)
        args: Additional command line arguments
        timeout: Command timeout in seconds
        mcp_root: Path to MCP root directory

    Returns:
        Dict containing tool results
    """
    paths = RNAMotifPaths(mcp_root)

    # Validate paths
    path_status = paths.validate_paths()
    if not all(path_status.values()):
        missing = [k for k, v in path_status.items() if not v]
        return {
            'status': 'error',
            'error': f'Missing required paths: {missing}'
        }

    tool_path = paths.get_tool_path(tool_name)
    if not Path(tool_path).exists():
        return {
            'status': 'error',
            'error': f'Tool not found: {tool_path}'
        }

    # Validate input file (unless stdin)
    if input_file != "-" and not Path(input_file).exists():
        return {
            'status': 'error',
            'error': f'Input file not found: {input_file}'
        }

    # Build command
    cmd = [tool_path]
    if args:
        cmd.extend(args)

    if input_file != "-":
        cmd.append(str(input_file))

    try:
        if input_file == "-":
            # For stdin input (not commonly used in MCP context)
            result = subprocess.run(
                cmd,
                input="",  # Empty input for now
                capture_output=True,
                text=True,
                timeout=timeout
            )
        else:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout
            )

        # Save output if requested
        if output_file:
            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w') as f:
                f.write(result.stdout)

        return {
            'status': 'success' if result.returncode == 0 else 'error',
            'stdout': result.stdout,
            'stderr': result.stderr,
            'returncode': result.returncode,
            'tool': tool_name,
            'command': ' '.join(cmd)
        }

    except subprocess.TimeoutExpired:
        return {
            'status': 'error',
            'error': f'{tool_name} timed out after {timeout} seconds'
        }
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e)
        }