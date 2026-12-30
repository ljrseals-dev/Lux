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
- Latest source-code commit tested by CI: `a63cf0dfa8c27dd55abfbb7416f0ae3152a8c8b7`.
- Latest PR head: `5170b634960471992eda997c4f00d5e27d0ff4e8` (the only change after the tested source-code commit is this evidence-document refresh).
- PR #3: https://github.com/ljrseals-dev/Lux/pull/3 — open, draft, not merged.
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
- Corrective change verification: **VERIFIED SUCCESS** in CI run #31 / `52737585142` on Python 3.8, 3.12 and 3.13. Each matrix job completed package installation and `python -m unittest discover -s tests -v`; the inspected Python 3.8 and 3.12 logs each report 47 tests passed.

## Scientific provenance

- CMF method: Wyman, Sloan and Shirley (2013) analytic approximation to CIE 1931 2-degree functions.
- Official CIE tabulated dataset included: **NO**.
- Authoritative external CMF comparison: **NOT RUN**; no traceable, license-reviewed reference CSV was supplied.
- Secondary published checks: Illuminant A and equal-energy chromaticity values; these are not full CMF ordinate validation.
- Synthetic tests: blackbody round trips, shaped spectra, monochromatic spectra, scale tests and synthetic CSV cases. These are self-consistency tests, not external scientific validation.
- Reference source-file hash, official dataset version, sampling interval, licensing and maximum table error: **INSUFFICIENT EVIDENCE** until a permitted reference dataset is supplied and compared.

## Not yet verified

- Corrective M3 CI run after the weak-only scaling fix: **VERIFIED SUCCESS**, run #31 / `52737585142`, all three Python matrix jobs. Each job completed package installation and unittest discovery successfully; the inspected Python 3.8 and 3.12 logs each report 47 tests passed. The tested source-code tree is `a63cf0dfa8c27dd55abfbb7416f0ae3152a8c8b7`; the only subsequent commit before current PR head `5170b634960471992eda997c4f00d5e27d0ff4e8` changes this evidence document.
- Performance comparison against M2, including import time, CMF evaluation, XYZ integration, CCT/Duv and repeated analysis: **NOT RUN**.
- Memory benchmark: **NOT RUN**.
- Independent falsification by a reviewer who did not implement the changes: **NOT RUN**.
- Python 3.8/3.12/3.13 M3 test execution: **VERIFIED SUCCESS** on run #31 after the fix. This verifies the current tested slice, not completion of all M3 scope.
- External authoritative CIE reference comparison: **BLOCKED** pending a traceable, permitted CSV.
- Full fixture spectral-transmission, measured gel filtering, camera compatibility and expanded lighting-intelligence scope: **INSUFFICIENT EVIDENCE**; existing project functions remain heuristic and limited as documented.

## Acceptance state

**IMPLEMENTED — VERIFIED** for the M3 colorimetry/CSV source-code slice described above by CI run #31. The earlier M3 attempt #21 was **FAILED** due to an identified M2 regression; the corrected implementation now passes the existing matrix. PR #3 remains open and draft. This is not full M3 completion. Do not merge. Human acceptance, independent scientific review, performance evidence, authoritative reference-data comparison and the remaining lighting-intelligence scope remain required.
