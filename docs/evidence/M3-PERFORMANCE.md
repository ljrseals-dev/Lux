# Lux M3 — Performance evidence

**Status:** VERIFIED for the measured workflow and environment; not a universal performance claim.

See [M2/M3 benchmark report](../../benchmarks/results/M2-M3-2026-12-30.md).

- Benchmark workflow run #17 / `52747278291`.
- Artifact #`18239122403`, SHA-256 `3cf7a3821286b4b9698ed5942ff6197e8ffe638f6b338556ad185f1c61cc2e73`.
- M2 baseline commit: `148b2ec9b13b313766d4d11fcf7466f0a64eb91e`.
- Candidate commit: `d6f366b5c9d306df6c5e1ec79d1176bb537a4249`.
- Same Ubuntu 22.04.5 runner, x86_64, 4 vCPU, Python 3.12.16.
- Seven repetitions, one warm-up, medians; unique-spectrum tests included.

Key results:
- Import: 48.115 ms M2 → 16.328 ms M3.
- XYZ integration: 0.1201 ms → 0.0779 ms.
- Repeated CCT/Duv: 0.1494 ms → 0.1459 ms.
- Unique CCT/Duv: 0.1619 ms → 0.8097 ms (regression).
- CMF evaluation: 7.805 ms → 9.973 ms (regression).
- Full analysis, repeated: 0.3516 ms → 0.3753 ms.
- Full analysis, unique: 0.3726 ms → 0.9766 ms (regression).
- Flicker: 0.0792 ms → 0.0822 ms.
- Peak RSS: 18,816 KiB → 19,432 KiB (+3.3%).

No overall performance gain is claimed. Unique-spectrum CCT/analysis and CMF evaluation remain slower and are candidates for further optimization. Gel and fixture comparisons have no M2 equivalent and are NOT COMPARABLE.

Independent falsification is a separate acceptance gate and is NOT RUN.
