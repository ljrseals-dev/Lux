# Lux M2/M3 benchmark procedure

The workflow compares the M2 merge baseline `148b2ec9b13b313766d4d11fcf7466f0a64eb91e` with the candidate source on the same Ubuntu 22.04 runner and Python 3.12 interpreter.

It records:
- Import startup median.
- CMF evaluation.
- XYZ integration.
- CCT/Duv.
- Full analysis.
- Flicker metrics.
- Measured gel filtering where implemented.
- Fixture comparison where implemented.
- Peak resident memory where available.

The runner performs one warm-up per operation, repeats each measurement seven times and records median milliseconds per call, individual repeat measurements, Python/platform/CPU metadata and the exact source roots. The JSON files are uploaded as the `lux-m2-m3-benchmark-results` workflow artifact.

Run locally:

```sh
python benchmarks/measure.py --source-root /path/to/lux-checkout --output results.json
python benchmarks/compare.py --baseline m2.json --candidate candidate.json --output comparison.json
```

Benchmark outputs are environment-specific. A speedup ratio is not a universal performance claim. The M2 baseline and candidate must use the same runner and Python version for a meaningful comparison. Missing features are reported as NOT IMPLEMENTED, not zero-time operations.


## Optimization follow-up

The first M2/M3 benchmark run exposed a substantial CCT/Duv regression caused by repeatedly recomputing the same wavelength-grid CMF integration weights. The implementation now caches the exact linear midpoint-integration weights by wavelength grid. This preserves the existing midpoint method while reducing repeated integration work. A new benchmark run is required to measure the change; do not infer an improvement from the implementation alone.


The harness also reports repeated-spectrum and unique-spectrum CCT/Duv and full-analysis timings separately. Repeated-spectrum timing benefits from bounded caches; unique-spectrum timing estimates first-use work for distinct inputs and must be reviewed alongside the warm-cache values.


The current Planckian refinement uses a bounded 16-iteration golden-section search with a narrowly bounded 0.05 K endpoint tolerance. The regression suite verifies the 1000 K and 20000 K boundaries; benchmark results must be read together with the unique-spectrum CCT measurement.


The spectral similarity score now integrates piecewise-linear SPD area directly into the eight 400–700 nm bands, splitting intervals at band boundaries. This is mathematically equivalent to integrating the linear SPD over each band and avoids oversampling every interval into 1 nm midpoint bins. The score remains proprietary and is not a standardized rendering metric.

The direct band integrator retains the existing maximum spectral-gap validation and rejects gaps greater than 2000 nm, preserving the prior API failure contract.

The band integrator computes its peak only from the clipped 400–700 nm segments, then normalizes before area accumulation. This preserves extreme finite-power stability and prevents out-of-band peaks from affecting the score.
