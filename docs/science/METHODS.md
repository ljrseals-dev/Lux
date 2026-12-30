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


## Measured gel transmission (implemented)

A profile is a sequence of wavelength/transmission pairs with finite, strictly increasing positive wavelengths and transmission fractions in [0,1]. Lux interpolates linearly between measured points and rejects any request outside the measured wavelength interval. The source SPD must be fully covered by each stacked profile. Stacked transmission is the pointwise product of the individual transmission fractions. This is a measured-data calculation only when the input curve's provenance supports that description; user-supplied and synthetic profiles remain explicitly labeled.

## Fixture comparison (implemented)

Fixture JSON records preserve measurement conditions, source provenance, uncertainty and operating limitations. Imported records remain UNVERIFIED. CCT and Duv differences and illuminance ratios are calculated only when both values exist. The proprietary SPD shape comparison requires identical wavelength grids and normalizes integrated spectral area; it is not a standardized color-rendering metric.

## Temporal sampling and camera assessment (implemented)

The waveform analyzer reports record duration, frequency resolution and Nyquist frequency. Sampling adequacy is UNKNOWN without a declared upper modulation-frequency bound. For a declared band, the current conservative check requires the bound to be below Nyquist, sample rate at least five times that bound, and enough record duration for the requested number of cycles. These are acquisition adequacy checks, not proof that no out-of-band signal exists.

Camera assessment converts shutter angle and frame rate to exposure time, or accepts a direct shutter time. It calculates modulation cycles per exposure/frame from the measured dominant DFT component. Sensor readout timing is not inferred. A supplied readout duration permits a timing product only; rolling-shutter behavior remains camera/sensor dependent.


## Integrated recommendations (implemented)

The fixture analysis layer distinguishes raw fixture fields from calculated spectral results. A raw field is assigned a MEASURED/CALCULATED/HEURISTIC/UNKNOWN basis only when its provenance explicitly declares that basis; otherwise it remains UNKNOWN. Derived comparisons are calculations. Advice based on thresholds is HEURISTIC and includes its threshold, evidence, confidence and limitations. Fixture records remain UNVERIFIED unless a future auditable verification mechanism is introduced.

The key/fill lighting API combines fixture comparison, optional measured gel correction reports, optional camera timing estimates and conservative recommendations. Missing data remains listed as unknown. A camera estimate never becomes a compatibility guarantee.
