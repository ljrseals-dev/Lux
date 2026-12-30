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
- PR head SHA is tracked in the live PR metadata; commits after the tested source-code commit are evidence-document-only updates.
- PR #3: https://github.com/ljrseals-dev/Lux/pull/3 — subsequently merged on 2026-12-30 as `82380c7d89f283fb1ee7222debc61ea59e07f8bb`; the earlier draft/open wording below is historical and is superseded by the post-merge record.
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

- Corrective M3 CI run after the weak-only scaling fix: **VERIFIED SUCCESS**, run #31 / `52737585142`, all three Python matrix jobs. Each job completed package installation and unittest discovery successfully; the inspected Python 3.8 and 3.12 logs each report 47 tests passed. The tested source-code tree is `a63cf0dfa8c27dd55abfbb7416f0ae3152a8c8b7`; subsequent commits before the live PR head change only this evidence document.
- Performance comparison against M2, including import time, CMF evaluation, XYZ integration, CCT/Duv and repeated analysis: **NOT RUN**.
- Memory benchmark: **NOT RUN**.
- Independent falsification by a reviewer who did not implement the changes: **NOT RUN**.
- Python 3.8/3.12/3.13 M3 test execution: **VERIFIED SUCCESS** on run #31 after the fix. This verifies the current tested slice, not completion of all M3 scope.
- External authoritative CIE reference comparison: **BLOCKED** pending a traceable, permitted CSV.
- Full fixture spectral-transmission, measured gel filtering, camera compatibility and expanded lighting-intelligence scope: **INSUFFICIENT EVIDENCE**; existing project functions remain heuristic and limited as documented.

## Acceptance state

**IMPLEMENTED — VERIFIED** for the M3 colorimetry/CSV source-code slice described above by CI run #31. The earlier M3 attempt #21 was **FAILED** due to an identified M2 regression; the corrected implementation now passes the existing matrix. At the time this historical evidence was authored, PR #3 was open and draft. It was subsequently merged as `82380c7d89f283fb1ee7222debc61ea59e07f8bb`. This historical document does not establish full M3 completion. Human acceptance, independent scientific review, performance evidence, authoritative reference-data comparison and the remaining lighting-intelligence scope remain required.


## Post-merge continuation addendum — 2026-12-30

- PR #3 is **MERGED**, merge commit `82380c7d89f283fb1ee7222debc61ea59e07f8bb`.
- Main push CI run #39 / `52740510695`: SUCCESS on Python 3.8, 3.12 and 3.13.
- The follow-on lighting-intelligence PR #4 was merged as `6f604b3a0b08bff8602279cd6904e733f716e49d`: https://github.com/ljrseals-dev/Lux/pull/4.
- The follow-on branch adds measured gel transmission, provenance-aware fixture records, sampling adequacy, camera timing, integrated lighting recommendations and CLI workflows. See `docs/evidence/M3-COMPLETION-IMPLEMENTATION.md` for exact commits and current CI evidence.
- Authoritative CIE table comparison, performance benchmarks and independent scientific falsification remain outstanding unless separately evidenced.


## PR #4 merge addendum — 2026-12-30

- PR #4 merged by `ljrseals-dev` at 2026-12-30T11:56:04Z.
- Resulting main SHA: `6f604b3a0b08bff8602279cd6904e733f716e49d`.
- Main CI run #102 / `52744844836`: SUCCESS, 91 tests on Python 3.8, 3.12 and 3.13.
- The merged code includes measured gel transmission, fixture records/comparison, flicker sampling assessment, camera timing estimates, integrated lighting recommendations and CLI workflows.
- This does not close remaining scientific acceptance gates: authoritative CIE reference comparison, independent falsification and reproducible performance benchmarks remain outstanding.


## PR #6 merge addendum — 2026-12-30

PR #6 merged by `ljrseals-dev` as `f106aa4f564d843c91e5f28b442f45e6d5e0f554`. Main CI run #146 / `52747582108` passed 100 tests on Python 3.8, 3.12 and 3.13. The merged performance work adds cached midpoint integration weights and a faster Planckian locus path. Performance evidence reports both faster and slower operations; no overall performance gain is claimed. Official CIE dataset provenance is identified, but local acquisition and numerical table comparison remain NOT RUN.
