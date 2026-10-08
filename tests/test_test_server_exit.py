#!/usr/bin/env python3
"""tests/test_server.py must signal failure through its exit code (R17).

A test runner that prints ❌ but always exits 0 is a false green. We prove the
contract with a real failure path: with no `mamba` on PATH the trna subprocess
cannot start, so the runner must exit non-zero.
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNNER = str(ROOT / "tests/test_server.py")


def run(path_override=None):
    env = dict(os.environ)
    if path_override is not None:
        env["PATH"] = path_override
    return subprocess.run([sys.executable, RUNNER], cwd=str(ROOT),
                          capture_output=True, text=True, timeout=120, env=env)


def main():
    failures = []

    good = run()
    print("healthy env rc =", good.returncode)
    if good.returncode != 0:
        failures.append(f"healthy run should exit 0 (got {good.returncode})")

    # strip PATH so `mamba` cannot be found -> trna search fails
    broken = run("/nonexistent-bin")
    print("broken  env rc =", broken.returncode)
    if broken.returncode == 0:
        failures.append("a failing run must exit non-zero (false green)")

    print("=" * 50)
    if failures:
        print("❌ FAILED:", failures)
        return 1
    print("✅ test_server exit-code checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
