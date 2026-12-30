# LUX M2: Scientific Input Validation and Data Contracts

**Work order:** `LUX-M2-SCIENTIFIC-DATA-CONTRACTS-001`

- Verified base: GitHub `main` at `30764c6d48e0c61d064b4d10de5887ee2424f694` (M1 PR #1 merge commit).
- Branch: `lux/m2-validation-hardening`.
- PR: [#2](https://github.com/ljrseals-dev/Lux/pull/2).
- Source/test head verified by CI: `8112e9cb83bc9e58a10a59fea8a0c7ee4880e12d`.
- Changes: shared finite-number/Kelvin/spectrum validation; bounded iterable handling; color input validation and integration overflow detection; flicker input and overflow hardening; CSV row and mix-weight validation; regression tests; contract documentation; CI workflow.
- Compatibility: Kelvin arguments to `gel()` and analysis are limited to 1,000–20,000 K; color functions require strictly ascending wavelengths; `analyze()` sorts before validation. The `validity` field and `narrow_band` flag are additive.
- Local verification: `python -m unittest discover -s tests -v` — 25 tests, PASSED, Python 3.13.5.
- Package build/install: `python -m pip install . --no-deps --no-build-isolation` — PASSED; wheel built and installed.
- GitHub Actions PR run: [52734754732](https://github.com/ljrseals-dev/Lux/actions/runs/52734754732) — SUCCESS; Python 3.8, 3.12 and 3.13 jobs all passed, including package installation and the full unittest suite.
- This evidence update is documentation-only. CI for the resulting final evidence commit is pending and will be recorded in the PR conversation; no merge is authorized.

The CIE matching functions remain an analytic fit, narrow-band classification remains heuristic, and the match score is not CRI, TLCI or TM-30. No instrument accuracy or certification is claimed.
