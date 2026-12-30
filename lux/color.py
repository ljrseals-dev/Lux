"""Spectrum-to-colorimetry calculations.

The CMF implementation is the Wyman, Sloan & Shirley analytic approximation,
not an official CIE tabulation. Spectra are (wavelength_nm, linear_power).
"""
import math
from functools import lru_cache

from . import validate

# CODATA-compatible second radiation constant, c2 = h*c/k_B (m K).
_C2_M_K = 1.438776877e-2
_CCT_MIN_K = 1000.0
_CCT_MAX_K = 20000.0
_LOCUS_MIN_K = 900.0
_LOCUS_MAX_K = 22000.0


def _g(x, mu, a, b):
    return math.exp(-0.5 * ((x - mu) / (a if x < mu else b)) ** 2)


@lru_cache(maxsize=4096)
def cmf(l):
    """Return analytic-fit CIE 1931 2-degree x-bar, y-bar, z-bar values.

    This is the Wyman, Sloan & Shirley (2013) approximation; it is not the
    official tabulated CIE 1931 2-degree dataset.
    """
    l = float(l)
    if not math.isfinite(l) or l <= 0:
        raise ValueError("wavelength must be finite and positive")
    return (
        1.056 * _g(l, 599.8, 37.9, 31.0)
        + 0.362 * _g(l, 442.0, 16.0, 26.7)
        - 0.065 * _g(l, 501.1, 20.4, 26.2),
        0.821 * _g(l, 568.8, 46.9, 40.5)
        + 0.286 * _g(l, 530.9, 16.3, 31.1),
        1.217 * _g(l, 437.0, 11.8, 36.0)
        + 0.681 * _g(l, 459.0, 26.0, 13.8),
    )


def planck(T):
    """Return relative Planck spectral radiance samples from 380-780 nm.

    Wavelengths are converted from nm to metres before evaluating Planck's
    spectral-radiance shape. The common 2*h*c**2 factor is omitted because
    this API returns a relative spectrum used for chromaticity/matching.
    """
    validate.number(T, "blackbody temperature", True)
    out = []
    for wavelength_nm in range(380, 781, 5):
        wavelength_m = wavelength_nm * 1e-9
        exponent = _C2_M_K / (wavelength_m * T)
        if exponent > 700.0:
            power = 0.0
        else:
            denominator = wavelength_m ** 5 * math.expm1(exponent)
            if denominator == 0.0:
                raise ValueError("blackbody temperature is outside numeric range")
            power = 1.0 / denominator
        if not math.isfinite(power):
            raise ValueError("blackbody calculation overflowed")
        out.append((wavelength_nm, power))
    if not any(power > 0.0 for _, power in out):
        raise ValueError("blackbody spectrum underflowed at this temperature")
    return out


def _fine(spec):
    """Yield midpoint samples with widths <=1 nm using linear interpolation.

    No extrapolation is performed. The 1 nm cap is a numerical integration
    resolution, not a claim that unmeasured narrow spectral features are known.
    """
    for (l0, p0), (l1, p1) in zip(spec, spec[1:]):
        if l1 - l0 > 2000:
            raise ValueError("wavelength gap too large")
        n = max(1, math.ceil(l1 - l0))
        width = (l1 - l0) / n
        for i in range(n):
            fraction = (i + 0.5) / n
            yield l0 + fraction * (l1 - l0), p0 + (p1 - p0) * fraction, width


@lru_cache(maxsize=64)
def _integration_weights(wavelengths):
    """Precompute linear XYZ weights for a validated wavelength grid.

    This is algebraically equivalent to _fine() midpoint integration: each
    midpoint's interpolated power is distributed linearly to its two source
    samples. Caching avoids repeating CMF evaluation for repeated SPD grids.
    """
    weights = [[0.0, 0.0, 0.0] for _ in wavelengths]
    for index, (left, right) in enumerate(zip(wavelengths, wavelengths[1:])):
        gap = right - left
        if gap > 2000:
            raise ValueError("wavelength gap too large")
        count = max(1, math.ceil(gap))
        width = gap / count
        for sample in range(count):
            fraction = (sample + 0.5) / count
            functions = cmf(left + fraction * gap)
            for channel in range(3):
                contribution = functions[channel] * width
                weights[index][channel] += contribution * (1.0 - fraction)
                weights[index + 1][channel] += contribution * fraction
    return tuple(tuple(row) for row in weights)


def xyz(spec):
    """Integrate a spectrum against the analytic-fit CMFs to obtain XYZ."""
    spec = validate.spectrum(spec)
    if len(spec) <= 4096:
        weights = _integration_weights(tuple(wavelength for wavelength, _ in spec))
        out = [
            sum(power * weights[index][channel]
                for index, (_, power) in enumerate(spec))
            for channel in range(3)
        ]
    else:
        # Avoid retaining large wavelength grids in the bounded cache.
        out = [0.0, 0.0, 0.0]
        for wavelength, power, width in _fine(spec):
            functions = cmf(wavelength)
            for channel in range(3):
                out[channel] += functions[channel] * power * width
    if not all(math.isfinite(value) for value in out):
        raise ValueError("spectral values too large: integration overflowed")
    return out


def _lift(spec):
    """Lift only extremely weak spectra for ratio-only calculations.

    Very large absolute inputs are deliberately retained so the established
    M2 overflow rejection remains fail-closed.
    """
    spec = validate.spectrum(spec)
    peak = max(power for _, power in spec)
    if 0.0 < peak < 1e-100:
        return [(wavelength, power / peak) for wavelength, power in spec]
    return spec

def uv(spec):
    """Return CIE 1960 UCS (u, v), used for CCT and Duv."""
    X, Y, Z = xyz(_lift(spec))
    denominator = X + 15.0 * Y + 3.0 * Z
    if denominator <= 0.0 or not math.isfinite(denominator):
        raise ValueError("spectrum has no visible energy")
    return 4.0 * X / denominator, 6.0 * Y / denominator


# Planckian locus samples always use the same 5 nm grid. These cached
# integration weights are exactly equivalent to xyz()'s 1 nm midpoint rule.
_PLANCK_WAVELENGTHS = tuple(range(380, 781, 5))
_PLANCK_WEIGHTS = _integration_weights(_PLANCK_WAVELENGTHS)


@lru_cache(maxsize=4096)
def _planck_uv(temperature):
    """Fast Planckian UCS evaluation using the exact cached XYZ weights."""
    validate.number(temperature, "blackbody temperature", True)
    xyz_values = [0.0, 0.0, 0.0]
    for index, wavelength_nm in enumerate(_PLANCK_WAVELENGTHS):
        wavelength_m = wavelength_nm * 1e-9
        exponent = _C2_M_K / (wavelength_m * temperature)
        if exponent > 700.0:
            power = 0.0
        else:
            denominator = wavelength_m ** 5 * math.expm1(exponent)
            if denominator == 0.0:
                raise ValueError("blackbody temperature is outside numeric range")
            power = 1.0 / denominator
        if not math.isfinite(power):
            raise ValueError("blackbody calculation overflowed")
        for channel in range(3):
            xyz_values[channel] += power * _PLANCK_WEIGHTS[index][channel]
    X, Y, Z = xyz_values
    denominator = X + 15.0 * Y + 3.0 * Z
    if denominator <= 0.0 or not math.isfinite(denominator):
        raise ValueError("blackbody spectrum has no visible energy")
    return 4.0 * X / denominator, 6.0 * Y / denominator


# Grid extends beyond the supported range so exact 1000 K and 20000 K
# endpoints can be refined without making the supported range a search edge.
_GRID = [_LOCUS_MIN_K * (_LOCUS_MAX_K / _LOCUS_MIN_K) ** (i / 300.0)
         for i in range(301)]
_LOCUS = [_planck_uv(temperature) for temperature in _GRID]


@lru_cache(maxsize=4096)
def _nearest(point):
    """Coarse locus search followed by golden-section refinement in log(T)."""
    index = min(range(len(_GRID)),
                key=lambda i: math.dist(point, _LOCUS[i]))
    lo = math.log(_GRID[max(index - 1, 0)])
    hi = math.log(_GRID[min(index + 1, len(_GRID) - 1)])
    golden = (math.sqrt(5.0) - 1.0) / 2.0

    def distance(log_temperature):
        return math.dist(point, _planck_uv(math.exp(log_temperature)))

    for _ in range(16):
        left = hi - golden * (hi - lo)
        right = lo + golden * (hi - lo)
        if distance(left) < distance(right):
            hi = right
        else:
            lo = left
    return math.exp((lo + hi) / 2.0)


def _signed_duv(point, temperature):
    """Signed perpendicular distance to the locus in CIE 1960 UCS.

    Positive is the conventional above-locus (green) side. The sign is
    established from the locus tangent in the direction of increasing
    temperature, not from the sign of the v-coordinate residual alone.
    """
    locus_point = _planck_uv(temperature)
    delta_u = point[0] - locus_point[0]
    delta_v = point[1] - locus_point[1]
    step = 1e-4
    lower = max(_LOCUS_MIN_K, temperature * math.exp(-step))
    upper = min(_LOCUS_MAX_K, temperature * math.exp(step))
    if upper <= lower:
        raise ValueError("cannot determine Planckian-locus tangent")
    lower_uv = _planck_uv(lower)
    upper_uv = _planck_uv(upper)
    span = math.log(upper) - math.log(lower)
    tangent_u = (upper_uv[0] - lower_uv[0]) / span
    tangent_v = (upper_uv[1] - lower_uv[1]) / span
    # For increasing temperature, the positive normal is (t_v, -t_u).
    normal_u, normal_v = tangent_v, -tangent_u
    norm = math.hypot(normal_u, normal_v)
    if norm == 0.0 or not math.isfinite(norm):
        raise ValueError("invalid Planckian-locus tangent")
    return (delta_u * normal_u + delta_v * normal_v) / norm


def chromaticity(spec):
    """Return CIE 1931 xy and CIE 1976 u'v' chromaticity coordinates."""
    X, Y, Z = xyz(_lift(spec))
    denominator = X + Y + Z
    if denominator <= 0.0 or not math.isfinite(denominator):
        raise ValueError("spectrum has no visible energy")
    x, y = X / denominator, Y / denominator
    k = -2.0 * x + 12.0 * y + 3.0
    if k <= 0.0 or not math.isfinite(k):
        raise ValueError("invalid chromaticity denominator")
    return {"x": x, "y": y, "u_prime": 4.0 * x / k,
            "v_prime": 9.0 * y / k}


def cct_duv(spec):
    """Return (CCT_K, signed_Duv); CCT is None outside the supported region.

    Duv is the signed perpendicular distance in CIE 1960 UCS. CCT is withheld
    when |Duv| > 0.05 or the nearest locus temperature is outside 1000-20000 K.
    """
    point = uv(spec)
    temperature = _nearest(point)
    # Clamp only tiny endpoint overshoots caused by finite search tolerance.
    # This does not extend the supported CCT domain for genuinely out-of-range
    # chromaticities.
    if _CCT_MIN_K - 0.05 <= temperature < _CCT_MIN_K:
        temperature = _CCT_MIN_K
    elif _CCT_MAX_K < temperature <= _CCT_MAX_K + 0.05:
        temperature = _CCT_MAX_K
    duv = _signed_duv(point, temperature)
    if abs(duv) > 0.05 or not _CCT_MIN_K <= temperature <= _CCT_MAX_K:
        return None, duv
    return temperature, duv


def match_score(spec, cct):
    """Return a proprietary 8-band SPD-shape similarity score (0-100).

    Each band is integrated over the scored 400-700 nm region using the
    piecewise-linear SPD between source samples. Power is normalized by the
    peak within that region before integration. This is not CRI, TLCI, TM-30,
    or a standardized color-rendering index.
    """
    spec = validate.spectrum(spec)
    validate.kelvin(cct, "CCT")

    def bands(samples):
        if samples[0][0] > 400.0 or samples[-1][0] < 700.0:
            raise ValueError("match score needs coverage of 400-700 nm")

        def visible_segments():
            for (left_w, left_p), (right_w, right_p) in zip(samples, samples[1:]):
                lo = max(left_w, 400.0)
                hi = min(right_w, 700.0)
                if hi <= lo:
                    continue
                gap = right_w - left_w
                if gap > 2000.0:
                    raise ValueError("wavelength gap too large")
                cursor = lo
                while cursor < hi:
                    band = min(7, int((cursor - 400.0) / 37.5))
                    boundary = 400.0 + (band + 1) * 37.5
                    stop = min(hi, boundary)
                    left_fraction = (cursor - left_w) / gap
                    right_fraction = (stop - left_w) / gap
                    power_left = left_p + (right_p - left_p) * left_fraction
                    power_right = left_p + (right_p - left_p) * right_fraction
                    yield band, stop - cursor, power_left, power_right
                    cursor = stop

        segments = list(visible_segments())
        peak = max(
            max(power_left, power_right)
            for _, _, power_left, power_right in segments
        ) if segments else 0.0
        if peak <= 0.0:
            raise ValueError("no energy between 400 and 700 nm")
        result = [0.0] * 8
        for band, width, power_left, power_right in segments:
            result[band] += (
                (power_left / peak) + (power_right / peak)
            ) * width / 2.0
        total = sum(result)
        if total <= 0.0 or not math.isfinite(total):
            raise ValueError("spectral match normalization failed")
        return [value / total for value in result]

    deviation = sum(
        abs(left - right)
        for left, right in zip(bands(spec), bands(planck(cct)))
    ) / 8.0
    return max(0.0, 100.0 * (1.0 - 2.5 * deviation))
