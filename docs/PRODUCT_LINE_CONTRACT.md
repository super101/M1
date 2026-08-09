# Product Line Contract

The codebase should expose two narrow, separately testable product lines. This
contract is a maintainer-facing guardrail so new features do not blur claims.

## M-Series: Hybrid Adapter

Purpose: preserve base-model quality while adding explicit associative state.

Default path:

1. Load a frozen HuggingFace causal LM.
2. Attach MT residual adapters only on selected layers.
3. Optionally attach LoRA for ordinary adaptation.
4. Enable streaming state only when the caller needs cross-window/session memory.

Allowed claims:

- Cross-window and cross-session associative recall through fast-weight state.
- Base capability is approximately preserved when the adapter is identity-like or trained safely.

Disallowed claims:

- No O(1) memory claim, because attention KV cache remains present.
- No PPL win over LoRA unless a new attribution benchmark proves it.

Minimum reproducible path:

```bash
python scripts/run_claim_matrix.py --suite smoke
```

## O-Series: Attention-Free Recurrent Replacement

Purpose: edge/streaming inference where KV-cache growth is unacceptable.

Default path:

1. Convert all attention blocks to recurrent mixers.
2. Disable `use_cache`.
3. Distill from an M-series or Transformer teacher.
4. Measure quality loss and constant-state memory separately.

Allowed claims:

- Constant-size recurrent inference state.
- No KV-cache growth when every attention layer is replaced.

Disallowed claims:

- Teacher parity until distillation metrics show it.
- General benchmark competitiveness unless evaluated against current baselines.

## Research Modules

The following stay behind explicit flags and out of the default product path
unless a benchmark matrix entry promotes them:

- Orch-OR / phi / anesthesia modules
- predictive coding heads
- competitive GWTB
- rhythm gates
- Hebbian regularizers
- top-down modulation
- physics/consciousness-inspired auxiliary heads

Promotion rule: a module can move into a default recipe only when it has:

1. a positive result in `RESULTS.md`;
2. a row in `benchmarks/claims_matrix.json`;
3. a smoke test in CI;
4. a full benchmark command for scheduled GPU reproduction.
