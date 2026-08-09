# Typecheck Baseline

The repository is not yet clean under package-wide mypy.

Current first-pass policy:

1. CI runs mypy on newly added engineering scripts.
2. Core package type cleanup is tracked as a staged refactor, not bundled into
   the repository-hardening PR.
3. Package-wide mypy should become blocking only after errors are burned down
   module by module.

Local command used for the baseline:

```bash
mypy mt_lnn --ignore-missing-imports --follow-imports=silent
```

Observed result on 2026-08-09: 76 errors across 23 files.

Recommended burn-down order:

1. `mt_lnn/model.py`, `mt_lnn/mt_lnn_layer.py`, `mt_lnn/llama_adapter.py`
2. state/cache modules: `streaming.py`, `capsule.py`, `memory.py`
3. optional research modules currently marked not wired or inert
4. visualization/server glue

Do not hide these errors with a blanket `ignore_errors = true`; keep the
baseline visible and reduce it deliberately.
