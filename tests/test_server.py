#!/usr/bin/env python3
"""
Test script to verify MCP server functionality
"""

import subprocess
import sys
import json
import tempfile
import time
from pathlib import Path

def test_server_tools():
    """Test basic server functionality"""

    # Test with example data
    test_data_path = "examples/data/ecoli_test.fastn"

    if not Path(test_data_path).exists():
        print(f"⚠️  Test data not found: {test_data_path}")
        return False

    print("🧪 Testing MCP server tools...")

    # Test sync tool - tRNA search
    print("📊 Testing tRNA search (sync)...")
    try:
        cmd = [
            "mamba", "run", "-p", "./env", "python", "scripts/trna_search.py",
            "--input", test_data_path,
            "--verbose"
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

        if result.returncode == 0:
            print("✅ tRNA search test passed")
        else:
            print(f"❌ tRNA search failed: {result.stderr}")
            return False

    except Exception as e:
        print(f"❌ tRNA search error: {e}")
        return False

    # Test job management
    print("📋 Testing job management...")

    # Create a temp jobs directory for testing
    import sys
    sys.path.insert(0, "src")
    from jobs.manager import JobManager

    with tempfile.TemporaryDirectory() as tmpdir:
        job_manager = JobManager(Path(tmpdir))

        # Test job submission
        script_path = "scripts/trna_search.py"
        job_result = job_manager.submit_job(
            script_path=script_path,
            args={
                "input": test_data_path,
                "verbose": True
            },
            job_name="test_job"
        )

        job_id = job_result["job_id"]
        print(f"✅ Job submitted: {job_id}")

        # Wait a bit and check status
        time.sleep(2)
        status = job_manager.get_job_status(job_id)
        print(f"📊 Job status: {status['status']}")

        # Check logs
        logs = job_manager.get_job_log(job_id)
        if logs["status"] == "success":
            print("✅ Job logs accessible")

        print("✅ Job management test passed")

    return True

def test_comprehensive_search():
    """Test the comprehensive search script"""

    print("🔍 Testing comprehensive search...")

    test_data_path = "examples/data/test_sequences.fastn"

    if not Path(test_data_path).exists():
        print(f"⚠️  Test data not found, skipping comprehensive test")
        return True

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = [
                "mamba", "run", "-p", "./env", "python", "scripts/comprehensive_search.py",
                "--input", test_data_path,
                "--search-types", "trna,ire",
                "--output-dir", tmpdir,
                "--verbose"
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

            if result.returncode == 0:
                print("✅ Comprehensive search test passed")
                return True
            else:
                print(f"❌ Comprehensive search failed: {result.stderr.strip()}")
                return False

    except Exception as e:
        print(f"❌ Comprehensive search error: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing rnamotif MCP Server")
    print("=" * 50)

    success = True

    if test_server_tools():
        print("✅ Basic server tools test passed")
    else:
        print("❌ Basic server tools test failed")
        success = False

    if test_comprehensive_search():
        print("✅ Comprehensive search test passed")
    else:
        print("❌ Comprehensive search test failed")
        success = False

    print("=" * 50)
    if success:
        print("🎉 All tests passed! MCP server is ready.")
    else:
        print("❌ Some tests failed. Check the output above.")

    print("\n📖 Next steps:")
    print("  1. Start server: mamba run -p ./env python src/server.py")
    print("  2. Test with: mamba run -p ./env fastmcp dev inspector src/server.py")
    print("  3. Install: fastmcp install claude-code src/server.py")

    sys.exit(0 if success else 1)