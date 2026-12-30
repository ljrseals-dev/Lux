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

- The legacy CTO/CTB selection remains an approximate mired-shift suggestion.
- The measured gel engine accepts user-supplied transmission curves and performs piecewise-linear filtering; it does not provide or authenticate manufacturer gel specifications.
- Gel interpolation is forbidden outside the supplied wavelength range. The source SPD must be fully covered by every applied profile.
- Fixture JSON records and comparisons are implemented, but imported manufacturer/model/specification claims remain UNVERIFIED. No authenticated manufacturer fixture database is included.
- Spectral fixture comparison currently requires identical wavelength grids; no implicit resampling is performed.
- Missing fixture values remain unknown.

## Flicker and cameras

- Flicker estimates depend on sample rate, sample count, sensor response,
  exposure timing, waveform shape and acquisition quality.
- A dominant DFT component from a short record may not identify all relevant modulation frequencies.
- Sampling adequacy is UNKNOWN unless the highest modulation frequency of interest is declared. The declared-band checks cannot detect energy outside the declared band.
- The shutter-cycle banding-risk indicator and camera timing outputs are estimates. Lux does not certify compatibility with a camera, frame rate, shutter angle, sensor readout mode or rolling-shutter behavior.
- Sensor readout time is not inferred. Supplying a readout duration permits a timing product only, not a physical sensor-row model.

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
