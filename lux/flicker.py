"""Percent flicker, flicker index, dominant frequency, shutter indicator."""
import cmath, math
from . import validate

MAX_SAMPLES = 4096

def metrics(samples, rate_hz=None, shutter_s=None):
    if not isinstance(samples, (list, tuple)):
        raise ValueError("flicker samples must be a list or tuple")
    n = len(samples)
    if not 4 <= n <= MAX_SAMPLES:
        raise ValueError(f"flicker needs 4 to {MAX_SAMPLES} samples")
    values = [validate.number(s, "flicker sample") for s in samples]
    if max(values) <= 0:
        raise ValueError("flicker samples must not all be zero")
    if rate_hz is not None:
        validate.number(rate_hz, "sample rate", True)
    if shutter_s is not None:
        validate.number(shutter_s, "shutter", True)

    # Normalize before sums/DFT to avoid overflow for large but finite samples.
    scale = max(values)
    normalized = [s / scale for s in values]
    lo, hi = min(normalized), max(normalized)
    mean = sum(normalized) / n
    total = sum(normalized)
    out = {"percent": 100 * (hi - lo) / (hi + lo),
           "index": sum(max(0, s - mean) for s in normalized) / total}
    if rate_hz is not None and hi > lo:
        mags = {k: abs(sum((s - mean) * cmath.exp(-2j * math.pi * k * i / n)
                           for i, s in enumerate(normalized)))
                for k in range(1, n // 2 + 1)}
        out["frequency_hz"] = max(mags, key=mags.get) * rate_hz / n
        out["resolution_hz"] = rate_hz / n
        if shutter_s is not None:
            cycles = out["frequency_hz"] * shutter_s
            out["shutter_cycles"] = cycles
            out["banding_risk"] = "lower" if cycles >= .9 and abs(cycles - round(cycles)) < .03 else "elevated"
    if not all(math.isfinite(v) for v in out.values() if not isinstance(v, str)):
        raise ValueError("flicker parameters too large: calculation overflowed")
    return out
