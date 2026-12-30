"""Percent flicker, flicker index, dominant frequency, shutter indicator."""
import cmath, math

MAX_SAMPLES = 4096

def metrics(samples, rate_hz=None, shutter_s=None):
    n = len(samples)
    if not 4 <= n <= MAX_SAMPLES:
        raise ValueError(f"flicker needs 4 to {MAX_SAMPLES} samples")
    if any(not math.isfinite(s) or s < 0 for s in samples) or max(samples) <= 0:
        raise ValueError("flicker samples must be finite, non-negative and not all zero")
    for v in (rate_hz, shutter_s):
        if v is not None and not (math.isfinite(v) and v > 0):
            raise ValueError("sample rate and shutter must be positive")
    lo, hi, mean = min(samples), max(samples), sum(samples)/n
    out = {"percent": 100*(hi-lo)/(hi+lo),
           "index": sum(max(0, s-mean) for s in samples) / sum(samples)}
    if rate_hz and hi > lo:
        mags = {k: abs(sum((s-mean)*cmath.exp(-2j*math.pi*k*i/n) for i, s in enumerate(samples)))
                for k in range(1, n//2 + 1)}
        out["frequency_hz"] = max(mags, key=mags.get) * rate_hz / n
        out["resolution_hz"] = rate_hz / n
        if shutter_s:
            c = out["frequency_hz"] * shutter_s
            out["shutter_cycles"] = c
            out["banding_risk"] = "lower" if c >= .9 and abs(c-round(c)) < .03 else "elevated"
    return out
