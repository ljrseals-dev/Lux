# Reference data, provenance and conformance status

## CIE 1931 2-degree color-matching functions

**Implementation:** Wyman, Sloan and Shirley, “Simple Analytic Approximations
to the CIE XYZ Color Matching Functions,” Journal of Computer Graphics
Techniques, 2013. Lux implements the published analytic approximation.

**Status:** This is a published secondary analytic approximation, not an
authoritative CIE tabulation. No official CIE CMF CSV is bundled in this
repository. Consequently, the repository cannot currently report the
reference table's exact version, licensing terms, wavelength interval,
sampling resolution, source-file SHA-256, or maximum table-comparison error.

No data has been silently downloaded or embedded. Users supplying a reference
CSV remain responsible for documenting its source, version and permitted use.

## Published secondary-reference checks

The tests include published chromaticity values for Illuminant A and equal
energy white, attributed to a secondary educational source. These are
chromaticity checks with a relatively broad tolerance; they do not validate
every sampled CMF ordinate and do not establish official table conformance.

## Independently calculated and synthetic cases

Planckian spectra, shaped spectra, monochromatic spectra and scale-invariance
cases are generated mathematically by the Lux implementation. They are useful
for regression and self-consistency checks, but they are not independent
scientific reference measurements.

## External CSV comparison utility

Run:

```sh
python -m tools.compare_cmf path/to/reference.csv
```

The required header is exactly:

```text
wavelength_nm,xbar,ybar,zbar
```

The tool validates row width, numeric values, finiteness, nonnegative CMF
values, positive strictly increasing wavelengths, and nonempty data. It ignores
fully blank rows. It reports the input SHA-256, row count, wavelength range,
and maximum absolute error plus wavelength for each of X-bar, Y-bar and Z-bar.
It does not fetch reference data or infer provenance. A successful run means
the supplied file was parsed and compared; it does not mean the source is
authoritative or licensed for redistribution.

## Provenance status

- Authoritative CIE table included: **NO**.
- External reference file compared in this work: **NOT RUN**.
- Reference-file hash and dataset version: **NOT AVAILABLE**.
- License review of a user-supplied reference file: **REQUIRED**.
- Synthetic self-consistency tests: **IMPLEMENTED**, not external validation.
