# Manual Test Prompts for RNAMotif MCP Server

These prompts can be used directly in Claude Code to test the RNAMotif MCP server functionality.

## Prerequisites

Ensure the server is installed:
```bash
claude mcp list
# Should show: rnamotif: /path/to/rnamotif_mcp/env/bin/python /path/to/rnamotif_mcp/src/server.py - ✓ Connected
```

## Tool Discovery Tests

### Prompt 1: List Available Tools
```
What tools do you have available from rnamotif? Please list all the tools with brief descriptions.
```

**Expected Response:** Should list 15 tools including sync tools (search_*) and async tools (submit_*, get_job_*, etc.)

### Prompt 2: Get Tool Details
```
Can you explain how to use the search_trna_motifs tool? What parameters does it accept and what does it return?
```

**Expected Response:** Should provide detailed explanation of parameters, defaults, and return format.

## Sync Tool Tests (Fast Operations)

### Prompt 3: Basic tRNA Search
```
Use the search_trna_motifs tool to analyze the file examples/data/ecoli_test.fastn and show me the results.
```

**Expected Response:** Should execute quickly (~8 seconds) and return search results with status: "success".

### Prompt 4: IRE Search with Scoring
```
Search for Iron Response Element (IRE) motifs in examples/data/ecoli_small.fastn with a minimum score of 0.3 and maximum 10 results.
```

**Expected Response:** Should use search_ire_motifs tool with appropriate parameters and return scored results.

### Prompt 5: Pseudoknot Analysis
```
Run pseudoknot motif search on examples/data/ecoli_test.fastn using pk_type="pk1" and enable verbose output.
```

**Expected Response:** Should use search_pseudoknot_motifs and return structural analysis.

### Prompt 6: Hairpin Structure Search
```
Search for hairpin structures in examples/data/ecoli_small.fastn using hairpin_type="bulge".
```

**Expected Response:** Should use search_hairpin_motifs and return hairpin analysis.

### Prompt 7: Format Results
```
If I have RNAMotif output file "results.txt", how would I format it using rmfmt for viewing? Show me an example.
```

**Expected Response:** Should explain format_search_results tool usage.

## Job Management Tests

### Prompt 8: List Current Jobs
```
What jobs are currently running or have been submitted? Use the job management tools to check.
```

**Expected Response:** Should use list_jobs tool and show current job status.

### Prompt 9: Check Job Status
```
If I have a job with ID "abc123", how would I check its status and get logs?
```

**Expected Response:** Should explain get_job_status and get_job_log usage.

## Submit API Tests (Long-Running Tasks)

### Prompt 10: Submit Batch tRNA Search
```
I want to analyze multiple files for tRNA motifs in batch. Submit a job to process examples/data/ecoli_test.fastn and examples/data/ecoli_small.fastn using the batch tRNA search.
```

**Expected Response:** Should use submit_batch_trna_search and return a job_id for tracking.

### Prompt 11: Monitor Submitted Job
```
After submitting the batch job from the previous prompt, check its status and show me any available logs.
```

**Expected Response:** Should use the job_id from previous response to check status with get_job_status and get_job_log.

### Prompt 12: Comprehensive Analysis
```
Submit a comprehensive motif search for examples/data/ecoli_test.fastn that includes tRNA, IRE, pseudoknot, and hairpin searches all in one job.
```

**Expected Response:** Should use submit_comprehensive_motif_search with all search types.

## Batch Processing Tests

### Prompt 13: Multiple File IRE Analysis
```
Run IRE motif search in batch mode for these files: examples/data/ecoli_test.fastn, examples/data/ecoli_small.fastn with min_score=0.2.
```

**Expected Response:** Should use submit_batch_ire_search with the file list.

### Prompt 14: Batch Pseudoknot Search
```
Submit a batch job to search for pseudoknot structures in multiple files using pk_type="pk1".
```

**Expected Response:** Should use submit_batch_pseudoknot_search.

## Error Handling Tests

### Prompt 15: Invalid File Path
```
Try to run search_trna_motifs on a non-existent file "/fake/path/not_real.fastn".
```

**Expected Response:** Should return error status with "File not found" message.

### Prompt 16: Invalid Parameters
```
Run search_ire_motifs with min_score=2.0 (invalid, should be 0.0-1.0).
```

**Expected Response:** Should return appropriate error message for invalid parameter range.

### Prompt 17: Invalid Job ID
```
Check the status of job ID "invalid_job_123".
```

**Expected Response:** Should return error message about job not found.

## End-to-End Scenarios

### Prompt 18: Complete Analysis Pipeline
```
I have an RNA sequence file at examples/data/ecoli_test.fastn. Please:
1. First, search for tRNA motifs
2. Then search for IRE elements with min_score=0.5
3. Finally, analyze any pseudoknot structures
4. Summarize all the findings
```

**Expected Response:** Should execute all three searches sequentially and provide a comprehensive summary.

### Prompt 19: Batch Processing Workflow
```
I need to process multiple RNA files for publication. Submit batch jobs for:
1. tRNA analysis on examples/data/ecoli_test.fastn and examples/data/ecoli_small.fastn
2. Check the job status every 30 seconds until complete
3. Once done, show me a summary of all results
```

**Expected Response:** Should submit batch job, monitor progress, and provide final results.

### Prompt 20: Comparative Analysis
```
Compare the tRNA motifs found in examples/data/ecoli_test.fastn vs examples/data/ecoli_small.fastn. Run both searches and highlight the differences.
```

**Expected Response:** Should run both searches and provide comparative analysis.

## Performance Validation

### Prompt 21: Speed Test
```
Time how long it takes to run search_trna_motifs on examples/data/ecoli_test.fastn. Is this within the expected ~10 second range for sync tools?
```

**Expected Response:** Should complete quickly and report execution time.

### Prompt 22: Large File Handling
```
What's the difference between running search_trna_motifs directly vs using submit_batch_trna_search for the same file? When should I use each approach?
```

**Expected Response:** Should explain the difference between sync and async approaches.

## Integration Validation

### Prompt 23: Tool Chaining
```
Run search_ire_motifs on examples/data/ecoli_test.fastn, then use format_search_results to format the output for publication.
```

**Expected Response:** Should chain the tools together and show formatted results.

### Prompt 24: Resource Management
```
Check if there are any running jobs, cancel any that are still pending, and then submit a fresh comprehensive analysis.
```

**Expected Response:** Should use job management tools and then submit new analysis.

## Success Criteria

For each prompt:
- ✅ **Tool Discovery:** Correct tool identified and used
- ✅ **Parameter Handling:** Appropriate parameters passed
- ✅ **Execution:** Tool executes without errors
- ✅ **Response Format:** Results returned in expected format
- ✅ **Error Handling:** Appropriate error messages for invalid inputs
- ✅ **Performance:** Sync tools complete < 30 seconds
- ✅ **Job Management:** Submit tools return job_id, status tools work
- ✅ **Resource Management:** No resource leaks or hanging processes

## Testing Notes

- **File Availability:** Ensure examples/data/*.fastn files exist before testing
- **Job Directory:** Check that jobs/ directory is writable
- **Dependencies:** Verify all Python packages are installed in the environment
- **Timeouts:** Sync tools should complete quickly; async jobs may take longer
- **Error Recovery:** Test error scenarios to ensure graceful handling

## Quick Verification Commands

```bash
# Check server health
claude mcp list | grep rnamotif

# Verify test files exist
ls -la examples/data/*.fastn

# Check job directory
ls -la jobs/

# Test basic import
python -c "from src.server import mcp; print('Server OK')"
```