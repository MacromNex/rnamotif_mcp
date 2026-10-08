#!/usr/bin/env python3
"""The comprehensive_search CLI must signal failure through its exit code.

An aggregator that prints results but always exits 0 is a false green
(playbook R17): a run where every search failed must be non-zero.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY_BIN = sys.executable
SCRIPT = str(ROOT / "scripts/comprehensive_search.py")


def run(args):
    return subprocess.run([PY_BIN, SCRIPT, *args], cwd=str(ROOT),
                          capture_output=True, text=True, timeout=120)


def main():
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        # all searches fail (input does not exist) -> non-zero
        bad = run(["--input", "examples/data/NOPE.fastn", "--search-types", "trna,ire",
                   "--output", f"{tmp}/bad"])
        print("all-fail rc =", bad.returncode)
        print("all-fail stdout tail:", bad.stdout.strip().splitlines()[-1:] )
        if bad.returncode == 0:
            failures.append("all-searches-failed must exit non-zero")

        # success path -> zero
        good = run(["--input", "examples/data/test_sequences.fastn",
                    "--search-types", "trna,ire", "--output", f"{tmp}/good"])
        print("success rc =", good.returncode)
        if good.returncode != 0:
            failures.append(f"valid run must exit 0 (got {good.returncode})")

    print("=" * 50)
    if failures:
        print("❌ FAILED:", failures)
        return 1
    print("✅ comprehensive exit-code checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
