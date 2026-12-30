# LUX M2: Scientific Input Validation and Data Contracts

**Work order:** `LUX-M2-SCIENTIFIC-DATA-CONTRACTS-001`

- Candidate source: user-provided `Lux-M2.zip`; this archive is not a Git commit and is not treated as the repository baseline.
- Verified repository base: GitHub `main` at `30764c6d48e0c61d064b4d10de5887ee2424f694` (M1 PR #1 merged).
- M2 branch: `lux/m2-validation-hardening`.
- PR: [#2](https://github.com/ljrseals-dev/Lux/pull/2).
- Changes: shared finite-number/Kelvin/spectrum validation; bounded iterable handling; color input validation and integration overflow detection; flicker input and overflow hardening; CSV row and mix-weight validation; regression tests; contract documentation; CI workflow.
- Compatibility: Kelvin arguments to `gel()` and analysis are limited to 1,000–20,000 K; color functions require strictly ascending wavelengths; `analyze()` sorts before validation. The `validity` field and `narrow_band` flag are additive.
- Local verification: `python -m unittest discover -s tests -v` — 25 tests, PASSED, Python 3.13.5.
- Package build/install: `python -m pip install . --no-deps --no-build-isolation` — PASSED; wheel built and installed.
- Python 3.8/3.12 matrix and GitHub Actions: PENDING; run identifiers and final results must be added after the latest branch push completes.

This record describes local candidate verification and does not claim GitHub CI acceptance or merge.
