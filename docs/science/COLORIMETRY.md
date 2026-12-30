# Colorimetry methods and numerical limits

## Observer functions

Lux evaluates the CIE 1931 2-degree color-matching functions with the analytic
multi-lobe approximation published by Wyman, Sloan and Shirley (2013). The
function is an approximation to the tabulated observer functions. It is not
the official CIE reference table and this repository does not claim table
conformance.

## Spectral integration

Input samples are pairs of wavelength in nanometres and nonnegative linear
spectral power. Wavelengths must be strictly increasing. Each interval is
linearly interpolated and integrated using midpoint samples with a maximum
spacing of 1 nm. No values are extrapolated beyond the supplied wavelength
range. The integration grid is a numerical quadrature choice; it cannot recover
narrow peaks that were not captured by the measuring instrument.

The public `xyz()` function returns the unnormalized tristimulus integrals.
Chromaticity and UCS calculations scale extremely weak inputs by their peak
to avoid underflow in ratio calculations. Very large absolute inputs are not
silently rescaled: the existing M2 overflow guard is retained, and an absolute
XYZ integral outside the floating-point range is rejected.

## Planckian radiator

`planck(T)` returns a relative spectral-radiance shape from 380 nm through
780 nm at 5 nm intervals. Wavelength is converted to metres. The second
radiation constant used is (c_2 = 1.438776877\times10^{-2}\;\mathrm{m\,K}).
The common multiplicative factor (2hc^2) is omitted because the result is
used as a relative spectrum. Values that underflow completely or overflow are
rejected rather than represented as a valid blackbody.

## Chromaticity, CCT and Duv

XYZ is converted to CIE 1931 xy and CIE 1960 UCS coordinates. CCT estimation
uses a 301-point coarse Planckian-locus grid from 900 K to 22000 K, followed by
golden-section refinement in log-temperature. The supported reporting range
is 1000 K to 20000 K. CCT is withheld when the nearest-locus distance exceeds
0.05 in CIE 1960 UCS.

Duv is calculated as the signed perpendicular distance from the measured
chromaticity to the refined locus point. The local tangent is estimated in the
direction of increasing temperature; its oriented normal defines the positive
above-locus (green) side. This replaces the weaker rule that assigns sign from
the v-coordinate residual alone. Synthetic green-shift tests exercise the sign,
but this is not a substitute for independent validation against an authoritative
CIE reference dataset.

## Spectral match score

The proprietary descriptive score compares eight normalized spectral-energy
bands across 400-700 nm with a Planckian spectrum at the supplied CCT. Band
integrals use the same 1 nm-or-finer midpoint integration method. Peak
normalization is performed using only measured samples in the scored visible
band, so extreme power outside 400-700 nm cannot suppress visible-band values
through floating-point underflow.

This score is not CRI, TLCI, TM-30, or a standardized color-rendering metric.
It does not model observer metamerism, camera spectral sensitivities, skin
reflectance, or standardized test samples.

## Numerical tolerances and uncertainty

No measurement uncertainty is estimated. Output precision must not be
interpreted as instrument accuracy. Results depend on wavelength calibration,
spectral sampling, detector linearity, stray light, interpolation, and the
analytic CMF approximation. Strongly colored or narrow-band sources may not
have a meaningful CCT even when a numerical nearest point exists.
