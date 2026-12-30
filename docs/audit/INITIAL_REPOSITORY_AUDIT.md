# Lux repository audit — M1 reconciliation

**Work order:** `LUX-MASTER-RECONCILIATION-002`  
**Audit date:** 2026-12-30  
**Repository:** `ljrseals-dev/Lux`  
**Ground truth:** GitHub `main`  
**Verified baseline:** `883cc470be1c157a895c58f46fb77d01555d5267`

## 1. Evidence scope and baseline

The repository was inspected directly through GitHub, including repository metadata, the recursive tree, current source files, tests, project metadata, documentation, branches, pull requests and Actions runs.

- Default branch: `main`
- Main HEAD: `883cc470be1c157a895c58f46fb77d01555d5267`
- Repository visibility: public
- Declared license: MIT
- Declared language: Python
- Current branches observed: `main` only, before this reconciliation branch was created
- Pull requests observed: none (all states)
- GitHub Actions runs observed: zero
- Open issues: zero
- Workflow files in the recursive tree: none

The user-provided `Lux-M1 (1).zip` is **not a complete snapshot of current GitHub main**. Its SHA-256 is `4dc9a530352c4ad2652afb46e5e34d27f2d55c95721c575318e190901d6e3da9`. It contains an older/subset layout and omits current-main files including `lux/data.py`, `lux/flicker.py`, `tests/test_hardening.py`, `pyproject.toml`, and the current prompt/method/evidence files. Do not use the ZIP as the source of truth for current implementation.

## 2. Current repository inventory

Current main tree:

- Root: `LICENSE`, `README.md`, `pyproject.toml`
- Audit/evidence/science: `docs/audit/INITIAL_REPOSITORY_AUDIT.md`, `docs/evidence/M1.md`, `docs/evidence/M2-M10.md`, `docs/science/METHODS.md`
- Python package: `lux/__init__.py`, `lux/__main__.py`, `lux/color.py`, `lux/data.py`, `lux/engine.py`, `lux/flicker.py`
- Tests: `tests/test_lux.py`, `tests/test_hardening.py`
- Prompt package: `prompts/LUX_PROMPTS.md`

The project metadata declares package `lux-film` version `0.2.0`, Python `>=3.8`, a console script `lux = lux.__main__:main`, and setuptools packaging of the `lux` package. The inspected runtime implementation uses the Python standard library; no runtime dependencies are declared.

## 3. Implemented capabilities observed in source

- `lux/color.py`: analytic-fit CIE 1931 2-degree color matching functions; XYZ integration; CIE 1960 UCS u,v; xy and u'v' chromaticity; sampled Planckian locus; CCT/Duv with a stated validity gate; eight-band blackbody similarity score.
- `lux/data.py`: bounded file reads (2,000,000 bytes); CSV/JSON loading; finite/non-negative row validation; same-grid weighted spectrum mixing; basic fixture JSON validation.
- `lux/engine.py`: finite/positive scalar checks; approximate CTO/CTB mired recommendations; analysis flags/advice; softmax urgency weights; calls flicker metrics.
- `lux/flicker.py`: percent flicker, a discrete flicker-index estimate, optional dominant-frequency estimate and heuristic shutter-cycle/banding indicator.
- `lux/__main__.py`: demo, analyze, report, cct, validate, compare, mix, flicker, gel and gels commands.
- Tests: baseline functional tests plus hardening tests for finite values, out-of-domain CCT, synthetic flicker, imports, mixing and CLI behavior.

The README and source explicitly state that the spectral match is not CRI/TLCI and that the current advice is not camera or lighting control.

## 4. Scientific limitations and review targets

1. The color matching functions are the Wyman, Sloan and Shirley analytic fit, not the official tabulated CIE functions. The existing Illuminant A check is broad and uses the implementation's Planck generator; it is not a comprehensive independent validation suite.
2. CCT/Duv use a finite, sampled Planckian locus and a signed distance whose sign is currently determined from the v-coordinate difference. The perpendicular distance magnitude is Euclidean, but the sign convention and accuracy require independent reference validation, especially near locus endpoints and unusual chromaticities.
3. The CCT gate is an implementation policy, not proof that every chromaticity inside the gate has measurement-grade CCT.
4. The eight-band score is a bespoke heuristic, not a standardized color-rendering metric.
5. CRI, TLCI and TM-30 are not implemented.
6. Gel values are approximate mired shifts, not measured spectral transmission curves. Sequential gel and manufacturer-specific behavior are not established.
7. Flicker frequency uses a basic finite DFT peak estimate. Sampling metadata, anti-aliasing, harmonics, robust PWM/duty-cycle inference and camera-specific rolling-shutter compatibility are not established. The shutter/banding output is explicitly heuristic.
8. Fixture profiles are minimally validated JSON records, not a verified equipment database.
9. Reports explicitly state uncertainty is not quantified and CRI/TLCI/TM-30 are not computed.
10. No GUI, PDF reporting, instrument-specific adapters or camera sensor spectral sensitivity model exists in the inspected tree.

## 5. Input/security observations

Positive controls observed: bounded byte reads in `lux/data.py`; JSON/CSV parsing rather than execution; finite/non-negative numeric checks; finite target validation; flicker sample count cap.

Further review is needed for row-count limits, wavelength ordering/duplicates, nonuniform spectral grids, JSON nesting/resource behavior, fixture schema depth, path handling, and whether all public entry points reject malformed structures consistently. No network or telemetry implementation was found in the inspected source files. This is a source review, not a complete security audit.

## 6. Test and CI evidence

The repository contains `tests/test_lux.py` and `tests/test_hardening.py`. The prior `docs/evidence/M2-M10.md` records 13/13 passing under Python 3.12.3, but that historical claim has not been reproduced in this reconciliation session.

**Current execution status:** NOT RUN in this work session.  
**Current CI status:** NOT RUN; GitHub reported zero workflow runs and no workflow files in the tree.

Do not represent the prior 13/13 record as a fresh test run or CI result. Python 3.8 compatibility is declared but not independently verified here.

## 7. Existing evidence correction

The previous audit and M1 evidence incorrectly described the ZIP as the baseline and said GitHub could not be accessed. Those statements are historical and no longer valid as a description of the current repository baseline.

The M2-M10 status document contains milestone claims, including tests, that remain historical assertions until independently reproduced. It also records unverified/partial work. No milestone should be accepted solely from that document.

## 8. Engineering sequence

- M1 reconciliation: establish repository truth, correct stale audit/evidence, record the ZIP mismatch and current verification gaps.
- M2 validation/data contracts: validate spectra, units, finite values, file and row limits, compatibility.
- M3 color science: independent CIE reference vectors, chromaticity validity, CCT/Duv sign and endpoint validation.
- M4 spectral representation: preserve raw data; add explicit units, sampling, interpolation boundaries and integration.
- M5 color quality: implement only where licensed authoritative methods/reference data are available; otherwise document blockers.
- M6 flicker: strengthen sampling/frequency/PWM analysis and clearly bound camera-risk claims.
- M7 cinematography: measured gel transmission, mixed light, fixtures and traceable recommendations.
- M8 import/report: documented schemas, safe adapters, provenance and uncertainty.
- M9 CLI/optional GUI: preserve public commands and keep GUI dependencies optional.
- M10 release: CI, security, performance, documentation and evidence-based acceptance.

## 9. M1 conclusion

**M1 reconciliation documentation is prepared on branch `lux/reconciliation-autonomous-build` from the verified main baseline.** This audit does not claim that tests were run, scientific accuracy was certified, or any milestone beyond documentation reconciliation was completed.
