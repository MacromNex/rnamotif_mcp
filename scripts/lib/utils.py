"""General utility functions for RNAMotif MCP scripts.

Common functions extracted from use case scripts.
"""
from typing import Dict, Any, List, Union, Optional
from pathlib import Path
import re


def parse_scored_matches(output_text: str, min_score: float = 0.0) -> List[Dict[str, Any]]:
    """Parse RNAMotif output that includes scores.

    Args:
        output_text: Raw output from rnamotif command
        min_score: Minimum score threshold

    Returns:
        List of match dictionaries with score information
    """
    matches = []
    for line in output_text.strip().split('\n'):
        if line.strip() and not line.startswith('#'):
            match_dict = {
                'line': line.strip(),
                'score': None,
                'sequence_id': 'unknown'
            }

            # Try to parse score from line (usually second column)
            try:
                parts = line.split()
                if len(parts) >= 2:
                    score = float(parts[1])
                    if score >= min_score:
                        match_dict['score'] = score
                        match_dict['sequence_id'] = parts[0] if len(parts) > 0 else 'unknown'
            except (ValueError, IndexError):
                # If we can't parse score, include anyway
                pass

            matches.append(match_dict)

    return matches


def validate_score_range(score: float, min_val: float = 0.0, max_val: float = 1.0) -> bool:
    """Validate that score is within expected range."""
    return min_val <= score <= max_val


def extract_sequence_info(match_line: str) -> Dict[str, Any]:
    """Extract sequence information from a match line.

    Args:
        match_line: Single line from rnamotif output

    Returns:
        Dict with parsed sequence information
    """
    parts = match_line.strip().split()

    info = {
        'raw_line': match_line,
        'sequence_id': parts[0] if parts else 'unknown',
        'score': None,
        'position_start': None,
        'position_end': None,
        'structure': None
    }

    # Try to parse common formats
    if len(parts) >= 2:
        try:
            info['score'] = float(parts[1])
        except (ValueError, IndexError):
            pass

    # Look for position information (format varies)
    position_pattern = r'(\d+)-(\d+)'
    position_match = re.search(position_pattern, match_line)
    if position_match:
        info['position_start'] = int(position_match.group(1))
        info['position_end'] = int(position_match.group(2))

    # Look for structure notation (dot-bracket)
    structure_pattern = r'[().{}[\]<>]+'
    structure_match = re.search(structure_pattern, match_line)
    if structure_match:
        info['structure'] = structure_match.group(0)

    return info


def count_structure_features(structure: str) -> Dict[str, int]:
    """Count structural features in dot-bracket notation.

    Args:
        structure: Structure string in dot-bracket notation

    Returns:
        Dict with counts of different structural elements
    """
    if not structure:
        return {'stems': 0, 'loops': 0, 'bulges': 0, 'length': 0}

    return {
        'stems': structure.count('(') + structure.count(')'),
        'loops': structure.count('.'),
        'bulges': structure.count('_'),  # Some formats use underscore for bulges
        'length': len(structure),
        'pairs': structure.count('('),  # Opening brackets = number of base pairs
    }


def filter_matches_by_criteria(
    matches: List[Dict[str, Any]],
    min_score: Optional[float] = None,
    max_results: Optional[int] = None,
    min_length: Optional[int] = None
) -> List[Dict[str, Any]]:
    """Filter matches based on various criteria.

    Args:
        matches: List of match dictionaries
        min_score: Minimum score threshold
        max_results: Maximum number of results to return
        min_length: Minimum sequence length

    Returns:
        Filtered list of matches
    """
    filtered = matches

    # Filter by score
    if min_score is not None:
        filtered = [m for m in filtered if m.get('score') is not None and m['score'] >= min_score]

    # Filter by length (if structure information available)
    if min_length is not None:
        filtered = [
            m for m in filtered
            if m.get('structure') and len(m['structure']) >= min_length
        ]

    # Sort by score if available
    filtered.sort(key=lambda x: x.get('score', 0), reverse=True)

    # Limit results
    if max_results is not None:
        filtered = filtered[:max_results]

    return filtered


def format_match_summary(matches: List[Dict[str, Any]], motif_type: str) -> Dict[str, Any]:
    """Generate summary statistics for matches.

    Args:
        matches: List of match dictionaries
        motif_type: Type of motif (e.g., 'tRNA', 'IRE')

    Returns:
        Summary statistics dictionary
    """
    if not matches:
        return {
            'motif_type': motif_type,
            'total_matches': 0,
            'scored_matches': 0,
            'score_range': None,
            'average_score': None
        }

    scores = [m['score'] for m in matches if m.get('score') is not None]

    return {
        'motif_type': motif_type,
        'total_matches': len(matches),
        'scored_matches': len(scores),
        'score_range': {'min': min(scores), 'max': max(scores)} if scores else None,
        'average_score': sum(scores) / len(scores) if scores else None,
        'unique_sequences': len(set(m.get('sequence_id', 'unknown') for m in matches))
    }


def generate_execution_metadata(
    tool: str,
    input_file: str,
    command: str,
    execution_time: Optional[float] = None
) -> Dict[str, Any]:
    """Generate standardized execution metadata.

    Args:
        tool: Name of the tool/script
        input_file: Input file path
        command: Command that was executed
        execution_time: Execution time in seconds

    Returns:
        Metadata dictionary
    """
    return {
        'tool': tool,
        'input_file': input_file,
        'command': command,
        'execution_time_seconds': execution_time,
        'version': '1.0.0'
    }

def split_input_files(value: Optional[str]) -> List[str]:
    """Parse a ``--input-files`` value (comma/newline separated) into a path list."""
    if not value:
        return []
    return [p.strip() for p in str(value).replace(",", "\n").split() if p.strip()]


def run_batch_search(files, run_one, output_dir: Optional[str] = None, **kwargs) -> int:
    """Run ``run_one`` for each input file, writing one output per file.

    Returns an exit code: 0 if every file succeeded, 1 if any failed.
    """
    out_dir = Path(output_dir) if output_dir else Path("results")
    out_dir.mkdir(parents=True, exist_ok=True)
    failures = 0
    for f in files:
        out_path = out_dir / f"{Path(f).stem}_results.txt"
        try:
            res = run_one(input_file=f, output_file=str(out_path), **kwargs)
        except Exception as e:  # noqa: BLE001 - surfaced to the caller
            print(f"❌ {f}: {e}")
            failures += 1
            continue
        if isinstance(res, dict) and res.get("status") == "success":
            n = (res.get("metadata") or {}).get("num_matches")
            print(f"✅ {f}: {n} matches -> {out_path}")
        else:
            err = res.get("error") if isinstance(res, dict) else res
            print(f"❌ {f}: {err}")
            failures += 1
    return 1 if failures else 0


# Sections used by the shipped config files (configs/*.json). Their keys are
# flattened so that e.g. {"search_parameters": {"timeout": 30}} actually sets
# config["timeout"].
_CONFIG_SECTIONS = ("common", "search_parameters", "output", "performance", "validation")


def load_config(path: Optional[str]) -> Optional[Dict[str, Any]]:
    """Load a JSON config file into a flat dict the scripts understand.

    Accepts either a flat mapping (``{"strict_mode": true}``) or the shipped
    nested schema (``{"search_parameters": {"strict_mode": true}}``). Nested
    section keys are flattened; an explicit top-level key wins over a nested
    one. Raises ValueError if the file is not a JSON object.
    """
    import json as _json

    with open(path) as f:
        raw = _json.load(f)
    if not isinstance(raw, dict):
        raise ValueError(f"Config file must contain a JSON object: {path}")

    flat: Dict[str, Any] = {}
    for section in _CONFIG_SECTIONS:
        value = raw.get(section)
        if isinstance(value, dict):
            flat.update(value)
    for key, value in raw.items():
        if key.startswith("_") or key in _CONFIG_SECTIONS:
            continue
        if not isinstance(value, dict):  # keep top-level scalars only
            flat[key] = value
    return flat
