# Lux: filmmaking light toolkit

Python 3.8+, no dependencies. Run from this folder.

    python -m lux demo
    python -m lux gel 3200 5600
    python -m lux analyze meter.csv --lux 600 --flicker samples.csv --target-k 3200
    python -m unittest discover -s tests

`meter.csv` is `wavelength_nm,power` covering 400-700 nm in steps of 20 nm or less.

Output: status (GREEN / AMBER / RED), CCT, Duv, spectral match, ranked advice.
The advice percentages are softmax urgency weights, not probabilities.

Limits: advice only, no camera or lighting control. The match score is not CRI or TLCI.
CCT and Duv are unreliable for strongly colored light. Gel values are approximate.
Flicker samples must be taken much faster than the flicker itself.

## 0.2 commands
cct, validate, compare KEY FILL, mix a.csv=1 b.csv=0.5, flicker s.csv --rate 1000 --shutter 0.02,
report s.csv --project P --id 1, gels --source 3200 --target 5600. See docs/science/METHODS.md.
CSV allows one header row and no extra columns. CCT can now be null.

## Input contracts
See [docs/CONTRACTS.md](docs/CONTRACTS.md) for spectrum, illuminance, Kelvin, flicker, CSV and status validation rules.


## Measured spectral correction and camera assessment

The original `lux gel 3200 5600` command remains an approximate mired-shift suggestion. For measured transmission curves, use:

```sh
python -m lux gel-apply source_spd.csv measured_gel.csv [second_gel.csv ...]
```

Gel CSV files contain wavelength_nm,transmission values with transmission in [0,1]. The measured profiles must cover the full source SPD wavelength range; Lux uses piecewise-linear interpolation and does not extrapolate.

Compare fixture JSON records with:

```sh
python -m lux fixture-compare key.json fill.json
```

Assess temporal samples against a declared acquisition setup with:

```sh
python -m lux camera samples.csv --sample-rate 5000 --frame-rate 24 --shutter-angle 180 --max-frequency 200
```

Sampling adequacy is UNKNOWN unless the maximum modulation frequency of interest is declared. Camera results are estimates, not compatibility certification. See `docs/API.md`, `docs/USER_GUIDE.md` and `docs/LIMITATIONS.md`.


## Integrated key/fill report

```sh
python -m lux lighting key.json fill.json --target-cct 5600
```

Optional measured gel profiles and camera temporal measurements can be supplied to the same command. Every generated recommendation carries an evidence basis and limitations. See the extended API and user guide.
