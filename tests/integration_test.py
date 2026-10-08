#!/usr/bin/env python3
"""
Comprehensive integration test suite for RNAMotif MCP server.

This script tests all tools (sync and async) with real data and validates the
complete workflow from tool discovery through job completion.
"""

import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

class MCPTestRunner:
    def __init__(self, server_path: str, test_data_dir: str = "examples/data"):
        self.server_path = Path(server_path).resolve()
        self.test_data_dir = Path(test_data_dir).resolve()
        self.results = {
            "test_date": datetime.now().isoformat(),
            "server_path": str(self.server_path),
            "test_data_dir": str(self.test_data_dir),
            "tests": {},
            "issues": [],
            "summary": {}
        }

        # Find test files: prefer the smallest so the smoke suite stays fast
        # (the data dir also contains genome-scale FASTA files).
        self.test_files = sorted(
            self.test_data_dir.glob("*.fastn"),
            key=lambda p: p.stat().st_size,
        )[:3]
        if not self.test_files:
            raise FileNotFoundError(f"No .fastn files found in {test_data_dir}")

        print(f"Found {len(self.test_files)} test files: {[f.name for f in self.test_files]}")

    def run_tool_test(self, tool_name: str, params: dict, timeout: int = 60) -> dict:
        """Call a tool through a FastMCP 4.x stdio Client.

        Verifies the payload business status (playbook R11): a tool call is only
        a success when the transport did not error AND the payload status is not
        an error.
        """
        try:
            import asyncio
            from fastmcp import Client

            async def _call():
                async with Client(self.server_path) as client:
                    return await client.call_tool(tool_name, params)

            start_time = time.time()
            result = asyncio.run(_call())
            end_time = time.time()

            is_error = getattr(result, "is_error", None)
            data = getattr(result, "data", None)
            if data is None:
                data = getattr(result, "structured_content", None)
            biz_status = data.get("status") if isinstance(data, dict) else None
            ok = (is_error is not True) and (biz_status not in ("error", "failed"))

            return {
                "status": "success" if ok else "error",
                "is_error": is_error,
                "business_status": biz_status,
                "result": data,
                "error": None if ok else "payload business_status=%s" % biz_status,
                "execution_time": end_time - start_time,
                "params": params,
            }
        except Exception as e:
            return {"status": "error", "error": str(e), "params": params}

    def test_server_startup(self) -> bool:
        """Test that server starts without errors."""
        test_name = "server_startup"
        print("\n=== Testing %s ===" % test_name)
        try:
            src_path = str(self.server_path.parent / "src")
            result = subprocess.run([
                sys.executable, "-c",
                "import sys; sys.path.insert(0, '%s'); sys.path.insert(0, '%s'); "
                "from server import mcp; print('Server imports successfully')" % (self.server_path.parent, src_path)
            ], capture_output=True, text=True, timeout=30, cwd=self.server_path.parent)
            success = result.returncode == 0
            self.results["tests"][test_name] = {
                "status": "passed" if success else "failed",
                "output": result.stdout.strip(),
                "error": result.stderr.strip() if result.stderr else None,
                "details": "Server imports and initializes correctly"
            }
            if success:
                print("✅ Server startup test passed")
            else:
                print("❌ Server startup test failed")
                print("Error: %s" % result.stderr)
            return success
        except Exception as e:
            self.results["tests"][test_name] = {"status": "error", "error": str(e)}
            print("❌ Server startup test error: %s" % e)
            return False

    def test_tool_listing(self) -> bool:
        """Test that tools can be listed via the FastMCP 4.x Client."""
        test_name = "tool_listing"
        print("\n=== Testing %s ===" % test_name)
        try:
            import asyncio
            from fastmcp import Client

            async def _list():
                async with Client(self.server_path) as client:
                    return await client.list_tools()

            tools = asyncio.run(_list())
            names = sorted(tool.name for tool in tools)
            output = "Found %d tools\n" % len(names) + "\n".join("  - " + n for n in names)
            success = len(names) > 0
            self.results["tests"][test_name] = {
                "status": "passed" if success else "failed",
                "output": output, "error": None
            }
            if success:
                print("✅ Tool listing test passed")
                print(output)
            else:
                print("❌ Tool listing test failed")
            return success
        except Exception as e:
            self.results["tests"][test_name] = {"status": "error", "error": str(e)}
            print("❌ Tool listing test error: %s" % e)
            return False

    def test_sync_tools(self) -> bool:
        """Test all synchronous tools."""
        test_name = "sync_tools"
        print(f"\n=== Testing {test_name} ===")

        sync_tools = [
            ("search_trna_motifs", {"input_file": str(self.test_files[0])}),
            ("search_ire_motifs", {"input_file": str(self.test_files[0])}),
            ("search_pseudoknot_motifs", {"input_file": str(self.test_files[0])}),
            ("search_hairpin_motifs", {"input_file": str(self.test_files[0])}),
        ]

        all_passed = True
        tool_results = {}

        for tool_name, params in sync_tools:
            print(f"  Testing {tool_name}...")
            result = self.run_tool_test(tool_name, params, timeout=120)
            tool_results[tool_name] = result

            if result["status"] == "success":
                exec_time = result.get("execution_time", 0)
                print(f"    ✅ Passed (time: {exec_time:.2f}s)")
            else:
                print(f"    ❌ Failed: {result.get('error', 'Unknown error')}")
                all_passed = False

        self.results["tests"][test_name] = {
            "status": "passed" if all_passed else "failed",
            "tools_tested": len(sync_tools),
            "tools_passed": sum(1 for r in tool_results.values() if r["status"] == "success"),
            "details": tool_results
        }

        return all_passed

    def test_job_management(self) -> bool:
        """Test job management tools."""
        test_name = "job_management"
        print(f"\n=== Testing {test_name} ===")

        try:
            # Test list_jobs
            list_result = self.run_tool_test("list_jobs", {})

            success = list_result["status"] == "success"

            self.results["tests"][test_name] = {
                "status": "passed" if success else "failed",
                "list_jobs_result": list_result
            }

            if success:
                print("✅ Job management test passed")
            else:
                print("❌ Job management test failed")

            return success

        except Exception as e:
            self.results["tests"][test_name] = {
                "status": "error",
                "error": str(e)
            }
            print(f"❌ Job management test error: {e}")
            return False

    def test_submit_workflow(self) -> bool:
        """Test submit -> status -> result within a single server session.

        Background jobs run in daemon threads inside the server process, so the
        whole workflow must happen while one Client session is open.
        """
        test_name = "submit_workflow"
        print("\n=== Testing %s ===" % test_name)
        try:
            import asyncio
            from fastmcp import Client

            async def _workflow():
                async with Client(self.server_path) as client:
                    sub = await client.call_tool(
                        "submit_batch_trna_search",
                        {"input_files": [str(f) for f in self.test_files[:2]],
                         "descriptor": "trna.general.descr",
                         "job_name": "integration_test"})
                    sub_data = getattr(sub, "data", None) or {}
                    jid = sub_data.get("job_id")
                    if not jid:
                        return {"ok": False, "error": "no job_id", "submit": sub_data}
                    terminal = {"completed", "failed", "cancelled"}
                    st, status_data = None, None
                    deadline = time.time() + 180
                    while time.time() < deadline:
                        s = await client.call_tool("get_job_status", {"job_id": jid})
                        status_data = getattr(s, "data", None) or {}
                        st = status_data.get("status")
                        if st in terminal:
                            break
                        await asyncio.sleep(1)
                    log = getattr(await client.call_tool("get_job_log", {"job_id": jid, "tail": 10}), "data", None)
                    res = getattr(await client.call_tool("get_job_result", {"job_id": jid}), "data", None)
                    return {"ok": st == "completed" and (res or {}).get("status") == "success",
                            "job_id": jid, "terminal": st, "status": status_data,
                            "log": log, "result": res, "submit": sub_data}

            wf = asyncio.run(_workflow())
            self.results["tests"][test_name] = {
                "status": "passed" if wf["ok"] else "failed",
                "job_terminal_status": wf.get("terminal"),
                "details": wf,
            }
            if wf["ok"]:
                print("✅ Submit workflow test passed")
            else:
                print("❌ Submit workflow test failed (%s)" % wf.get("terminal"))
            return wf["ok"]
        except Exception as e:
            self.results["tests"][test_name] = {"status": "error", "error": str(e)}
            print("❌ Submit workflow test error: %s" % e)
            return False

    def run_all_tests(self) -> dict:
        """Run all tests and return results."""
        print("🧪 Starting RNAMotif MCP Integration Tests")
        print("=" * 50)

        # Run tests in order
        tests = [
            self.test_server_startup,
            self.test_tool_listing,
            self.test_sync_tools,
            self.test_job_management,
            self.test_submit_workflow
        ]

        for test_func in tests:
            try:
                test_func()
            except Exception as e:
                print(f"❌ Test {test_func.__name__} crashed: {e}")
                self.results["tests"][test_func.__name__] = {
                    "status": "error",
                    "error": f"Test crashed: {str(e)}"
                }

        # Calculate summary
        total = len(self.results["tests"])
        passed = sum(1 for t in self.results["tests"].values()
                    if t.get("status") == "passed")
        failed = sum(1 for t in self.results["tests"].values()
                    if t.get("status") == "failed")
        errors = sum(1 for t in self.results["tests"].values()
                    if t.get("status") == "error")

        self.results["summary"] = {
            "total_tests": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "pass_rate": f"{passed/total*100:.1f}%" if total > 0 else "N/A",
            "overall_status": "PASSED" if failed == 0 and errors == 0 else "FAILED"
        }

        print("\n" + "=" * 50)
        print("🏁 Test Results Summary")
        print("=" * 50)
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print(f"Errors: {errors}")
        print(f"Pass Rate: {self.results['summary']['pass_rate']}")
        print(f"Overall: {self.results['summary']['overall_status']}")

        return self.results

def main():
    """Main test runner."""
    if len(sys.argv) > 1:
        server_path = sys.argv[1]
    else:
        server_path = "src/server.py"

    try:
        runner = MCPTestRunner(server_path)
        results = runner.run_all_tests()

        # Save results
        report_path = Path("results/integration_test_results.json")
        report_path.write_text(json.dumps(results, indent=2))
        print(f"\n📄 Detailed results saved to: {report_path}")

        # Exit with appropriate code
        if results["summary"]["overall_status"] == "PASSED":
            sys.exit(0)
        else:
            sys.exit(1)

    except Exception as e:
        print(f"💥 Test runner failed: {e}")
        sys.exit(2)

if __name__ == "__main__":
    main()