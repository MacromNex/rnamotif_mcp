# RNAMotif MCP

**RNA secondary-structure motif search with RNAMotif via Docker**

An MCP (Model Context Protocol) server for RNAMotif, a descriptor-based search engine that finds RNA secondary-structure patterns in nucleotide sequences. RNAMotif (`rnamotif`, `rmfmt`, `rmprune`, `rm2ct`) is compiled from source in the image:
- Search for tRNA cloverleaf structures
- Search for Iron Response Element (IRE) stem-loops with scoring
- Detect pseudoknots with crossing base pairs
- Find hairpins with stem and loop regions
- Format, prune, and convert search results (rmfmt, rmprune, rm2ct)
- Background job submission and tracking for larger searches

## Quick Start with Docker

### Approach 1: Pull Pre-built Image from GitHub
```bash
docker pull ghcr.io/macromnex/rnamotif_mcp:latest
claude mcp add rnamotif -- docker run -i --rm --user `id -u`:`id -g` -v `pwd`:`pwd` ghcr.io/macromnex/rnamotif_mcp:latest
```

### Approach 2: Build Docker Image Locally
```bash
git clone https://github.com/MacromNex/rnamotif_mcp.git
cd rnamotif_mcp
docker build -t rnamotif_mcp:latest .
claude mcp add rnamotif -- docker run -i --rm --user `id -u`:`id -g` -v `pwd`:`pwd` rnamotif_mcp:latest
```

**Note:** Run from your project directory; `` `pwd` `` is mounted so the server can read your inputs and write outputs.
Use absolute paths under that directory for input and output files.

The image compiles RNAMotif (rnamotif, rmfmt, rmprune, rm2ct) from source; no GPU is needed.

**Requirements:**
- Docker
- Claude Code installed

**About the Docker Flags:**
- `-i` — Interactive mode for Claude Code
- `--rm` — Automatically remove container after exit
- `` --user `id -u`:`id -g` `` — Runs the container as your current user, so output files are owned by you (not root)
- `-v` — Mounts your project directory so the container can access your data

---

## Verify Installation

After adding the MCP server, you can verify it's working:

```bash
# List registered MCP servers
claude mcp list

# You should see 'rnamotif' in the output
```

In Claude Code, you can now use all 15 RNAMotif tools:
- `search_trna_motifs` — Search for tRNA cloverleaf structure motifs in RNA sequences
- `search_ire_motifs` — Search for Iron Response Element (IRE) stem-loop motifs with scoring
- `search_pseudoknot_motifs` — Search for pseudoknot structures with crossing base pairs
- `search_hairpin_motifs` — Search for hairpin structures with stem and loop regions
- `format_search_results` — Format and process search results using rmfmt, rmprune, or rm2ct
- `submit_batch_trna_search` — Submit batch tRNA motif search for multiple files
- `submit_batch_ire_search` — Submit batch IRE motif search for multiple files
- `submit_batch_pseudoknot_search` — Submit batch pseudoknot search for multiple files
- `submit_batch_hairpin_search` — Submit batch hairpin search for multiple files
- `submit_comprehensive_motif_search` — Submit a comprehensive motif search combining all search types
- `get_job_status` — Get the status of a submitted job
- `get_job_result` — Get the results of a completed job
- `get_job_log` — Get log output from a running or completed job
- `cancel_job` — Cancel a running job
- `list_jobs` — List all submitted jobs

---

## Next Steps

- **Detailed documentation**: See [detail.md](detail.md) for comprehensive guides on:
  - Local conda environment setup (alternative to Docker)
  - Standalone search and formatting scripts
  - Full tool reference and example prompts
  - Demo data (example sequences and descriptor files) and configuration files
  - Performance notes and development

---

## Usage Examples

Once registered, you can use the RNAMotif tools directly in Claude Code. Here are some common workflows:

### Example 1: tRNA Cloverleaf Search

```
I have genomic sequences in /path/to/genome.fastn. Use search_trna_motifs with the default trna.descr descriptor, save the matches to /path/to/results/trna_hits.txt, and list the sequence IDs and positions of the hits.
```

### Example 2: Scored IRE Search

```
Use search_ire_motifs on /path/to/utr_sequences.fastn with min_score 2.0 and max_results 20, save results to /path/to/results/ire_hits.txt, and show me the top-scoring IRE candidates.
```

### Example 3: Pseudoknots and Hairpins

```
Run search_pseudoknot_motifs (pk_type pk1) and search_hairpin_motifs (hairpin_type bulge) on /path/to/sequences.fastn, saving each to /path/to/results/. Then use format_search_results with rmfmt to produce a readable view of the pseudoknot hits.
```

---

## Troubleshooting

**Docker not found?**
```bash
docker --version  # Install Docker if missing
```

**Claude Code not found?**
```bash
# Install Claude Code
npm install -g @anthropic-ai/claude-code
```

**`submit_batch_*_search` jobs fail with "the following arguments are required: --input/-i"?**
- Known limitation: the four batch tools pass arguments the scripts do not accept. Call the synchronous `search_*` tools once per file instead.

**`submit_comprehensive_motif_search` result fails with "Is a directory"?**
- Known limitation: the search runs, but its results are written to a folder inside the container's job directory that `get_job_result` cannot read. Use the synchronous `search_*` tools instead.

**tRNA match count looks too high?**
- `search_trna_motifs` counts FASTA header lines as matches, so `num_matches` is roughly double the real number of hits. Count the hit lines in the saved output instead.

---

## License

Based on [RNAMotif](https://github.com/dacase/rnamotif) — GPL-2.0
