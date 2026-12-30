# Lux M3 — Performance evidence

**Status:** VERIFIED for two same-runner comparisons; not a universal performance claim.

See [M2/M3 benchmark report](../../benchmarks/results/M2-M3-2026-12-30.md).

- Benchmark run #17 / `52747278291`, artifact #`18239122403`.
- Repeat benchmark run #18 / `52747403815`, artifact #`18237809619`.
- M2 baseline commit: `148b2ec9b13b313766d4d11fcf7466f0a64eb91e`.
- Candidate source commit: `d6f366b5c9d306df6c5e1ec79d1176bb537a4249`.
- Same Ubuntu 22.04.5 runner family, x86_64, 4 vCPU, Python 3.12.16.
- Seven repetitions, one warm-up, medians; unique-spectrum tests included.

Consistent results across both runs:
- Import: approximately 48–49 ms M2 → 16–17 ms M3.
- XYZ integration: approximately 0.121 ms → 0.042–0.078 ms.
- Repeated CCT/Duv: 0.149 ms M2 → 0.074–0.146 ms M3.
- Unique CCT/Duv: 0.162–0.164 ms M2 → 0.675–0.810 ms M3 (regression).
- CMF evaluation: 7.77–7.80 ms M2 → 9.50–9.97 ms M3 (regression).
- Full analysis, repeated: 0.352–0.357 ms M2 → 0.366–0.375 ms M3.
- Full analysis, unique: 0.373–0.383 ms M2 → 0.967–0.977 ms M3 (regression).
- Flicker: approximately parity.
- Peak RSS: M3 +1.5–3.3%.

No overall performance gain is claimed. Unique-spectrum CCT/analysis and CMF evaluation remain slower and are candidates for further optimization. Gel and fixture comparison have no M2 equivalent and are NOT COMPARABLE.

Independent falsification is a separate acceptance gate and is NOT RUN.
