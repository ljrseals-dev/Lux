# Input contracts

- Spectrum input is an iterable of exactly two-value `(wavelength_nm, linear_power)` samples. Values must be numeric, finite and non-negative (wavelengths strictly positive); wavelengths must be strictly increasing and unique. Maximum: 10,000 samples.
- `analyze()` sorts its input before checking strict wavelength ordering. Color functions require already ascending input. Analysis requires at least 10 samples spanning 400–700 nm with adjacent gaps no larger than 20 nm.
- Illuminance is in lux (lx), must be finite and non-negative; target lux must be finite and positive. Source and target Kelvin are limited to 1,000–20,000 K.
- Flicker requires 4–4,096 finite, non-negative numeric samples, not all zero. Optional sample rate (Hz) and shutter (s) must be finite and positive.
- CSV permits one header row and requires the exact requested column count. Input files are byte-limited; data rows are capped at 100,000.
- Invalid numeric and structural inputs raise `ValueError` (file-system and decoding errors may retain their standard exceptions). CLI validation failures use exit code 2. Invalid spectra passed to `analyze()` return RED with `validity=invalid`; missing spectra return RED with `validity=insufficient`.
- There is no target Duv input.

## Validity

`valid` means the implemented checks accepted the input; it does not establish instrument accuracy. `limited` identifies a narrow-band spectrum using an explicitly heuristic effective-width threshold. `unsupported` means CCT is unavailable under the current algorithm's validity gate. `insufficient` means required spectral coverage or sample quantity is missing. `invalid` means the input violates the data contract.

The narrow-band indicator is a heuristic warning, not a standardized spectral classification. CCT/Duv remain unsuitable for strongly colored or unusual spectra. The CIE color matching functions are an analytic fit, not official tabulated values. The match score is not CRI, TLCI or TM-30.

## Status

- RED: invalid/insufficient spectrum or flicker above the current 5% threshold.
- AMBER: any flagged condition or unchecked required measurement.
- GREEN: all implemented checks ran and remained within their thresholds. GREEN is not instrument-verified accuracy or certification.
