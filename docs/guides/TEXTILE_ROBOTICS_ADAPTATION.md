# Textile Robotics Adaptation Notes

This repo is a language-model research project, not an industrial robot control
stack. For textile robotics, reuse only the small mechanisms that map cleanly to
real-time sensing and control.

## Reusable Ideas

1. Fast-weight associative memory

   Use it as a session-local memory for fabric IDs, grasp outcomes, slip events,
   force envelopes, and operator corrections. The goal is not text recall; it is
   contact-state recall:

   ```text
   key   = fabric embedding + gripper pose + tension context
   value = safe force range + slip correction + outcome label
   ```

2. O(1) recurrent state

   Use recurrent state as a bounded-memory estimator for tension, slip, wrinkle
   risk, and contact phase. This is attractive on an edge IPC where a long KV
   cache is not acceptable.

3. Claim discipline

   Keep a matrix of proven/provisional/null claims for robotics too. A control
   claim should not become a sales claim until it has a repeatable benchmark.

## Do Not Reuse Directly

- Orch-OR / consciousness / phi modules
- anesthesia validation
- generic language-model perplexity benchmarks
- heavyweight product narrative around brain-inspired modules

These are not relevant to force control certification or textile quality.

## Proposed Robotics Module

Name: `TextileFastWeightContactMemory`

Inputs:

- fabric/material embedding
- RGB-D or line-scan state embedding
- force/torque vector
- gripper pressure
- current tension
- robot primitive ID

Outputs:

- slip probability prior
- recommended force range
- corrective primitive hint
- confidence score

Safety rule:

The memory output must never command hardware directly. It only proposes
bounded parameters to a conventional impedance/admittance/PLC-supervised
control layer.

## MVP Benchmark

Task: repeated fabric grasp-and-pull on 5 material classes.

Compare:

1. fixed force recipe;
2. recurrent estimator only;
3. recurrent estimator + fast-weight contact memory.

Metrics:

- grasp success rate
- slip rate
- peak tension overshoot
- fabric damage/marking rate
- cycle time
- recovery after material switch

Promotion threshold:

The memory module earns product status only if it improves slip rate or tension
overshoot by at least 15% without increasing damage or violating cycle-time
limits.
