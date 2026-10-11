#!/usr/bin/env python3
"""--verbose must not change the search results.

RNAMotif's -v flag means "print version information" and skips the search
entirely. The scripts passed their own --verbose through as rnamotif -v, so
adding --verbose silently turned every result into 0 matches.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RE = re.compile(r"Found (\d+)")


def run(out, *extra):
    r = subprocess.run(
        [sys.executable, "scripts/trna_search.py", "--input", "examples/data/ecoli_test.fastn",
         "--descriptor", "trna.general.descr", "--output", str(out), *extra],
        cwd=str(ROOT), capture_output=True, text=True, timeout=300)
    m = RE.search(r.stdout)
    return r.returncode, (int(m.group(1)) if m else None)


def main():
    tmp = Path(tempfile.mkdtemp(prefix="rnamotif_verbose_"))
    rc_plain, n_plain = run(tmp / "plain.txt")
    rc_verbose, n_verbose = run(tmp / "verbose.txt", "--verbose")
    print(f"plain   : rc={rc_plain} matches={n_plain}")
    print(f"verbose : rc={rc_verbose} matches={n_verbose}")

    failures = []
    if not n_plain or n_plain == 0:
        failures.append("baseline search found no matches (test data/descriptor changed?)")
    if rc_verbose != 0:
        failures.append(f"--verbose run failed rc={rc_verbose}")
    if n_verbose != n_plain:
        failures.append(f"--verbose changed the result: {n_plain} -> {n_verbose}")

    print("=" * 50)
    if failures:
        print("❌ FAILED:", failures)
        return 1
    print("✅ --verbose does not change results")
    return 0


if __name__ == "__main__":
    sys.exit(main())
