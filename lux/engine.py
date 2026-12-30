"""Measure, flag, and rank remedies with a softmax. Advice only."""
import math
from . import color

# Approximate Rosco mired shifts; confirm against your swatch book.
GELS = {"CTO": {"full": 167, "1/2": 81, "1/4": 42, "1/8": 20},
        "CTB": {"full": -131, "1/2": -68, "1/4": -30, "1/8": -12}}

def gel(source_k, target_k):
    if source_k <= 0 or target_k <= 0:
        raise ValueError("color temperatures must be positive")
    shift = 1e6/target_k - 1e6/source_k
    if abs(shift) < 6:
        return shift, "no gel"
    family = "CTO" if shift > 0 else "CTB"
    name, value = min(GELS[family].items(), key=lambda kv: abs(kv[1]-shift))
    text = f"{name} {family}"
    if abs(shift) > abs(GELS[family]["full"]) + 25:
        text += " (not enough alone: stack gels or change source)"
    return shift, text

def flicker_percent(samples):
    if not samples or len(samples) < 4 or min(samples) < 0 or max(samples) <= 0:
        return None
    return 100 * (max(samples)-min(samples)) / (max(samples)+min(samples))

def softmax(z, temp=1.0):
    top = max(z.values())
    e = {k: math.exp((v-top)/temp) for k, v in z.items()}
    s = sum(e.values())
    return {k: v/s for k, v in e.items()}

def analyze(spec, lux=None, flicker=None, target_k=5600, target_lux=800):
    if target_k <= 0 or target_lux <= 0:
        raise ValueError("targets must be positive")
    r = {"status": "RED", "flags": [], "advice": [], "unchecked": []}
    clean = sorted(spec or [])
    if (len(clean) < 10 or clean[0][0] > 400 or clean[-1][0] < 700
            or any(not math.isfinite(p) or p < 0 for _, p in clean)
            or any(b[0] <= a[0] or b[0]-a[0] > 20 for a, b in zip(clean, clean[1:]))):
        r["flags"] = ["bad_spectrum"]
        r["advice"] = [("re-measure: need 400-700 nm, steps of 20 nm or less", 1.0)]
        return r
    cct, duv = color.cct_duv(clean)
    score = color.match_score(clean, cct)
    r.update(cct=round(cct), duv=round(duv, 4), match=round(score))
    z, text = {}, {}
    def add(flag, urgency, advice):
        r["flags"].append(flag)
        z[flag], text[flag] = urgency, advice

    if abs(cct-target_k) > 250:
        shift, g = gel(cct, target_k)
        add("cct", abs(shift)/40, f"{g} on the light ({shift:+.0f} mired), or set camera WB to {cct:.0f}K")
    if abs(duv) > .006:
        add("tint", abs(duv)/.006, "add minus-green" if duv > 0 else "add plus-green")
    if score < 90:
        add("spectrum", (90-score)/10, "poor spectral match: try a higher-fidelity source and test skin tones")
    if lux is None:
        r["unchecked"].append("exposure")
    else:
        stops = math.log2(max(lux, 1e-6)/target_lux)
        r["stops"] = round(stops, 2)
        if abs(stops) > .5:
            add("exposure", 2*abs(stops), f"{'cut' if stops > 0 else 'add'} {abs(stops):.1f} stops")
    pct = flicker_percent(flicker)
    if pct is None:
        r["unchecked"].append("flicker")
    else:
        r["flicker_pct"] = round(pct, 1)
        if pct > 5:
            add("flicker", 10, "flicker: use a flicker-free source/mode or match shutter to mains; shoot a test")

    if z:
        p = softmax(z)
        r["advice"] = [(text[k], round(p[k], 2)) for k in sorted(p, key=p.get, reverse=True)]
    if "flicker" not in r["flags"]:
        r["status"] = "AMBER" if z or r["unchecked"] else "GREEN"
    return r
