# Artifact Migration Plan

This repository currently tracks research artifacts that are useful for
reproduction but unhealthy for long-term Git history: checkpoints, datasets,
notebooks, JSONL traces, benchmark logs, figures, and compiled papers.

The safe migration plan is staged:

1. Inventory tracked artifacts.
2. Upload large artifacts to Hugging Face Hub, DVC remote, Git LFS, or object storage.
3. Fill `artifacts_manifest.json` from `artifacts_manifest.example.json`.
4. Verify downloads with checksums.
5. Remove large files from the active branch with `git rm --cached`.
6. Clean historical blobs only after maintainers agree on a history rewrite.

## Read-only Inventory

```bash
python scripts/inventory_artifacts.py --min-kb 100 --json artifacts_inventory.json
```

## Download Contract

```bash
cp artifacts_manifest.example.json artifacts_manifest.json
python scripts/download_artifacts.py --manifest artifacts_manifest.json --dry-run
python scripts/download_artifacts.py --manifest artifacts_manifest.json
```

## Default Policy

Keep in Git:

- source code
- tests
- small fixtures
- benchmark definitions
- result tables in Markdown/JSON
- scripts that regenerate artifacts

Move out of Git:

- `checkpoints/**/*.pt`
- `data/**/*.parquet`
- raw datasets
- `*.log`
- large `*.jsonl` traces
- generated notebooks
- bulky media that can be regenerated

## Do Not Rewrite History Casually

History cleanup with `git filter-repo` or BFG is disruptive for forks and open
pull requests. Do it only after the artifact manifest is complete and all
collaborators have been warned.
