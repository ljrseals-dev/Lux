"""Measured spectral gel transmission.

Transmission profiles are wavelength/transmission pairs. Values are fractions
in [0, 1]. Interpolation is piecewise linear and extrapolation is forbidden.
A profile's provenance is descriptive metadata supplied by the caller; Lux
does not authenticate manufacturers or measurement instruments.
"""
from dataclasses import dataclass
import math
import os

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
        pairs = list(samples)
    except (TypeError, ValueError):
        raise ValueError("gel profile must be an iterable of (nm, transmission) pairs")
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
        return GelProfile(samples, profile.name, profile.provenance, profile.data_status)
    return create_profile(profile)


def interpolate(profile, wavelength_nm):
    """Piecewise-linear transmission at wavelength_nm; never extrapolate."""
    profile = _coerce_profile(profile)
    validate.number(wavelength_nm, "wavelength", True)
    wavelength_nm = float(wavelength_nm)
    samples = profile.samples
    if wavelength_nm < samples[0][0] or wavelength_nm > samples[-1][0]:
        raise ValueError("gel profile does not cover requested wavelength; extrapolation is forbidden")
    for (left_nm, left_t), (right_nm, right_t) in zip(samples, samples[1:]):
        if left_nm <= wavelength_nm <= right_nm:
            if wavelength_nm == left_nm:
                return left_t
            if wavelength_nm == right_nm:
                return right_t
            fraction = (wavelength_nm - left_nm) / (right_nm - left_nm)
            return left_t + (right_t - left_t) * fraction
    raise ValueError("gel interpolation failed")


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
        (wavelength, power * interpolate(profile, wavelength))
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
