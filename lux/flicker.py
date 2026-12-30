"""Temporal light modulation metrics and sampling-adequacy assessment."""
import cmath
import math

from . import validate

MAX_SAMPLES = 4096


def metrics(samples, rate_hz=None, shutter_s=None):
    """Preserve the original metrics API: percent flicker, index and DFT bin."""
    if not isinstance(samples, (list, tuple)):
        raise ValueError("flicker samples must be a list or tuple")
    n = len(samples)
    if not 4 <= n <= MAX_SAMPLES:
        raise ValueError("flicker needs 4 to {} samples".format(MAX_SAMPLES))
    values = [validate.number(sample, "flicker sample") for sample in samples]
    if max(values) <= 0:
        raise ValueError("flicker samples must not all be zero")
    if rate_hz is not None:
        validate.number(rate_hz, "sample rate", True)
    if shutter_s is not None:
        validate.number(shutter_s, "shutter", True)

    scale = max(values)
    normalized = [sample / scale for sample in values]
    low, high = min(normalized), max(normalized)
    mean = sum(normalized) / n
    total = sum(normalized)
    result = {
        "percent": 100.0 * (high - low) / (high + low),
        "index": sum(max(0.0, sample - mean) for sample in normalized) / total,
    }
    if rate_hz is not None and high > low:
        mags = {
            k: abs(sum(
                (sample - mean) * cmath.exp(-2j * math.pi * k * i / n)
                for i, sample in enumerate(normalized)
            ))
            for k in range(1, n // 2 + 1)
        }
        dominant_bin = max(mags, key=mags.get)
        result["frequency_hz"] = dominant_bin * rate_hz / n
        result["resolution_hz"] = rate_hz / n
        result["nyquist_hz"] = rate_hz / 2.0
        result["sample_duration_s"] = (n - 1) / rate_hz
        result["dominant_bin"] = dominant_bin
        if shutter_s is not None:
            cycles = result["frequency_hz"] * shutter_s
            result["shutter_cycles"] = cycles
            result["banding_risk"] = (
                "lower" if cycles >= 0.9 and abs(cycles - round(cycles)) < 0.03
                else "elevated"
            )
    if not all(
        math.isfinite(value)
        for value in result.values()
        if not isinstance(value, str)
    ):
        raise ValueError("flicker parameters too large: calculation overflowed")
    return result


def analyze_waveform(samples, rate_hz, max_expected_frequency_hz=None,
                     min_observed_cycles=5, shutter_s=None):
    """Assess a sampled waveform without pretending unknown bandwidth is known.

    max_expected_frequency_hz is the highest modulation frequency the
    acquisition is intended to resolve. Nyquist and a conservative 5x
    oversampling target are reported separately. Without an expected upper
    frequency, aliasing adequacy is UNKNOWN.
    """
    validate.number(rate_hz, "sample rate", True)
    validate.number(min_observed_cycles, "minimum observed cycles", True)
    if max_expected_frequency_hz is not None:
        validate.number(max_expected_frequency_hz, "maximum expected frequency", True)
    result = metrics(samples, rate_hz, shutter_s)
    duration = (len(samples) - 1) / rate_hz
    nyquist = rate_hz / 2.0
    result["sampling"] = {
        "sample_count": len(samples),
        "sample_rate_hz": float(rate_hz),
        "record_duration_s": duration,
        "frequency_resolution_hz": 1.0 / duration if duration else None,
        "nyquist_hz": nyquist,
        "max_expected_frequency_hz": max_expected_frequency_hz,
        "status": "UNKNOWN",
        "aliasing_warning": "UNKNOWN: no upper modulation-frequency bound supplied",
    }
    if max_expected_frequency_hz is None:
        return result

    expected = float(max_expected_frequency_hz)
    cycles = duration * expected
    result["sampling"]["expected_cycles_in_record"] = cycles
    if expected > nyquist:
        result["sampling"]["status"] = "INADEQUATE"
        result["sampling"]["aliasing_warning"] = (
            "EXPECTED_MODULATION_EXCEEDS_NYQUIST; ALIASING IS UNAVOIDABLE"
        )
    elif rate_hz < 5.0 * expected:
        result["sampling"]["status"] = "INADEQUATE"
        result["sampling"]["aliasing_warning"] = (
            "OVERSAMPLING_BELOW_5X_TARGET; FREQUENCY_ESTIMATE IS NOT ROBUST"
        )
    elif cycles < min_observed_cycles:
        result["sampling"]["status"] = "INADEQUATE"
        result["sampling"]["aliasing_warning"] = (
            "RECORD_TOO_SHORT_FOR_MINIMUM_EXPECTED_CYCLES"
        )
    else:
        result["sampling"]["status"] = "ADEQUATE_FOR_DECLARED_BAND"
        result["sampling"]["aliasing_warning"] = (
            "No aliasing warning for the declared bandwidth; out-of-band energy is not assessed"
        )
    return result
