#!/usr/bin/env python3
"""
Script: comprehensive_search.py
Description: Run comprehensive RNA motif searches combining multiple search types

Usage:
    python scripts/comprehensive_search.py --input <input_file> --search-types <types> --output-dir <output_dir>

Example:
    python scripts/comprehensive_search.py --input examples/data/ecoli_test.fastn --search-types trna,ire,pseudoknot,hairpin --output-dir results/comprehensive
"""

import argparse
from pathlib import Path
from typing import List, Dict, Any, Optional
import json
import time

# Import individual search modules
import sys
sys.path.insert(0, str(Path(__file__).parent))
from trna_search import run_trna_search
from ire_search import run_ire_search
from pseudoknot_search import run_pseudoknot_search
from hairpin_search import run_hairpin_search
from format_results import run_format_results

def run_comprehensive_search(
    input_file: str,
    search_types: List[str] = None,
    output_dir: Optional[str] = None,
    config: Optional[Dict[str, Any]] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Run comprehensive RNA motif search with multiple algorithms.

    Args:
        input_file: Path to FASTA file with RNA sequences
        search_types: List of search types to run
        output_dir: Directory to save outputs
        config: Optional configuration dict
        **kwargs: Additional arguments

    Returns:
        Dict with comprehensive results and metadata
    """
    start_time = time.time()

    if search_types is None:
        search_types = ["trna", "ire", "pseudoknot", "hairpin"]

    if output_dir is None:
        output_dir = f"results/comprehensive_{int(time.time())}"

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    results = {
        "input_file": input_file,
        "search_types": search_types,
        "output_dir": str(output_path),
        "searches": {},
        "summary": {}
    }

    total_matches = 0

    # Run each search type
    for search_type in search_types:
        search_output = output_path / f"{search_type}_results.txt"

        try:
            if search_type == "trna":
                result = run_trna_search(
                    input_file=input_file,
                    output_file=str(search_output),
                    verbose=kwargs.get("verbose", False)
                )
            elif search_type == "ire":
                result = run_ire_search(
                    input_file=input_file,
                    output_file=str(search_output),
                    min_score=kwargs.get("min_score", 0.0),
                    verbose=kwargs.get("verbose", False)
                )
            elif search_type == "pseudoknot":
                result = run_pseudoknot_search(
                    input_file=input_file,
                    output_file=str(search_output),
                    pk_type=kwargs.get("pk_type", "pk1"),
                    verbose=kwargs.get("verbose", False)
                )
            elif search_type == "hairpin":
                result = run_hairpin_search(
                    input_file=input_file,
                    output_file=str(search_output),
                    hairpin_type=kwargs.get("hairpin_type", "bulge"),
                    verbose=kwargs.get("verbose", False)
                )
            else:
                result = {"status": "error", "error": f"Unknown search type: {search_type}"}

            results["searches"][search_type] = result

            if result.get("status") == "success":
                num_matches = result.get("metadata", {}).get("num_matches", 0)
                total_matches += num_matches

                # Format results if we have matches
                if num_matches > 0 and search_output.exists():
                    formatted_output = output_path / f"{search_type}_formatted.txt"
                    format_result = run_format_results(
                        tool="rmfmt",
                        input_file=str(search_output),
                        output_file=str(formatted_output),
                        format_type="view"
                    )
                    results["searches"][f"{search_type}_formatted"] = format_result

        except Exception as e:
            results["searches"][search_type] = {
                "status": "error",
                "error": str(e)
            }

    # Generate summary
    execution_time = time.time() - start_time
    successful_searches = sum(1 for r in results["searches"].values()
                            if r.get("status") == "success")
    failed_searches = len(search_types) - successful_searches

    results["summary"] = {
        "total_searches": len(search_types),
        "successful_searches": successful_searches,
        "failed_searches": failed_searches,
        "total_matches": total_matches,
        "execution_time_seconds": round(execution_time, 2)
    }

    # Save comprehensive results
    results_file = output_path / "comprehensive_results.json"
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)

    results["results_file"] = str(results_file)
    # Distinguish "finished" from "succeeded" (playbook R17).
    if search_types and failed_searches and successful_searches == 0:
        results["status"] = "error"
    elif failed_searches:
        results["status"] = "partial"
    else:
        results["status"] = "success"

    return results

def main():
    """Command-line interface for comprehensive search."""
    parser = argparse.ArgumentParser(
        description="Run comprehensive RNA motif searches"
    )

    parser.add_argument(
        "--input", "--input-file",
        required=True,
        help="Input FASTA file with RNA sequences"
    )

    parser.add_argument(
        "--search-types",
        default="trna,ire,pseudoknot,hairpin",
        help="Comma-separated list of search types (default: all)"
    )

    parser.add_argument(
        "--output-dir", "--output",
        help="Output directory for results"
    )

    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )

    # Search-specific parameters
    parser.add_argument(
        "--min-score",
        type=float,
        default=0.0,
        help="Minimum score for IRE search (default: 0.0)"
    )

    parser.add_argument(
        "--pk-type",
        default="pk1",
        help="Pseudoknot type (default: pk1)"
    )

    parser.add_argument(
        "--hairpin-type",
        default="bulge",
        help="Hairpin type (default: bulge)"
    )

    args = parser.parse_args()

    # Parse search types
    search_types = [s.strip() for s in args.search_types.split(",")]

    # Run comprehensive search
    result = run_comprehensive_search(
        input_file=args.input,
        search_types=search_types,
        output_dir=args.output_dir,
        verbose=args.verbose,
        min_score=args.min_score,
        pk_type=args.pk_type,
        hairpin_type=args.hairpin_type
    )

    # Print summary
    if args.verbose:
        print(json.dumps(result, indent=2))
    summary = result["summary"]
    ok = summary["successful_searches"]
    total = summary["total_searches"]
    if total and ok == 0:
        print(f"❌ Comprehensive search failed: 0/{total} searches succeeded")
        print(f"  Results saved to: {result['output_dir']}")
        return 2
    if ok < total:
        print(f"⚠️ Comprehensive search partially completed: {ok}/{total} searches succeeded")
        print(f"  Total matches: {summary['total_matches']}")
        print(f"  Results saved to: {result['output_dir']}")
        return 1
    print("Comprehensive search completed:")
    print(f"  Searches run: {ok}/{total}")
    print(f"  Total matches: {summary['total_matches']}")
    print(f"  Execution time: {summary['execution_time_seconds']}s")
    print(f"  Results saved to: {result['output_dir']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())