#!/usr/bin/env python3
"""Regression tests for the background-job contract (submit -> result/cancel).

Covers:
  * batch submission uses arguments the search scripts actually accept;
  * a completed job exposes a machine-readable result via get_job_result;
  * jobs run under the server interpreter (not a bare ``python``);
  * cancelling a running job keeps ``cancelled`` as the terminal status.

Run:  python tests/test_job_contract.py
"""
import json
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from jobs.manager import JobManager, JobStatus  # noqa: E402

TERMINAL = {"completed", "failed", "cancelled"}
failures = []


def check(name, cond, detail=""):
    print(f"{'✅' if cond else '❌'} {name}{(' — ' + detail) if detail and not cond else ''}")
    if not cond:
        failures.append(name)


def wait(jm, job_id, timeout=60):
    deadline = time.time() + timeout
    status = None
    while time.time() < deadline:
        status = jm.get_job_status(job_id)["status"]
        if status in TERMINAL:
            return status
        time.sleep(0.5)
    return status


def main():
    tmp = Path(tempfile.mkdtemp(prefix="rnamotif_jobs_"))
    try:
        jm = JobManager(tmp / "jobs")

        # 1) command must use the server interpreter, never a bare "python"
        cmd = jm._build_command(str(ROOT / "scripts/trna_search.py"),
                                {"input_files": "a.fastn"}, tmp / "jobs" / "x")
        check("job command uses sys.executable", cmd[0] == sys.executable, cmd[0])
        check("job command is not bare python", cmd[0] != "python", cmd[0])

        # 2) batch submit uses script-accepted args and finishes
        r = jm.submit_job(
            script_path=str(ROOT / "scripts/trna_search.py"),
            args={"input_files": "examples/data/test_sequences.fastn",
                  "descriptor": "trna.general.descr"},
            job_name="contract_batch",
        )
        jid = r["job_id"]
        st = wait(jm, jid)
        check("batch job reaches completed", st == JobStatus.COMPLETED.value, f"status={st}")
        log = jm.get_job_log(jid)["log_lines"]
        check("batch job log has no argparse error",
              not any("required: --input" in l or "unrecognized arguments" in l for l in log),
              "".join(log)[:200])

        # 3) completed job exposes a machine-readable result
        res = jm.get_job_result(jid)
        check("get_job_result returns success", res.get("status") == "success", json.dumps(res)[:200])
        out = (res.get("result") or {})
        check("result has artifacts list", isinstance(out.get("artifacts"), list), json.dumps(out)[:200])
        check("at least one artifact produced", len(out.get("artifacts") or []) >= 1, json.dumps(out)[:300])
        jfile = tmp / "jobs" / jid / "output.json"
        check("output.json is valid JSON", jfile.is_file() and json.loads(jfile.read_text())["status"] == "completed")

        # 4) cancelling a running job conserves the cancelled terminal status
        r2 = jm.submit_job(
            script_path=str(ROOT / "scripts/comprehensive_search.py"),
            args={"input_file": "examples/data/ecoli_large.fastn",
                  "search_types": "trna,ire,pseudoknot,hairpin"},
            job_name="contract_cancel",
        )
        jid2 = r2["job_id"]
        time.sleep(0.2)
        jm.cancel_job(jid2)
        st2 = wait(jm, jid2)
        check("cancelled stays cancelled", st2 == JobStatus.CANCELLED.value, f"status={st2}")

        # 5) get_job_result must not crash for a completed job (was IsADirectoryError)
        check("get_job_result does not raise", isinstance(res, dict))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("=" * 50)
    if failures:
        print(f"❌ FAILED: {len(failures)} check(s): {failures}")
        return 1
    print("✅ all job-contract checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
