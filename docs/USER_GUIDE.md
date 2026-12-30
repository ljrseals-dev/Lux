# User guide

## Install and run

Lux targets Python 3.8+ and has no mandatory runtime dependencies.

```sh
python -m pip install .
python -m lux demo
```

## Analyze a measured spectrum

Create a UTF-8 CSV file with wavelength in nanometres and linear spectral
power. A header row is allowed.

```csv
wavelength_nm,power
400,0.12
420,0.18
...
700,0.21
```

The analysis workflow expects measured coverage from 400-700 nm with no gap
larger than 20 nm.

```sh
python -m lux analyze meter.csv --lux 600 --target-k 5600 --target-lux 800
```

Lux reports available CCT, Duv, a proprietary spectral similarity score,
status flags and heuristic advice. Advice weights are urgency weights, not
probabilities. A GREEN/AMBER/RED status does not establish instrument accuracy.

## Calculate chromaticity and CCT

```sh
python -m lux cct meter.csv --target-k 5600
```

The result includes CIE 1931 xy and CIE 1976 u'v' values with CCT/Duv. Strongly
colored and narrow-band sources may not have a meaningful CCT; Lux may return
null rather than force a result.

## Compare key and fill

```sh
python -m lux compare key.csv fill.csv
```

The comparison reports each source analysis and, when both CCT values are
available, their mired and Duv differences.

## Estimate a gel family

```sh
python -m lux gel 3200 5600
# or
python -m lux gels --source 3200 --target 5600
```

This selects a nearest approximate CTO/CTB mired value. It is not a measured
gel transmission calculation and should be checked against the actual gel
manufacturer's swatch book and the measured fixture spectrum.

## Analyze flicker samples

Provide one nonnegative sample per CSV row and supply the sampling rate when
known:

```sh
python -m lux flicker temporal_samples.csv --rate 1000 --shutter 0.02
```

The dominant frequency estimate is only as reliable as the acquisition
sampling, record duration and signal quality. Do not interpret the shutter
indicator as a guarantee of camera compatibility.

## Save a report

```sh
python -m lux report meter.csv --project "Scene 12" --id "key-01" \
  --fixture fixture.json --conditions "24 fps, 1/48 s"
```

Fixture JSON requires manufacturer, model, type, source and last_verified
fields. Unknown specifications should remain unknown; Lux does not verify
manufacturer claims.

## Scientific references

Read [COLORIMETRY.md](science/COLORIMETRY.md),
[REFERENCE_DATA.md](science/REFERENCE_DATA.md), and
[LIMITATIONS.md](LIMITATIONS.md) before using calculated values in a
color-critical workflow.


## Apply measured gel transmission

Prepare a CSV with wavelength in nm and transmission fraction between 0 and 1:

```csv
wavelength_nm,transmission
380,0.82
400,0.78
500,0.55
700,0.31
780,0.24
```

The values above are an illustrative file format only, not a manufacturer specification. Replace them with your own measured data and record its provenance.

```sh
python -m lux gel-apply source_spd.csv measured_gel.csv
python -m lux gel-apply source_spd.csv measured_gel.csv second_measured_gel.csv
```

The gel profile must cover the complete source SPD wavelength range. Lux uses piecewise-linear interpolation and refuses extrapolation. Stacked profiles multiply their transmission curves.

## Compare fixture records

Create fixture JSON records with manufacturer/model identifiers and any available measurement fields. Unknown values may be omitted. Imported records remain UNVERIFIED.

```sh
python -m lux fixture-compare key-fixture.json fill-fixture.json
```

Spectral matching requires identical wavelength grids. It is a proprietary SPD shape comparison, not CRI, TLCI or TM-30.

## Evaluate temporal samples against a camera setup

```sh
python -m lux flicker temporal_samples.csv --rate 5000 --max-frequency 200
python -m lux camera temporal_samples.csv --sample-rate 5000 --frame-rate 24 --shutter-angle 180 --max-frequency 200
```

Declare the highest modulation frequency of interest. Without it, aliasing adequacy remains UNKNOWN. Camera output is a timing estimate, not a guarantee of compatibility or rolling-shutter performance.


## Generate an integrated key/fill lighting report

```sh
python -m lux lighting key.json fill.json --target-cct 5600
```

Optional measured gels can be attached to either fixture:

```sh
python -m lux lighting key.json fill.json --key-gel key-gel.csv --fill-gel fill-gel.csv --target-cct 5600
```

To include camera timing, provide temporal samples and the acquisition configuration:

```sh
python -m lux lighting key.json fill.json --camera-samples temporal_samples.csv --sample-rate 5000 --frame-rate 24 --shutter-angle 180 --max-frequency 200
```

Recommendations identify their evidence basis as MEASURED, CALCULATED, HEURISTIC or UNKNOWN. Imported fixture data remains UNVERIFIED. Confidence is conservative and is not a calibrated probability. Unknown measurements are reported rather than filled in.
