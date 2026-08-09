# Engineering Gates

This first hardening pass adds standard repository gates without rewriting the
research code path.

## Local Setup

```bash
pip install -e ".[dev]"
```

For CI or CPU-only smoke runs, install the CPU torch wheel first:

```bash
python -m pip install --index-url https://download.pytorch.org/whl/cpu "torch>=2.0.0"
python -m pip install -e ".[dev]"
```

## Checks

```bash
ruff check .
mypy scripts/run_claim_matrix.py scripts/inventory_artifacts.py scripts/download_artifacts.py --ignore-missing-imports --follow-imports=silent
python scripts/run_claim_matrix.py --suite validate --list
python scripts/run_claim_matrix.py --suite smoke
```

Ruff is intentionally configured as a safety gate only in this pass. Import
sorting and formatting should land in a dedicated cleanup PR to avoid obscuring
behavioral changes.

## Why Mypy Is Script-Only For Now

Package-wide mypy is valuable, but the current core package still has an
existing type debt baseline. See `docs/TYPECHECK_BASELINE.md`.

The first CI gate therefore checks new engineering scripts. Tighten the target
module by module once the baseline is reduced.

## Related Docs

- `docs/ARTIFACT_MIGRATION.md`
- `docs/PRODUCT_LINE_CONTRACT.md`
- `docs/guides/TEXTILE_ROBOTICS_ADAPTATION.md`
- `benchmarks/claims_matrix.json`
