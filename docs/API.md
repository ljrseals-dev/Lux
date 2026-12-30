# API reference

Lux is a dependency-light Python package. Public calculations are available
from the `lux` package modules; the command-line interface is
`python -m lux` (or the installed `lux` entry point).

## Spectrum contract

A spectrum is an iterable of two-item pairs:
`(wavelength_nm, linear_power)`. Wavelengths must be finite, positive,
unique and strictly increasing. Power must be finite and nonnegative. The
shared validator accepts at most 10,000 samples and requires at least two.
Colorimetry functions do not silently sort input. `lux.engine.analyze()`
requests sorting before applying its own coverage requirements.

## `lux.color`

- `cmf(wavelength_nm) -> (xbar, ybar, zbar)`: Wyman-Sloan-Shirley analytic
  approximation to the CIE 1931 2-degree functions. Raises `ValueError` for
  non-finite or nonpositive wavelength. Not an official CIE table.
- `planck(temperature_K) -> list[(nm, power)]`: relative Planckian SPD from
  380-780 nm at 5 nm. Temperature must be finite and positive. Raises
  `ValueError` if the result is outside representable numeric range.
- `xyz(spectrum) -> [X, Y, Z]`: unnormalized tristimulus integrals. Raises
  `ValueError` for invalid spectra or numeric overflow.
- `uv(spectrum) -> (u, v)`: CIE 1960 UCS coordinates.
- `chromaticity(spectrum) -> dict`: returns `x`, `y`, `u_prime`, and
  `v_prime`.
- `cct_duv(spectrum) -> (temperature_K_or_None, signed_duv)`: CCT is withheld
  outside 1000-20000 K or when absolute Duv exceeds 0.05. Duv is signed in
  CIE 1960 UCS using the oriented local Planckian-locus normal.
- `match_score(spectrum, cct_K) -> float`: proprietary 0-100, eight-band
  visible-spectrum similarity. Requires 400-700 nm coverage and valid CCT.
  It is not CRI, TLCI or TM-30.

## `lux.engine`

- `analyze(spectrum, lux=None, flicker=None, target_k=5600, target_lux=800)`
  returns a dictionary containing status, validity, flags, advice, unchecked
  measurements, and available calculated values. Advice weights are softmax
  urgency weights, not probabilities. Missing measurements remain unchecked.
- `gel(source_k, target_k) -> (mired_shift, approximate_gel_label)` estimates
  a correction from Kelvin values using an approximate CTO/CTB mired table.
- `softmax(scores, temp=1.0)` normalizes urgency scores.

## `lux.flicker`

- `metrics(samples, rate_hz=None, shutter_s=None) -> dict` returns percent
  flicker and flicker index. With a sample rate, it also returns a dominant
  discrete frequency and frequency resolution. With a shutter, it returns a
  heuristic shutter-cycle/banding-risk indicator. It does not certify camera
  compatibility.

## `lux.data`

- `load(path, columns)`: loads CSV or JSON values; `columns=2` for spectra
  and `columns=1` for temporal samples. Input is byte- and row-limited.
- `mix(spectra, weights)`: weighted sum on identical wavelength grids; no
  resampling is performed.
- `fixture(path)`: reads a JSON fixture profile requiring manufacturer,
  model, type, source and last_verified fields. These fields are not
  independently verified by Lux.

## Errors

Validation and scientific-domain errors are reported as `ValueError`.
File access and decoding failures may retain their standard Python exception
types. CLI validation failures return exit status 2. The command line emits
JSON for analysis operations and writes errors to standard error.
