# Implemented methods

## Colorimetry

- CIE 1931 2-degree CMFs: Wyman-Sloan-Shirley analytic approximation; not
  official CIE tabulated data.
- XYZ: piecewise-linear spectrum with midpoint quadrature at intervals no
  larger than 1 nm; no extrapolation.
- Chromaticity: CIE 1931 xy and CIE 1976 u'v'.
- CCT: coarse CIE 1960 UCS Planckian-locus search followed by golden-section
  refinement in log-temperature.
- Duv: signed perpendicular distance using the local locus tangent oriented
  toward increasing temperature; positive is defined as the above-locus
  (green) side.
- Planckian SPD: relative spectral-radiance shape over 380-780 nm at 5 nm
  sampling, using the second radiation constant 1.438776877e-2 m K.
- Match score: proprietary 8-band visible-spectrum shape similarity; not CRI,
  TLCI or TM-30.

## Lighting analysis and gel guidance

`lux.engine.analyze()` combines available CCT/Duv, spectral match, optional
illuminance and optional flicker measurements into status flags and ranked
heuristic advice. Missing exposure or flicker measurements remain in
`unchecked`; they are not synthesized.

`lux.engine.gel()` estimates a mired shift and selects the nearest entry in a
small approximate CTO/CTB table. The table is illustrative guidance, not a
measured transmission curve. The application does not calculate the resulting
spectrum of a specific physical gel.

## Flicker

`lux.flicker.metrics()` calculates percent flicker and flicker index from
sampled temporal values. When a sample rate is supplied, it estimates the
dominant discrete Fourier component and frequency resolution. A shutter-cycle
indicator is a heuristic. It is not a camera certification or a guarantee
against rolling-shutter banding. Sampling adequacy must be assessed against the
signal frequency and acquisition system.

## Fixture data

`lux.data.fixture()` validates a JSON fixture profile's required identity and
provenance fields. It does not independently verify manufacturer specifications
or infer missing spectral data. Unknown data must remain unknown.

## Input and mixing

Spectrum input is validated as finite, nonnegative linear power with unique,
strictly increasing wavelengths. Spectrum mixing requires identical wavelength
grids and performs a weighted sum without resampling.

## Not implemented as standards

CRI, TLCI and TM-30 are not implemented. Lux does not provide camera-specific
spectral sensitivity models, standardized color-rendering test samples,
measured gel-transmission libraries, or manufacturer-verified fixture
databases.
