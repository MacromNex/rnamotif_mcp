#!/usr/bin/env python3
"""Job metadata writes must be atomic (no torn reads).

A reader calling get_job_status() while the worker rewrites metadata.json
could observe a partially written file and crash with JSONDecodeError. This
test hammers a reader thread while metadata is rewritten many times.
"""
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from jobs.manager import JobManager  # noqa: E402

JOB = "atomicjob"


def main():
    tmp = Path(tempfile.mkdtemp(prefix="rnamotif_atomic_"))
    jm = JobManager(tmp / "jobs")
    jm._save_metadata(JOB, {"job_id": JOB, "status": "pending"})

    errors = []
    stop = threading.Event()

    def reader():
        while not stop.is_set():
            try:
                jm._load_metadata(JOB)
            except Exception as e:  # torn read
                errors.append(repr(e))
                return

    threads = [threading.Thread(target=reader) for _ in range(4)]
    for t in threads:
        t.start()
    payload = "x" * 4000
    for i in range(3000):
        jm._save_metadata(JOB, {"job_id": JOB, "status": "running", "i": i, "pad": payload})
    stop.set()
    for t in threads:
        t.join()

    print("torn-read errors:", len(errors))
    if errors:
        print("example:", errors[0])
        print("❌ FAILED: metadata read observed a partially written file")
        return 1
    print("✅ metadata writes are atomic")
    return 0


if __name__ == "__main__":
    sys.exit(main())
