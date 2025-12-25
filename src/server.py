"""MCP Server for rnamotif

Provides both synchronous and asynchronous (submit) APIs for RNA motif search tools.
"""

from fastmcp import FastMCP
from pathlib import Path
from typing import Optional, List
import sys

# Setup paths
SCRIPT_DIR = Path(__file__).parent.resolve()
MCP_ROOT = SCRIPT_DIR.parent
SCRIPTS_DIR = MCP_ROOT / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(SCRIPTS_DIR))

from jobs.manager import job_manager
from loguru import logger

# Create MCP server
mcp = FastMCP("rnamotif")

# ==============================================================================
# Job Management Tools (for async operations)
# ==============================================================================

@mcp.tool()
def get_job_status(job_id: str) -> dict:
    """
    Get the status of a submitted job.

    Args:
        job_id: The job ID returned from a submit_* function

    Returns:
        Dictionary with job status, timestamps, and any errors
    """
    return job_manager.get_job_status(job_id)

@mcp.tool()
def get_job_result(job_id: str) -> dict:
    """
    Get the results of a completed job.

    Args:
        job_id: The job ID of a completed job

    Returns:
        Dictionary with the job results or error if not completed
    """
    return job_manager.get_job_result(job_id)

@mcp.tool()
def get_job_log(job_id: str, tail: int = 50) -> dict:
    """
    Get log output from a running or completed job.

    Args:
        job_id: The job ID to get logs for
        tail: Number of lines from end (default: 50, use 0 for all)

    Returns:
        Dictionary with log lines and total line count
    """
    return job_manager.get_job_log(job_id, tail)

@mcp.tool()
def cancel_job(job_id: str) -> dict:
    """
    Cancel a running job.

    Args:
        job_id: The job ID to cancel

    Returns:
        Success or error message
    """
    return job_manager.cancel_job(job_id)

@mcp.tool()
def list_jobs(status: Optional[str] = None) -> dict:
    """
    List all submitted jobs.

    Args:
        status: Filter by status (pending, running, completed, failed, cancelled)

    Returns:
        List of jobs with their status
    """
    return job_manager.list_jobs(status)

# ==============================================================================
# Synchronous Tools (for fast operations < 10 min)
# ==============================================================================

@mcp.tool()
def search_trna_motifs(
    input_file: str,
    descriptor: str = "trna.descr",
    output_file: Optional[str] = None,
    strict: bool = False,
    verbose: bool = False
) -> dict:
    """
    Search for transfer RNA (tRNA) cloverleaf structure motifs in RNA sequences.

    Fast operation suitable for single sequences or small datasets (~30 seconds).
    For batch processing of multiple files, use submit_batch_trna_search.

    Args:
        input_file: Path to FASTA file with RNA sequences
        descriptor: Descriptor file name (default: trna.descr)
        output_file: Optional path to save search results
        strict: Use strict search mode (default: False)
        verbose: Enable verbose output (default: False)

    Returns:
        Dictionary with search results and metadata

    Example:
        search_trna_motifs("examples/data/ecoli_test.fastn", "trna.general.descr")
    """
    from trna_search import run_trna_search

    try:
        result = run_trna_search(
            input_file=input_file,
            output_file=output_file,
            descriptor=descriptor,
            strict=strict,
            verbose=verbose
        )
        return {"status": "success", **result}
    except FileNotFoundError as e:
        return {"status": "error", "error": f"File not found: {e}"}
    except ValueError as e:
        return {"status": "error", "error": f"Invalid input: {e}"}
    except Exception as e:
        logger.error(f"tRNA search failed: {e}")
        return {"status": "error", "error": str(e)}

@mcp.tool()
def search_ire_motifs(
    input_file: str,
    min_score: float = 0.0,
    max_results: Optional[int] = None,
    output_file: Optional[str] = None,
    verbose: bool = False
) -> dict:
    """
    Search for Iron Response Element (IRE) stem-loop motifs with scoring.

    Fast operation suitable for single sequences (~15 seconds).
    Provides score-based filtering and ranking of matches.

    Args:
        input_file: Path to FASTA file with RNA sequences
        min_score: Minimum score threshold (0.0-1.0, default: 0.0)
        max_results: Maximum number of results to return (default: None)
        output_file: Optional path to save scored results
        verbose: Enable verbose output (default: False)

    Returns:
        Dictionary with scored matches and filtering statistics

    Example:
        search_ire_motifs("examples/data/ecoli_test.fastn", min_score=0.5, max_results=10)
    """
    from ire_search import run_ire_search

    try:
        result = run_ire_search(
            input_file=input_file,
            output_file=output_file,
            min_score=min_score,
            max_results=max_results,
            verbose=verbose
        )
        return {"status": "success", **result}
    except FileNotFoundError as e:
        return {"status": "error", "error": f"File not found: {e}"}
    except ValueError as e:
        return {"status": "error", "error": f"Invalid input: {e}"}
    except Exception as e:
        logger.error(f"IRE search failed: {e}")
        return {"status": "error", "error": str(e)}

@mcp.tool()
def search_pseudoknot_motifs(
    input_file: str,
    pk_type: str = "pk1",
    output_file: Optional[str] = None,
    strict: bool = False,
    verbose: bool = False
) -> dict:
    """
    Search for pseudoknot structures with crossing base pairs.

    Fast operation suitable for single sequences (~10 seconds).
    Supports multiple pseudoknot types with complexity analysis.

    Args:
        input_file: Path to FASTA file with RNA sequences
        pk_type: Pseudoknot type (pk1, pk_j1+2, default: pk1)
        output_file: Optional path to save pseudoknot structures
        strict: Use strict search mode (default: False)
        verbose: Enable verbose output (default: False)

    Returns:
        Dictionary with pseudoknot matches by type and complexity

    Example:
        search_pseudoknot_motifs("examples/data/test_sequences.fastn", pk_type="pk1")
    """
    from pseudoknot_search import run_pseudoknot_search

    try:
        result = run_pseudoknot_search(
            input_file=input_file,
            output_file=output_file,
            pk_type=pk_type,
            strict=strict,
            verbose=verbose
        )
        return {"status": "success", **result}
    except FileNotFoundError as e:
        return {"status": "error", "error": f"File not found: {e}"}
    except ValueError as e:
        return {"status": "error", "error": f"Invalid input: {e}"}
    except Exception as e:
        logger.error(f"Pseudoknot search failed: {e}")
        return {"status": "error", "error": str(e)}

@mcp.tool()
def search_hairpin_motifs(
    input_file: str,
    hairpin_type: str = "bulge",
    output_file: Optional[str] = None,
    strict: bool = False,
    verbose: bool = False
) -> dict:
    """
    Search for hairpin structures with stem and loop regions.

    Fast operation suitable for single sequences (~8 seconds).
    Supports multiple hairpin types with loop structure analysis.

    Args:
        input_file: Path to FASTA file with RNA sequences
        hairpin_type: Hairpin type (bulge, score1, score2, default: bulge)
        output_file: Optional path to save hairpin structures
        strict: Use strict search mode (default: False)
        verbose: Enable verbose output (default: False)

    Returns:
        Dictionary with hairpin matches by type and loop analysis

    Example:
        search_hairpin_motifs("examples/data/test_sequences.fastn", hairpin_type="bulge")
    """
    from hairpin_search import run_hairpin_search

    try:
        result = run_hairpin_search(
            input_file=input_file,
            output_file=output_file,
            hairpin_type=hairpin_type,
            strict=strict,
            verbose=verbose
        )
        return {"status": "success", **result}
    except FileNotFoundError as e:
        return {"status": "error", "error": f"File not found: {e}"}
    except ValueError as e:
        return {"status": "error", "error": f"Invalid input: {e}"}
    except Exception as e:
        logger.error(f"Hairpin search failed: {e}")
        return {"status": "error", "error": str(e)}

@mcp.tool()
def format_search_results(
    tool: str,
    input_file: str,
    format_type: str = "view",
    sort_max: Optional[int] = None,
    output_file: Optional[str] = None,
    verbose: bool = False
) -> dict:
    """
    Format and process RNAMotif search results using rmfmt, rmprune, or rm2ct.

    Fast operation suitable for result processing (~5 seconds).
    Provides multiple formatting options and processing pipeline support.

    Args:
        tool: Formatting tool name (rmfmt, rmprune, rm2ct)
        input_file: Path to RNAMotif output file to process
        format_type: Format type for rmfmt (view, align, both, default: view)
        sort_max: Maximum memory for sorting in MB (default: None)
        output_file: Optional path to save formatted output
        verbose: Enable verbose output (default: False)

    Returns:
        Dictionary with formatted output and processing metadata

    Example:
        format_search_results("rmfmt", "results.txt", format_type="view")
        format_search_results("rmprune", "results.txt")
        format_search_results("rm2ct", "results.txt")
    """
    from format_results import run_format_results

    try:
        result = run_format_results(
            tool=tool,
            input_file=input_file,
            output_file=output_file,
            format_type=format_type,
            sort_max=sort_max,
            verbose=verbose
        )
        return {"status": "success", **result}
    except FileNotFoundError as e:
        return {"status": "error", "error": f"File not found: {e}"}
    except ValueError as e:
        return {"status": "error", "error": f"Invalid input: {e}"}
    except Exception as e:
        logger.error(f"Format results failed: {e}")
        return {"status": "error", "error": str(e)}

# ==============================================================================
# Submit Tools (for batch processing and long-running operations)
# ==============================================================================

@mcp.tool()
def submit_batch_trna_search(
    input_files: List[str],
    descriptor: str = "trna.descr",
    output_dir: Optional[str] = None,
    job_name: Optional[str] = None
) -> dict:
    """
    Submit batch tRNA motif search for multiple files.

    Processes multiple FASTA files in a single job. Suitable for:
    - Processing many RNA sequences at once
    - Large-scale tRNA analysis
    - Parallel processing of independent files

    Args:
        input_files: List of FASTA file paths to search
        descriptor: Descriptor file name to use for all searches
        output_dir: Directory to save all outputs
        job_name: Optional name for the batch job

    Returns:
        Dictionary with job_id for tracking the batch job

    Example:
        submit_batch_trna_search(["file1.fastn", "file2.fastn"], "trna.general.descr")
    """
    script_path = str(SCRIPTS_DIR / "trna_search.py")

    # Convert list to comma-separated string for CLI
    inputs_str = ",".join(input_files)

    return job_manager.submit_job(
        script_path=script_path,
        args={
            "input_files": inputs_str,
            "descriptor": descriptor,
            "output_dir": output_dir,
            "batch_mode": True
        },
        job_name=job_name or f"batch_trna_{len(input_files)}_files"
    )

@mcp.tool()
def submit_batch_ire_search(
    input_files: List[str],
    min_score: float = 0.0,
    max_results: Optional[int] = None,
    output_dir: Optional[str] = None,
    job_name: Optional[str] = None
) -> dict:
    """
    Submit batch IRE motif search for multiple files.

    Processes multiple FASTA files with IRE scoring in a single job.

    Args:
        input_files: List of FASTA file paths to search
        min_score: Minimum score threshold for all searches
        max_results: Maximum results per file
        output_dir: Directory to save all outputs
        job_name: Optional name for the batch job

    Returns:
        Dictionary with job_id for tracking the batch job

    Example:
        submit_batch_ire_search(["file1.fastn", "file2.fastn"], min_score=0.5)
    """
    script_path = str(SCRIPTS_DIR / "ire_search.py")

    inputs_str = ",".join(input_files)

    return job_manager.submit_job(
        script_path=script_path,
        args={
            "input_files": inputs_str,
            "min_score": min_score,
            "max_results": max_results,
            "output_dir": output_dir,
            "batch_mode": True
        },
        job_name=job_name or f"batch_ire_{len(input_files)}_files"
    )

@mcp.tool()
def submit_batch_pseudoknot_search(
    input_files: List[str],
    pk_type: str = "pk1",
    output_dir: Optional[str] = None,
    job_name: Optional[str] = None
) -> dict:
    """
    Submit batch pseudoknot search for multiple files.

    Processes multiple FASTA files with pseudoknot analysis in a single job.

    Args:
        input_files: List of FASTA file paths to search
        pk_type: Pseudoknot type for all searches
        output_dir: Directory to save all outputs
        job_name: Optional name for the batch job

    Returns:
        Dictionary with job_id for tracking the batch job

    Example:
        submit_batch_pseudoknot_search(["file1.fastn", "file2.fastn"], pk_type="pk1")
    """
    script_path = str(SCRIPTS_DIR / "pseudoknot_search.py")

    inputs_str = ",".join(input_files)

    return job_manager.submit_job(
        script_path=script_path,
        args={
            "input_files": inputs_str,
            "pk_type": pk_type,
            "output_dir": output_dir,
            "batch_mode": True
        },
        job_name=job_name or f"batch_pseudoknot_{len(input_files)}_files"
    )

@mcp.tool()
def submit_batch_hairpin_search(
    input_files: List[str],
    hairpin_type: str = "bulge",
    output_dir: Optional[str] = None,
    job_name: Optional[str] = None
) -> dict:
    """
    Submit batch hairpin search for multiple files.

    Processes multiple FASTA files with hairpin analysis in a single job.

    Args:
        input_files: List of FASTA file paths to search
        hairpin_type: Hairpin type for all searches
        output_dir: Directory to save all outputs
        job_name: Optional name for the batch job

    Returns:
        Dictionary with job_id for tracking the batch job

    Example:
        submit_batch_hairpin_search(["file1.fastn", "file2.fastn"], hairpin_type="bulge")
    """
    script_path = str(SCRIPTS_DIR / "hairpin_search.py")

    inputs_str = ",".join(input_files)

    return job_manager.submit_job(
        script_path=script_path,
        args={
            "input_files": inputs_str,
            "hairpin_type": hairpin_type,
            "output_dir": output_dir,
            "batch_mode": True
        },
        job_name=job_name or f"batch_hairpin_{len(input_files)}_files"
    )

@mcp.tool()
def submit_comprehensive_motif_search(
    input_file: str,
    search_types: List[str] = ["trna", "ire", "pseudoknot", "hairpin"],
    output_dir: Optional[str] = None,
    job_name: Optional[str] = None
) -> dict:
    """
    Submit comprehensive motif search combining all search types.

    Runs multiple search algorithms on the same input file:
    1. tRNA cloverleaf search
    2. IRE stem-loop search
    3. Pseudoknot structure search
    4. Hairpin structure search
    5. Results formatting and comparison

    Args:
        input_file: Path to FASTA file with RNA sequences
        search_types: List of search types to run (default: all)
        output_dir: Directory to save all outputs
        job_name: Optional name for the comprehensive job

    Returns:
        Dictionary with job_id for tracking the comprehensive analysis

    Example:
        submit_comprehensive_motif_search("sequences.fastn", ["trna", "ire"])
    """
    # This would be a special batch script that runs multiple searches
    script_path = str(SCRIPTS_DIR / "comprehensive_search.py")

    return job_manager.submit_job(
        script_path=script_path,
        args={
            "input_file": input_file,
            "search_types": ",".join(search_types),
            "output_dir": output_dir
        },
        job_name=job_name or f"comprehensive_{Path(input_file).stem}"
    )

# ==============================================================================
# Entry Point
# ==============================================================================

if __name__ == "__main__":
    mcp.run()