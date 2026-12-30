# Reference data, provenance and conformance status

## CIE 1931 2-degree colour-matching functions

**Official dataset identified:** CIE `CIE_xyz_1931_2deg.csv`, CIE Data Tables.

- Publisher: International Commission on Illumination (CIE), Vienna.
- Dataset title: *Colour-matching functions of CIE 1931 standard colorimetric observer*.
- Publication year: 2019.
- DOI: `10.25039/CIE.DS.xvudnb9b`.
- Original publication: CIE 018:2019, 3rd edition, Table 6.
- Related standard: ISO/CIE 11664-1:2019.
- Observer: CIE 1931, 2-degree standard colorimetric observer.
- Wavelength range: 360–830 nm.
- Sampling interval: 1 nm.
- Row count: 471 wavelength samples.
- Publisher-declared SHA-256: `fa663e3535a7e0763a745993a1f0a192eb0275ac46ad2d1befd7626841e713c1`.
- Publisher-declared MD5: `17cca777db64b17170f06f67ce9d3ab7`.
- Metadata interpolation method: linear.
- Metadata extrapolation method: zero.
- License: Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0).

Official source links:

- Catalogue: https://www.cie.co.at/datatable/cie-1931-colour-matching-functions-2-degree-observer
- CSV: https://files.cie.co.at/Publications-datasets/CIE_xyz_1931_2deg.csv
- Machine-readable metadata: https://files.cie.co.at/Publications-datasets/CIE_xyz_1931_2deg.csv_metadata.json
- License: https://creativecommons.org/licenses/by-sa/4.0/

The dataset metadata explicitly identifies CIE 018:2019 Table 6, 360–830 nm at 1 nm, CC BY-SA 4.0, the two publisher checksums, linear interpolation and zero extrapolation. These details are publisher metadata; the SHA-256 has not yet been recomputed locally by Lux.

### Acquisition and redistribution decision

**Status:** Official reference identified; local acquisition NOT RUN successfully; no reference data is currently bundled.

The attempted retrieval in this execution environment did not produce a local CSV, so no local hash verification or numerical table comparison is claimed. The source URL and license are known, but the repository must not claim it has compared the official ordinates until the actual downloaded file is checked against the publisher SHA-256 and MD5.

The Lux code is MIT-licensed. If the CIE CSV is later distributed with Lux, it must remain a separately attributed data asset under CC BY-SA 4.0 with the applicable attribution and ShareAlike notice; the repository's MIT code license does not relicense the CIE dataset. Review the dataset's license and any downstream redistribution/adaptation before committing it.

### Comparison utility

Run:

```sh
python -m tools.compare_cmf path/to/reference.csv
```

The utility accepts either the Lux-normalized header:

```text
wavelength_nm,xbar,ybar,zbar
```

or the official CIE header:

```text
lambda,x_bar,y_bar,z_bar
```

It validates row width, numeric values, finiteness, nonnegative CMF values, positive strictly increasing wavelengths, and nonempty data. It reports the input SHA-256, row count, wavelength range, maximum absolute error and wavelength for each of X-bar, Y-bar and Z-bar.

If the file's local SHA-256 exactly matches the CIE publisher-declared checksum, the report identifies the official dataset metadata and license. Otherwise it labels the input as unverified user-supplied data. The comparison evaluates the analytic approximation at each reference wavelength; it does not interpolate the reference ordinates.

For an explicit, checksum-verified acquisition into a user-selected directory, run:

```sh
python -m tools.fetch_cie_reference \\
  --output data/reference/CIE_xyz_1931_2deg.csv \\
  --accept-license CC-BY-SA-4.0
```

The command performs network access only when invoked, requires explicit license acknowledgement, verifies both publisher-declared hashes and the 471-row 360–830 nm / 1 nm structure, and writes the CSV plus publisher metadata sidecar. It does not run during package import, installation or tests. Do not commit or redistribute the dataset without preserving its separate CC BY-SA 4.0 attribution and ShareAlike terms.

A successful parse/comparison is not a claim that the analytic approximation is identical to the CIE standard table. Lux must continue to identify the Wyman–Sloan–Shirley implementation as an approximation.

## Published secondary-reference checks

The tests include published chromaticity values for Illuminant A and equal-energy white, attributed to a secondary educational source. These are chromaticity checks with a relatively broad tolerance; they do not validate every sampled CMF ordinate and do not establish official table conformance.

## Independently calculated and synthetic cases

Planckian spectra, shaped spectra, monochromatic spectra and scale-invariance cases are generated mathematically by Lux. They are useful for regression and self-consistency checks, but they are not independent scientific reference measurements.

## Provenance status

- Official CIE dataset source/version identified: VERIFIED.
- Official publisher metadata and license identified: VERIFIED.
- Publisher-declared SHA-256: VERIFIED as published metadata; local byte verification NOT RUN.
- Local official CSV acquired and hash-verified: NOT RUN.
- Numerical comparison against official CIE ordinates: NOT RUN.
- Official table conformance claimed: NO.
- Synthetic self-consistency tests: IMPLEMENTED; not external validation.
