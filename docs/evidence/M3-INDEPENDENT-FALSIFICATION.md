# Lux M3 — Independent Falsification Status

**Work order:** `LUX-M3-FAL-011`  
**Status:** NOT RUN  
**Reviewer independence:** NOT ESTABLISHED

## Required independent reviewer attacks

The reviewer must not have authored the relevant implementation.

1. CMF approximation ordinates against an authoritative, traceable, permitted CIE 1931 2-degree dataset.
2. XYZ integration using independently implemented numerical integration and hand-checkable spectra.
3. xy, CIE 1960 UCS and CIE 1976 u'v' transformations.
4. Planckian locus, nearest-point refinement and CCT boundaries.
5. Signed Duv geometry for perturbations on both sides of the locus.
6. Irregular/sparse/duplicate/missing spectral measurements and numerical extremes.
7. Gel transmission at knots and between knots, coverage, stacked profiles and no-extrapolation behavior.
8. Fixture provenance, uncertainty, unknown values, JSON round trips and spectral similarity.
9. Flicker DC, sinusoidal, square, multi-tone, short-record and aliased waveforms.
10. Camera shutter/frame-rate calculations and unknown sensor readout behavior.
11. Recommendation evidence basis, confidence and missing-measurement handling.
12. API compatibility, offline operation and performance claims.

## Required counterexample record

For every finding, record:
- Reviewer and independence statement.
- Source commit SHA.
- Minimal input.
- Independent expected result and derivation.
- Actual output.
- Error magnitude or behavioral mismatch.
- Severity and user impact.
- Resolution commit.
- Retest command and output.

## Current limitations

- The Wyman–Sloan–Shirley CMF remains an analytic approximation; official table conformance is not established.
- The benchmark workflow provides reproducible performance evidence but is not scientific falsification.
- Existing unit tests and synthetic examples do not substitute for an independent reviewer.
- No reviewer approval is claimed by this document.

The acceptance gate remains NOT RUN until an independent reviewer produces the required reproducible report.
