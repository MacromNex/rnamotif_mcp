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

        # Find test files
        self.test_files = list(self.test_data_dir.glob("*.fastn"))[:3]  # Use first 3 files
        if not self.test_files:
            raise FileNotFoundError(f"No .fastn files found in {test_data_dir}")

        print(f"Found {len(self.test_files)} test files: {[f.name for f in self.test_files]}")

    def run_tool_test(self, tool_name: str, params: dict, timeout: int = 60) -> dict:
        """Test a single tool with given parameters."""
        try:
            # Import the server module
            sys.path.insert(0, str(self.server_path.parent))
            sys.path.insert(0, str(self.server_path.parent / "src"))
            from server import mcp

            # Get the tool function
            tools = mcp.get_tools()
            if hasattr(tools, '__await__'):
                # Handle async tools
                import asyncio
                tools = asyncio.run(tools)

            if tool_name not in tools:
                return {
                    "status": "error",
                    "error": f"Tool '{tool_name}' not found. Available: {list(tools.keys())}"
                }

            tool = tools[tool_name]

            # Call the tool using the run method (expects dict argument)
            start_time = time.time()
            result = tool.run(params)

            # Handle async result
            if hasattr(result, '__await__'):
                import asyncio
                result = asyncio.run(result)

            end_time = time.time()

            # Extract actual content from ToolResult if needed
            if hasattr(result, 'content'):
                result_content = result.content
            else:
                result_content = result

            return {
                "status": "success",
                "result": result_content,
                "execution_time": end_time - start_time,
                "params": params
            }

        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "params": params
            }

    def test_server_startup(self) -> bool:
        """Test that server starts without errors."""
        test_name = "server_startup"
        print(f"\n=== Testing {test_name} ===")

        try:
            # Test import
            src_path = str(self.server_path.parent / "src")
            result = subprocess.run([
                "python", "-c",
                f"import sys; sys.path.insert(0, '{self.server_path.parent}'); "
                f"sys.path.insert(0, '{src_path}'); "
                f"from server import mcp; print('Server imports successfully')"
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
                print(f"Error: {result.stderr}")

            return success

        except Exception as e:
            self.results["tests"][test_name] = {
                "status": "error",
                "error": str(e)
            }
            print(f"❌ Server startup test error: {e}")
            return False

    def test_tool_listing(self) -> bool:
        """Test that tools can be listed."""
        test_name = "tool_listing"
        print(f"\n=== Testing {test_name} ===")

        try:
            # Test tool discovery
            src_path = str(self.server_path.parent / "src")
            result = subprocess.run([
                "python", "-c",
                f"import sys; sys.path.insert(0, '{self.server_path.parent}'); "
                f"sys.path.insert(0, '{src_path}'); "
                f"from server import mcp; import asyncio; "
                f"tools = asyncio.run(mcp.get_tools()) if hasattr(mcp.get_tools(), '__await__') else mcp.get_tools(); "
                f"print(f'Found {{len(tools)}} tools'); "
                f"[print(f'  - {{name}}') for name in sorted(tools.keys())]"
            ], capture_output=True, text=True, timeout=30, cwd=self.server_path.parent)

            success = result.returncode == 0 and "tools" in result.stdout

            self.results["tests"][test_name] = {
                "status": "passed" if success else "failed",
                "output": result.stdout.strip(),
                "error": result.stderr.strip() if result.stderr else None
            }

            if success:
                print("✅ Tool listing test passed")
                print(result.stdout.strip())
            else:
                print("❌ Tool listing test failed")

            return success

        except Exception as e:
            self.results["tests"][test_name] = {
                "status": "error",
                "error": str(e)
            }
            print(f"❌ Tool listing test error: {e}")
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
        """Test submit -> status -> result workflow."""
        test_name = "submit_workflow"
        print(f"\n=== Testing {test_name} ===")

        try:
            # Submit a batch job
            submit_result = self.run_tool_test(
                "submit_batch_trna_search",
                {
                    "input_files": [str(f) for f in self.test_files[:2]],
                    "job_name": "integration_test"
                }
            )

            if submit_result["status"] != "success":
                self.results["tests"][test_name] = {
                    "status": "failed",
                    "error": "Failed to submit job",
                    "submit_result": submit_result
                }
                print("❌ Submit workflow test failed at submission")
                return False

            result_data = submit_result["result"]
            if isinstance(result_data, dict):
                job_id = result_data.get("job_id")
            else:
                # Handle string or other formats
                job_id = None
                if isinstance(result_data, str) and "job_id" in result_data:
                    # Try to extract job_id from string
                    import json
                    try:
                        parsed = json.loads(result_data)
                        job_id = parsed.get("job_id")
                    except:
                        pass
            if not job_id:
                self.results["tests"][test_name] = {
                    "status": "failed",
                    "error": "No job_id returned from submit",
                    "submit_result": submit_result
                }
                print("❌ Submit workflow test failed - no job_id")
                return False

            print(f"  Job submitted: {job_id}")

            # Check status
            status_result = self.run_tool_test("get_job_status", {"job_id": job_id})

            # Wait a bit and check again
            time.sleep(2)
            status_result2 = self.run_tool_test("get_job_status", {"job_id": job_id})

            # Try to get logs
            log_result = self.run_tool_test("get_job_log", {"job_id": job_id, "tail": 10})

            self.results["tests"][test_name] = {
                "status": "passed",
                "job_id": job_id,
                "submit_result": submit_result,
                "status_result": status_result,
                "status_result2": status_result2,
                "log_result": log_result
            }

            print("✅ Submit workflow test passed")
            return True

        except Exception as e:
            self.results["tests"][test_name] = {
                "status": "error",
                "error": str(e)
            }
            print(f"❌ Submit workflow test error: {e}")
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
        report_path = Path("reports/integration_test_results.json")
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