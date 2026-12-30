# Lux initial audit (M1)

## Baseline
- Source: the Lux.zip delivered in chat, NOT GitHub main. ljrseals-dev/Lux could not be accessed.
- Zip SHA-256: 5b60f13b5754895c6c50e5f78749c18d16e7fa0f90e887fb6c162af5ff252b17
- Commit SHA, CI, issues, pull requests, workflows: NOT CHECKED.

## Architecture
- lux/color.py: CIE XYZ (analytic fit), CIE 1960 uv, CCT/Duv, blackbody match score
- lux/engine.py: gel suggestion, percent flicker, flags, softmax-ranked advice
- lux/__main__.py: `analyze`, `gel`, `demo`; CSV input; JSON output
- tests/test_lux.py; README.md. Standard library only.
- Public surface to keep: the three commands, analyze(), gel(), report keys.

## Tests
TESTED - PASSED: 6 of 6 (Python 3.12.3). Older Python versions NOT RUN.

## Defects (reproduced)
| Severity | Input | Result |
|---|---|---|
| Critical | lux = NaN | GREEN |
| Critical | target Kelvin = NaN | GREEN, color check silently skipped |
| Critical | a NaN flicker sample | GREEN |
| High | gel source = NaN | recommends "full CTB" |
| High | narrow 532 nm source | reports CCT 7442 K at Duv 0.166, where CCT is meaningless |
| Medium | 800 K blackbody | reported as 1000 K (search range limit) |
| Medium | negative lux | accepted, reported as -29.6 stops |

## Scientific limits
- Color matching functions are a fit, not the CIE tables.
- CCT/Duv are checked only against this code's own blackbody generator. No independent reference data.
- The match score is not CRI, TLCI or TM-30.
- Flicker: amplitude only, no frequency, flicker index or camera timing.
- Gel mired values are approximate and unverified against manufacturer data.
- Python 3.8 support claimed in README is untested (math.dist needs 3.8+).

## Security
No network, no code execution from input. No file size or row limit.

## Proposed sequence
M2: reject non-finite and out-of-range values; refuse CCT outside |Duv| <= 0.05
and outside the search range; add file limits.
M3: validate color math against published CIE reference values.
Then M4-M10 per the work order.
