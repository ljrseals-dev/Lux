"""Shared input contracts. Everything here raises ValueError."""
import math
from itertools import islice

MAX_SPECTRUM_SAMPLES = 10000

def _is_finite(value):
    try:
        return math.isfinite(value)
    except (OverflowError, TypeError, ValueError):
        return False

def number(v, name, positive=False):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ValueError(f"{name} must be a number")
    if not _is_finite(v) or v < 0 or (positive and v == 0):
        raise ValueError(f"{name} must be finite and {'positive' if positive else 'non-negative'}")
    return v

def kelvin(v, name):
    number(v, name, True)
    if not 1000 <= v <= 20000:
        raise ValueError(f"{name} must be within 1000-20000 K")
    return v

def spectrum(spec, sort=False):
    """Validate strictly increasing (wavelength_nm, linear_power) samples."""
    try:
        pairs = list(islice(iter(spec), MAX_SPECTRUM_SAMPLES + 1))
    except (TypeError, ValueError):
        raise ValueError("spectrum must be an iterable of (nm, power) pairs")
    if len(pairs) > MAX_SPECTRUM_SAMPLES:
        raise ValueError(f"spectrum exceeds {MAX_SPECTRUM_SAMPLES} samples")
    if len(pairs) < 2:
        raise ValueError("spectrum needs at least 2 samples")
    if sort:
        try:
            pairs.sort(key=lambda pair: pair[0])
        except (TypeError, IndexError):
            raise ValueError("spectrum samples must contain sortable wavelength values")
    clean = []
    for pair in pairs:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError("spectrum must contain exactly two values per sample")
        wavelength, power = pair
        number(wavelength, "wavelength", True)
        number(power, "spectral power")
        clean.append((wavelength, power))
    if any(b[0] <= a[0] for a, b in zip(clean, clean[1:])):
        raise ValueError("wavelengths must be strictly increasing (no duplicates)")
    return clean
