"""Measured spectral gel transmission.

Transmission profiles are wavelength/transmission pairs. Values are fractions
in [0, 1]. Interpolation is piecewise linear and extrapolation is forbidden.
A profile's provenance is descriptive metadata supplied by the caller; Lux
does not authenticate manufacturers or measurement instruments.
"""
from dataclasses import dataclass
import math
import os
from bisect import bisect_right
from itertools import islice

from . import color, data, validate


@dataclass(frozen=True)
class GelProfile:
    """Immutable measured or explicitly synthetic transmission profile."""

    samples: tuple
    name: str = "unnamed"
    provenance: str = "UNKNOWN"
    data_status: str = "USER_SUPPLIED"


def validate_profile(samples):
    """Return validated immutable wavelength/transmission samples."""
    try:
        pairs = list(islice(iter(samples), 10001))
    except (TypeError, ValueError):
        raise ValueError("gel profile must be an iterable of (nm, transmission) pairs")
    if len(pairs) > 10000:
        raise ValueError("gel profile exceeds 10000 measurements")
    if len(pairs) < 2:
        raise ValueError("gel profile needs at least 2 measurements")
    clean = []
    for pair in pairs:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError("gel profile must contain exactly two values per measurement")
        wavelength, transmission = pair
        validate.number(wavelength, "gel wavelength", True)
        validate.number(transmission, "gel transmission")
        if transmission > 1.0:
            raise ValueError("gel transmission must be between 0 and 1")
        clean.append((float(wavelength), float(transmission)))
    if any(right[0] <= left[0] for left, right in zip(clean, clean[1:])):
        raise ValueError("gel wavelengths must be strictly increasing and unique")
    return tuple(clean)


def create_profile(samples, name="unnamed", provenance="UNKNOWN", synthetic=False):
    """Create a validated profile without implying manufacturer verification."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("gel profile name must be a non-empty string")
    if not isinstance(provenance, str) or not provenance.strip():
        raise ValueError("gel provenance must be a non-empty string")
    if not isinstance(synthetic, bool):
        raise ValueError("synthetic must be a boolean")
    return GelProfile(
        samples=validate_profile(samples),
        name=name.strip(),
        provenance=provenance.strip(),
        data_status="SYNTHETIC" if synthetic else "USER_SUPPLIED",
    )


def load_csv(path, name=None, provenance="UNKNOWN", synthetic=False):
    """Load a two-column wavelength_nm,transmission CSV using bounded Lux IO.

    The existing bounded loader accepts one optional header row. No network
    access or manufacturer database lookup occurs.
    """
    if not isinstance(path, str) or not path:
        raise ValueError("gel CSV path must be a non-empty string")
    samples = data.load(path, 2)
    return create_profile(
        samples,
        name=name or os.path.basename(path),
        provenance=provenance,
        synthetic=synthetic,
    )


def _coerce_profile(profile):
    if isinstance(profile, GelProfile):
        samples = validate_profile(profile.samples)
        if profile.data_status not in ("SYNTHETIC", "USER_SUPPLIED"):
            raise ValueError("gel profile data_status must be SYNTHETIC or USER_SUPPLIED")
        if not isinstance(profile.name, str) or not profile.name.strip():
            raise ValueError("gel profile name must be a non-empty string")
        if not isinstance(profile.provenance, str) or not profile.provenance.strip():
            raise ValueError("gel profile provenance must be a non-empty string")
        return GelProfile(samples, profile.name, profile.provenance, profile.data_status)
    return create_profile(profile)


def _interpolate_samples(samples, wavelength_nm):
    if wavelength_nm < samples[0][0] or wavelength_nm > samples[-1][0]:
        raise ValueError("gel profile does not cover requested wavelength; extrapolation is forbidden")
    index = bisect_right(samples, (wavelength_nm, float("inf")))
    if index == 0:
        return samples[0][1]
    if index >= len(samples):
        return samples[-1][1]
    left_nm, left_t = samples[index - 1]
    right_nm, right_t = samples[index]
    if wavelength_nm == left_nm:
        return left_t
    fraction = (wavelength_nm - left_nm) / (right_nm - left_nm)
    return left_t + (right_t - left_t) * fraction


def interpolate(profile, wavelength_nm):
    """Piecewise-linear transmission at wavelength_nm; never extrapolate."""
    profile = _coerce_profile(profile)
    validate.number(wavelength_nm, "wavelength", True)
    return _interpolate_samples(profile.samples, float(wavelength_nm))


def apply_transmission(source_spd, profile):
    """Multiply source spectral power by one measured transmission profile.

    The gel must cover the complete sampled source wavelength range. Source
    sample wavelengths are retained; no spectral extrapolation is performed.
    """
    source = validate.spectrum(source_spd)
    profile = _coerce_profile(profile)
    if source[0][0] < profile.samples[0][0] or source[-1][0] > profile.samples[-1][0]:
        raise ValueError("gel profile must cover the complete source SPD wavelength range")
    corrected = [
        (wavelength, power * _interpolate_samples(profile.samples, wavelength))
        for wavelength, power in source
    ]
    if not any(power > 0.0 for _, power in corrected):
        raise ValueError("gel transmission removes all sampled source energy")
    if not all(math.isfinite(power) for _, power in corrected):
        raise ValueError("corrected spectrum contains non-finite power")
    return corrected


def apply_stacked_transmission(source_spd, profiles):
    """Apply multiple measured profiles multiplicatively in the supplied order."""
    try:
        stack = list(profiles)
    except (TypeError, ValueError):
        raise ValueError("profiles must be an iterable of gel profiles")
    if not stack:
        raise ValueError("at least one gel profile is required")
    result = validate.spectrum(source_spd)
    for profile in stack:
        result = apply_transmission(result, profile)
    return result


def _color_summary(spectrum):
    xyz = color.xyz(spectrum)
    chromaticity = color.chromaticity(spectrum)
    cct, duv = color.cct_duv(spectrum)
    return {
        "xyz": [float(value) for value in xyz],
        "chromaticity": chromaticity,
        "cct_kelvin": None if cct is None else float(cct),
        "duv": float(duv),
    }


def analyze_correction(source_spd, profiles):
    """Return before/after colorimetric summaries and profile provenance."""
    source = validate.spectrum(source_spd)
    stack = list(profiles)
    corrected = apply_stacked_transmission(source, stack)
    return {
        "method": "piecewise-linear measured transmission; multiplicative stack",
        "extrapolation": "forbidden",
        "profiles": [
            {
                "name": _coerce_profile(profile).name,
                "provenance": _coerce_profile(profile).provenance,
                "data_status": _coerce_profile(profile).data_status,
                "measurement_count": len(_coerce_profile(profile).samples),
                "wavelength_range_nm": [
                    _coerce_profile(profile).samples[0][0],
                    _coerce_profile(profile).samples[-1][0],
                ],
            }
            for profile in stack
        ],
        "before": _color_summary(source),
        "after": _color_summary(corrected),
        "corrected_spd": corrected,
    }


def correction_report(source_spd, profiles):
    """Return a deterministic JSON-serializable correction report."""
    return analyze_correction(source_spd, profiles)
