# Limitations and non-claims

Lux is an offline cinematography lighting aid. It is not a calibrated
spectroradiometer, camera simulator, lighting controller, or certification
system.

## Colorimetry

- The CIE 1931 2-degree functions are evaluated using the Wyman-Sloan-Shirley
  analytic approximation, not the official CIE tabulated reference dataset.
- No authoritative CIE reference CSV is bundled or compared in the repository.
- No instrument uncertainty, wavelength calibration uncertainty, or traceable
  measurement uncertainty is calculated.
- Piecewise-linear interpolation cannot reconstruct spectral lines or peaks
  that were not measured. A 1 nm integration grid does not create new
  measurement information.
- CCT and Duv can be misleading for strongly colored, discontinuous, or
  narrow-band spectra. CCT may be withheld outside the supported range.
- The proprietary match score is not CRI, TLCI, TM-30, or a standardized
  color-rendering index.

## Gels and fixtures

- CTO/CTB selection is based on approximate mired shifts, not measured gel
  transmission curves.
- Lux does not yet calculate a filtered output spectrum for a named physical
  gel from measured transmission data.
- Fixture profiles validate required metadata fields but do not authenticate
  the manufacturer, model, specifications, or source document.
- No verified manufacturer fixture database is included. Missing values must
  remain unknown.

## Flicker and cameras

- Flicker estimates depend on sample rate, sample count, sensor response,
  exposure timing, waveform shape and acquisition quality.
- A dominant DFT component from a short record may not identify all relevant
  modulation frequencies.
- The shutter-cycle banding-risk indicator is heuristic. Lux does not certify
  compatibility with a camera, frame rate, shutter angle, sensor readout mode,
  or rolling-shutter behavior.

## Recommendations and status

- Recommendations are heuristics derived from the measurements provided.
- Missing illuminance or temporal measurements are reported as unchecked; Lux
  cannot infer them.
- Advice weights are relative urgency weights, not calibrated probabilities.
- GREEN/AMBER/RED describe application checks, not safety, exposure, image
  quality, or scientific certification.

## Reference validation

The comparison utility can compare the analytic CMF approximation with an
externally supplied CSV. It validates file structure and computes errors, but
cannot establish the authority, provenance, version, or licensing of that
file. External scientific validation remains pending until a traceable,
permitted reference dataset is supplied and independently reviewed.
