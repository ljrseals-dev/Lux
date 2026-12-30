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
