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


## `lux.gel` — measured transmission

- `create_profile(samples, name="unnamed", provenance="UNKNOWN", synthetic=False)` validates and labels a profile.
- `load_csv(path, name=None, provenance="UNKNOWN", synthetic=False)` loads bounded two-column CSV input.
- `interpolate(profile, wavelength_nm)` performs piecewise-linear interpolation without extrapolation.
- `apply_transmission(source_spd, profile)` multiplies source power by measured transmission and requires complete source wavelength coverage.
- `apply_stacked_transmission(source_spd, profiles)` applies multiple profiles multiplicatively.
- `correction_report(source_spd, profiles)` returns before/after XYZ, chromaticity, CCT/Duv, corrected SPD and profile provenance.

## `lux.fixtures` — fixture records

- `from_dict(document)`, `load_json(path)`, `to_dict(record)` and `export_json(record, path=None)` provide validated JSON round trips.
- `compare(left, right)` compares available CCT, Duv, illuminance and spectral measurements. Unknown comparisons remain null and are listed.
- Spectral similarity requires identical wavelength grids; no resampling is silently performed.
- Imported records remain `UNVERIFIED`. A date or provenance string does not authenticate a manufacturer claim.

## `lux.flicker` — sampling assessment

- `metrics(samples, rate_hz=None, shutter_s=None)` preserves the original percent-flicker/flicker-index API and optional DFT/shutter indicators.
- `analyze_waveform(samples, rate_hz, max_expected_frequency_hz=None, min_observed_cycles=5, shutter_s=None)` reports record duration, Nyquist, resolution and adequacy. Without a declared upper modulation frequency, adequacy and aliasing remain UNKNOWN.

## `lux.camera` — camera timing estimates

- `assess(samples, sample_rate_hz, frame_rate_hz, shutter_angle_deg=None, shutter_time_s=None, max_expected_frequency_hz=None, sensor_readout_time_s=None)` calculates exposure timing and modulation-cycle estimates.
- Exactly one shutter angle or shutter time is required.
- Rolling-shutter timing remains UNKNOWN unless readout time is supplied; even then the result is estimate-only, not a sensor model or compatibility certification.

## Extended CLI

- `lux gel-apply source.csv gel.csv [gel2.csv ...]`
- `lux fixture-compare fixture-a.json fixture-b.json`
- `lux camera samples.csv --sample-rate HZ --frame-rate FPS (--shutter-angle DEG | --shutter-time SECONDS) [--max-frequency HZ]`
- `lux flicker samples.csv --rate HZ [--max-frequency HZ] [--shutter SECONDS]`


## `lux.analysis` and `lux.lighting`

- `analysis.analyze_fixture(record)` returns available fixture metadata, explicit field-basis tags and calculated spectral XYZ/chromaticity/CCT/Duv where an SPD exists.
- `lighting.compare_pair(key_fixture, fill_fixture, target_cct_kelvin=None, camera_assessment=None, key_gel_profiles=None, fill_gel_profiles=None)` integrates fixture analysis, key/fill comparison, optional measured gel corrections, optional camera timing and recommendations.

## `lux.recommendations`

- `recommendations.generate(comparison, target_cct_kelvin=None, camera_assessment=None)` returns conservative recommendations, evidence basis, confidence, evidence, limitations and unknown items.
- Every recommendation basis is one of `MEASURED`, `CALCULATED`, `HEURISTIC` or `UNKNOWN`. Threshold-based advice is HEURISTIC. Unknown inputs remain listed rather than inferred.

## Integrated CLI

- `lux lighting key.json fill.json --target-cct 5600`
- Optional repeated `--key-gel path.csv` and `--fill-gel path.csv` apply measured profiles to fixture SPDs.
- Optional `--camera-samples samples.csv --sample-rate HZ --frame-rate FPS` plus exactly one of `--shutter-angle DEG` or `--shutter-time SECONDS` includes camera timing assessment.
- `--max-frequency HZ` declares the upper modulation-frequency bound for sampling adequacy.
