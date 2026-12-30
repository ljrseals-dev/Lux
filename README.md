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
