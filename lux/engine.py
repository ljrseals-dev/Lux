"""Measure, flag, and rank remedies with a softmax. Advice only."""
import math
from . import color, validate
from .flicker import metrics

# Approximate Rosco mired shifts; confirm against your swatch book.
GELS = {"CTO": {"full": 167, "1/2": 81, "1/4": 42, "1/8": 20},
        "CTB": {"full": -131, "1/2": -68, "1/4": -30, "1/8": -12}}

def gel(source_k, target_k):
    validate.kelvin(source_k, "source")
    validate.kelvin(target_k, "target")
    shift = 1e6/target_k - 1e6/source_k
    if abs(shift) < 6:
        return shift, "no gel"
    family = "CTO" if shift > 0 else "CTB"
    name, value = min(GELS[family].items(), key=lambda kv: abs(kv[1]-shift))
    text = f"{name} {family}"
    if abs(shift) > abs(GELS[family]["full"]) + 25:
        text += " (not enough alone: stack gels or change source)"
    return shift, text

def softmax(z, temp=1.0):
    top = max(z.values())
    e = {k: math.exp((v-top)/temp) for k, v in z.items()}
    s = sum(e.values())
    return {k: v/s for k, v in e.items()}

def analyze(spec, lux=None, flicker=None, target_k=5600, target_lux=800):
    validate.kelvin(target_k, "target Kelvin")
    validate.number(target_lux, "target lux", True)
    if lux is not None:
        validate.number(lux, "lux")
    fm = None if flicker is None else metrics(flicker)
    r = {"status": "RED", "validity": "invalid", "flags": [], "advice": [], "unchecked": []}
    try:
        clean = validate.spectrum(spec, sort=True) if spec else []
    except (ValueError, TypeError, OverflowError):
        clean = []
    if (len(clean) < 10 or clean[0][0] > 400 or clean[-1][0] < 700
            or any(b[0]-a[0] > 20 for a, b in zip(clean, clean[1:]))):
        if not spec:
            r["validity"] = "insufficient"
        r["flags"] = ["bad_spectrum"]
        r["advice"] = [("re-measure: need 400-700 nm, steps of 20 nm or less", 1.0)]
        return r
    try:
        cct, duv = color.cct_duv(clean)
        score = None if cct is None else color.match_score(clean, cct)
    except (ValueError, OverflowError):
        r["flags"] = ["invalid_spectrum"]
        r["advice"] = [("re-measure: spectrum has no usable visible energy or exceeds numeric limits", 1.0)]
        return r
    r.update(cct=None if cct is None else round(cct), duv=round(duv, 4),
             match=None if score is None else round(score))
    powers = [p for l, p in clean if 400 <= l <= 700]
    peak = max(powers) or 1
    # Heuristic effective-width indicator; not a standardized spectral classification.
    width = sum(p/peak for p in powers)**2 / (len(powers) * sum((p/peak)**2 for p in powers) or 1)
    narrow = width < .25
    r["validity"] = "unsupported" if cct is None else "limited" if narrow else "valid"
    z, text = {}, {}
    def add(flag, urgency, advice):
        r["flags"].append(flag)
        z[flag], text[flag] = urgency, advice

    if cct is None:
        add("cct_undefined", 3, "CCT is not meaningful for this color: judge by chromaticity and a camera test")
    elif abs(cct-target_k) > 250:
        shift, g = gel(cct, target_k)
        add("cct", abs(shift)/40, f"{g} on the light ({shift:+.0f} mired), or set camera WB to {cct:.0f}K")
    if cct is not None and abs(duv) > .006:
        add("tint", abs(duv)/.006, "add minus-green" if duv > 0 else "add plus-green")
    if score is not None and score < 90:
        add("spectrum", (90-score)/10, "poor spectral match: try a higher-fidelity source and test skin tones")
    if narrow:
        add("narrow_band", 3, "narrow-band source: do not rely on CCT; run a camera test")
    if lux is None:
        r["unchecked"].append("exposure")
    else:
        stops = math.log2(max(lux, 1e-6)/target_lux)
        r["stops"] = round(stops, 2)
        if abs(stops) > .5:
            add("exposure", 2*abs(stops), f"{'cut' if stops > 0 else 'add'} {abs(stops):.1f} stops")
    if fm is None:
        r["unchecked"].append("flicker")
    else:
        r["flicker_pct"] = round(fm["percent"], 1)
        if fm["percent"] > 5:
            add("flicker", 10, "flicker: use a flicker-free source/mode or match shutter to mains; shoot a test")

    if z:
        p = softmax(z)
        r["advice"] = [(text[k], round(p[k], 2)) for k in sorted(p, key=p.get, reverse=True)]
    if "flicker" not in r["flags"]:
        r["status"] = "AMBER" if z or r["unchecked"] else "GREEN"
    return r
