# LUX M3: Colorimetry Engineering Evidence

## Repository baseline

- Repository: `ljrseals-dev/Lux`.
- Initial main SHA: `0c93833e94fe37dd195b9059bc32b83df23ad097` — **VERIFIED** as the newest commit returned by repository-scoped commit search and as one commit ahead of the M2 merge commit.
- M2 merge SHA: `148b2ec9b13b313766d4d11fcf7466f0a64eb91e` — **VERIFIED**; commit exists and is the comparison base.
- Main-to-M2 comparison: main was one commit ahead, zero behind, at initial inspection.
- M2 baseline CI: run #15 / `52736062997`, **VERIFIED SUCCESS** for Python 3.8, 3.12 and 3.13. The inspected Python 3.8 job log reports 34 tests passed.
- M2 baseline functionality is treated as a compatibility contract; no API replacement is intended.

## M3 branch and implementation

- Branch: `lux/m3-complete-colorimetry-engineering`.
- Base SHA: `0c93833e94fe37dd195b9059bc32b83df23ad097`.
- Latest known implementation commit when this evidence was written: `123bfde0c5a514435136e8cd8b7b159677fe87f6`.
- PR: not yet created at time of this evidence update.
- Implemented: revised CIE 1960 signed perpendicular Duv using a finite-difference Planckian-locus tangent; visible-band-only peak normalization in the proprietary match score; weak-spectrum lifting while preserving M2 rejection of extreme absolute values; improved Planck constant and numeric guards; strict reference CSV validation; CSV comparison metadata and SHA-256 reporting; additional regression tests; science, API, user and limitations documentation.
- Existing public function signatures are intended to remain unchanged.

## Verification results

### M2 baseline
- CI run #15 / `52736062997`: **VERIFIED SUCCESS** on Python 3.8, 3.12 and 3.13.
- Inspected Python 3.8 log: 34 tests passed.

### M3 candidate run
- CI run #21 / `52737212612`: **FAILED** on Python 3.8, 3.12 and 3.13.
- The run executed 47 tests in the inspected Python 3.12 job; 46 passed and one existing M2 regression failed.
- Failure: `test_contracts.Contracts.test_bad_spectra_never_green[huge]`. The first M3 scaling implementation normalized an extreme finite input and changed the expected M2 fail-closed result from RED/invalid to GREEN/valid.
- Corrective change: the latest known branch commit restores weak-only scaling and deliberately retains very large absolute inputs so M2 overflow rejection remains in force.
- Corrective change verification: **NOT RUN** at time of writing. The fix must be re-executed by CI before acceptance.

## Scientific provenance

- CMF method: Wyman, Sloan and Shirley (2013) analytic approximation to CIE 1931 2-degree functions.
- Official CIE tabulated dataset included: **NO**.
- Authoritative external CMF comparison: **NOT RUN**; no traceable, license-reviewed reference CSV was supplied.
- Secondary published checks: Illuminant A and equal-energy chromaticity values; these are not full CMF ordinate validation.
- Synthetic tests: blackbody round trips, shaped spectra, monochromatic spectra, scale tests and synthetic CSV cases. These are self-consistency tests, not external scientific validation.
- Reference source-file hash, official dataset version, sampling interval, licensing and maximum table error: **INSUFFICIENT EVIDENCE** until a permitted reference dataset is supplied and compared.

## Not yet verified

- Corrective M3 CI run after the weak-only scaling fix: **NOT RUN**.
- Performance comparison against M2, including import time, CMF evaluation, XYZ integration, CCT/Duv and repeated analysis: **NOT RUN**.
- Memory benchmark: **NOT RUN**.
- Independent falsification by a reviewer who did not implement the changes: **NOT RUN**.
- Python 3.8/3.12/3.13 M3 acceptance: **FAILED** on run #21; corrective rerun pending.
- External authoritative CIE reference comparison: **BLOCKED** pending a traceable, permitted CSV.
- Full fixture spectral-transmission, measured gel filtering, camera compatibility and expanded lighting-intelligence scope: **INSUFFICIENT EVIDENCE**; existing project functions remain heuristic and limited as documented.

## Acceptance state

**IMPLEMENTED — NOT VERIFIED** for the M3 changes described above. The prior M3 CI attempt is **FAILED** and its regression fix is pending a new CI execution. Do not merge. Human acceptance, independent scientific review, complete performance evidence and reference-data provenance remain required.
