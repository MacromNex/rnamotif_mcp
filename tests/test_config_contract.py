#!/usr/bin/env python3
"""`--config` must honour the shipped nested config schema.

configs/*.json put settings under sections like "search_parameters"
(e.g. {"search_parameters": {"timeout": 30}}). The scripts, however, merged
the raw JSON and only read flat keys, so every nested setting was silently
ignored. This test uses a tiny timeout to prove the setting is applied.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(cfg_path, input_file="examples/data/ecoli_test.fastn"):
    return subprocess.run(
        [sys.executable, "scripts/trna_search.py", "--input", input_file,
         "--config", str(cfg_path), "--output", os.path.join(tmp_dir, "out.txt")],
        cwd=str(ROOT), capture_output=True, text=True, timeout=120)


if __name__ == "__main__":
    failures = []
    tmp_dir = tempfile.mkdtemp(prefix="rnamotif_cfg_")
    nested = Path(tmp_dir) / "nested.json"
    flat = Path(tmp_dir) / "flat.json"
    nested.write_text(json.dumps({"search_parameters": {"timeout": 0.001}}))
    flat.write_text(json.dumps({"timeout": 0.001}))

    r_nested = run(nested)
    print("nested timeout rc =", r_nested.returncode)
    if r_nested.returncode == 0:
        failures.append("nested search_parameters.timeout was ignored")

    r_flat = run(flat)
    print("flat   timeout rc =", r_flat.returncode)
    if r_flat.returncode == 0:
        failures.append("flat timeout was ignored")

    r_ok = run(ROOT / "configs/trna_search_config.json")
    print("shipped config rc =", r_ok.returncode)
    if r_ok.returncode != 0:
        failures.append("shipped config must run cleanly")

    print("=" * 50)
    if failures:
        print("❌ FAILED:", failures)
        sys.exit(1)
    print("✅ config-contract checks passed")
    sys.exit(0)
