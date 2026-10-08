"""Job management for long-running tasks."""

import os
import sys
import uuid
import json
import subprocess
import threading
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List
from enum import Enum
from loguru import logger

class JobStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

# Outcome keys that a search script may write into the job directory.
_ARTIFACT_EXCLUDE = {"metadata.json", "job.log", "output.json"}

class JobManager:
    """Manages asynchronous job execution."""

    def __init__(self, jobs_dir: Path = None):
        self.jobs_dir = jobs_dir or Path(__file__).parent.parent.parent / "jobs"
        self.jobs_dir.mkdir(parents=True, exist_ok=True)
        self._running_jobs: Dict[str, subprocess.Popen] = {}
        self._cancelled: set = set()

    def submit_job(
        self,
        script_path: str,
        args: Dict[str, Any],
        job_name: str = None
    ) -> Dict[str, Any]:
        """Submit a new job for background execution.

        Args:
            script_path: Path to the script to run
            args: Arguments to pass to the script
            job_name: Optional name for the job

        Returns:
            Dict with job_id and status
        """
        job_id = str(uuid.uuid4())[:8]
        job_dir = self.jobs_dir / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        # Save job metadata
        metadata = {
            "job_id": job_id,
            "job_name": job_name or f"job_{job_id}",
            "script": script_path,
            "args": args,
            "status": JobStatus.PENDING.value,
            "submitted_at": datetime.now().isoformat(),
            "started_at": None,
            "completed_at": None,
            "error": None
        }

        self._save_metadata(job_id, metadata)

        # Start job in background
        self._start_job(job_id, script_path, args, job_dir)

        return {
            "status": "submitted",
            "job_id": job_id,
            "message": f"Job submitted. Use get_job_status('{job_id}') to check progress."
        }

    def _build_command(self, script_path: str, args: Dict, job_dir: Path) -> List[str]:
        """Build the subprocess command for a job.

        Uses the interpreter running this server (``sys.executable``) rather than
        a bare ``python`` so jobs work even when ``env/bin`` is not on ``PATH``
        (e.g. when the server is launched via an absolute interpreter path).
        """
        cmd = [sys.executable, script_path]
        has_output_dir = False
        for key, value in args.items():
            if value is None:
                continue
            flag = f"--{key.replace('_', '-')}"
            if flag in ("--output", "--output-dir"):
                has_output_dir = True
            cmd.extend([flag, str(value)])
        # Give the script a directory to write artifacts into (unless the caller
        # already chose one). The manager then records them in output.json.
        if not has_output_dir:
            cmd.extend(["--output-dir", str(job_dir)])
        return cmd

    def _start_job(self, job_id: str, script_path: str, args: Dict, job_dir: Path):
        """Start job execution in background thread."""
        def run_job():
            metadata = self._load_metadata(job_id)
            metadata["status"] = JobStatus.RUNNING.value
            metadata["started_at"] = datetime.now().isoformat()
            self._save_metadata(job_id, metadata)

            returncode = None
            try:
                cmd = self._build_command(script_path, args, job_dir)

                log_file = job_dir / "job.log"
                with open(log_file, 'w') as log:
                    process = subprocess.Popen(
                        cmd,
                        stdout=log,
                        stderr=subprocess.STDOUT,
                        cwd=str(Path(script_path).parent.parent)
                    )
                    self._running_jobs[job_id] = process
                    process.wait()
                    returncode = process.returncode

                # Terminal status is conserved: a cancelled job is never
                # overwritten by the process return code.
                if job_id in self._cancelled:
                    metadata["status"] = JobStatus.CANCELLED.value
                elif returncode == 0:
                    metadata["status"] = JobStatus.COMPLETED.value
                else:
                    metadata["status"] = JobStatus.FAILED.value
                    metadata["error"] = f"Process exited with code {returncode}"

            except Exception as e:
                metadata["status"] = JobStatus.FAILED.value
                metadata["error"] = str(e)
                logger.error(f"Job {job_id} failed: {e}")

            finally:
                metadata["completed_at"] = datetime.now().isoformat()
                metadata["returncode"] = returncode
                self._save_metadata(job_id, metadata)
                if metadata["status"] == JobStatus.COMPLETED.value:
                    self._write_output(job_id, job_dir, metadata)
                self._running_jobs.pop(job_id, None)

        thread = threading.Thread(target=run_job, daemon=True)
        thread.start()

    def _write_output(self, job_id: str, job_dir: Path, metadata: Dict):
        """Persist a machine-readable result for a completed job."""
        artifacts = []
        for p in sorted(job_dir.iterdir()):
            if p.name in _ARTIFACT_EXCLUDE:
                continue
            artifacts.append({
                "name": p.name,
                "path": str(p),
                "size": p.stat().st_size if p.is_file() else None,
                "type": "file" if p.is_file() else "dir",
            })
        output = {
            "status": JobStatus.COMPLETED.value,
            "job_id": job_id,
            "job_name": metadata.get("job_name"),
            "returncode": metadata.get("returncode"),
            "output_dir": str(job_dir),
            "artifacts": artifacts,
        }
        with open(job_dir / "output.json", 'w') as f:
            json.dump(output, f, indent=2)

    def get_job_status(self, job_id: str) -> Dict[str, Any]:
        """Get status of a submitted job."""
        metadata = self._load_metadata(job_id)
        if not metadata:
            return {"status": "error", "error": f"Job {job_id} not found"}

        result = {
            "job_id": job_id,
            "job_name": metadata.get("job_name"),
            "status": metadata["status"],
            "submitted_at": metadata.get("submitted_at"),
            "started_at": metadata.get("started_at"),
            "completed_at": metadata.get("completed_at")
        }

        if metadata["status"] in (JobStatus.FAILED.value, JobStatus.CANCELLED.value):
            result["error"] = metadata.get("error")

        return result

    def get_job_result(self, job_id: str) -> Dict[str, Any]:
        """Get results of a completed job."""
        metadata = self._load_metadata(job_id)
        if not metadata:
            return {"status": "error", "error": f"Job {job_id} not found"}

        if metadata["status"] != JobStatus.COMPLETED.value:
            return {
                "status": "error",
                "error": f"Job not completed. Current status: {metadata['status']}"
            }

        # Load the machine-readable result written by _write_output.
        job_dir = self.jobs_dir / job_id
        output_file = job_dir / "output.json"

        if output_file.exists() and output_file.is_file():
            with open(output_file) as f:
                result = json.load(f)
            return {"status": "success", "result": result}
        else:
            return {"status": "error", "error": "Output file not found"}

    def get_job_log(self, job_id: str, tail: int = 50) -> Dict[str, Any]:
        """Get log output from a job."""
        job_dir = self.jobs_dir / job_id
        log_file = job_dir / "job.log"

        if not log_file.exists():
            return {"status": "error", "error": f"Log not found for job {job_id}"}

        with open(log_file) as f:
            lines = f.readlines()

        return {
            "status": "success",
            "job_id": job_id,
            "log_lines": lines[-tail:] if tail else lines,
            "total_lines": len(lines)
        }

    def cancel_job(self, job_id: str) -> Dict[str, Any]:
        """Cancel a running job."""
        if job_id in self._running_jobs:
            self._cancelled.add(job_id)
            self._running_jobs[job_id].terminate()
            metadata = self._load_metadata(job_id)
            metadata["status"] = JobStatus.CANCELLED.value
            metadata["completed_at"] = datetime.now().isoformat()
            self._save_metadata(job_id, metadata)
            return {"status": "success", "message": f"Job {job_id} cancelled"}

        return {"status": "error", "error": f"Job {job_id} not running"}

    def list_jobs(self, status: Optional[str] = None) -> Dict[str, Any]:
        """List all jobs, optionally filtered by status."""
        jobs = []
        for job_dir in self.jobs_dir.iterdir():
            if job_dir.is_dir():
                metadata = self._load_metadata(job_dir.name)
                if metadata:
                    if status is None or metadata["status"] == status:
                        jobs.append({
                            "job_id": metadata["job_id"],
                            "job_name": metadata.get("job_name"),
                            "status": metadata["status"],
                            "submitted_at": metadata.get("submitted_at")
                        })

        return {"status": "success", "jobs": jobs, "total": len(jobs)}

    def _save_metadata(self, job_id: str, metadata: Dict):
        """Save job metadata to disk atomically.

        Writes to a unique temp file and renames it, so a concurrent
        get_job_status()/_load_metadata() never sees a torn file.
        """
        meta_file = self.jobs_dir / job_id / "metadata.json"
        meta_file.parent.mkdir(parents=True, exist_ok=True)
        tmp_file = meta_file.with_name(
            f"{meta_file.name}.tmp.{os.getpid()}.{threading.get_ident()}")
        with open(tmp_file, 'w') as f:
            json.dump(metadata, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_file, meta_file)

    def _load_metadata(self, job_id: str) -> Optional[Dict]:
        """Load job metadata from disk."""
        meta_file = self.jobs_dir / job_id / "metadata.json"
        if meta_file.exists():
            with open(meta_file) as f:
                return json.load(f)
        return None

# Global job manager instance
job_manager = JobManager()
