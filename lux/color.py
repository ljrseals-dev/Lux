"""Spectrum -> colorimetry. Spectra are lists of (nm, power)."""
import math
from functools import lru_cache
from . import validate

def _g(x, mu, a, b):
    return math.exp(-0.5 * ((x - mu) / (a if x < mu else b)) ** 2)

@lru_cache(maxsize=4096)
def cmf(l):
    """CIE 1931 2-degree analytic fit (Wyman, Sloan, Shirley 2013)."""
    return (1.056*_g(l,599.8,37.9,31.0) + .362*_g(l,442.0,16.0,26.7) - .065*_g(l,501.1,20.4,26.2),
            .821*_g(l,568.8,46.9,40.5) + .286*_g(l,530.9,16.3,31.1),
            1.217*_g(l,437.0,11.8,36.0) + .681*_g(l,459.0,26.0,13.8))

def planck(T):
    validate.number(T, "blackbody temperature", True)
    return [(l, 1 / ((l*1e-9)**5 * math.expm1(1.4388e-2 / (l*1e-9*T)))) for l in range(380, 781, 5)]

def _fine(spec):
    """(nm, power, width) in steps of 1 nm or less, linear between samples. No extrapolation."""
    for (l0, p0), (l1, p1) in zip(spec, spec[1:]):
        if l1 - l0 > 2000:
            raise ValueError("wavelength gap too large")
        n = max(1, math.ceil(l1 - l0))
        w = (l1 - l0) / n
        for i in range(n):
            yield l0 + (i+.5)*w, p0 + (p1-p0)*(i+.5)/n, w

def xyz(spec):
    spec = validate.spectrum(spec)
    out = [0.0, 0.0, 0.0]
    for l, p, w in _fine(spec):
        for i, c in enumerate(cmf(l)):
            out[i] += c * p * w
    if not all(map(math.isfinite, out)):
        raise ValueError("spectral values too large: integration overflowed")
    return out

def _lift(spec):
    """Rescale extremely weak spectra so ratios do not underflow."""
    spec = validate.spectrum(spec)
    peak = max(p for _, p in spec)
    return [(l, p/peak) for l, p in spec] if 0 < peak < 1e-100 else spec

def uv(spec):
    """CIE 1960 UCS, the space Duv and CCT are defined in."""
    X, Y, Z = xyz(_lift(spec))
    d = X + 15*Y + 3*Z
    if d <= 0:
        raise ValueError("spectrum has no visible energy")
    return 4*X/d, 6*Y/d

# Grid extends past the supported 1000-20000 K so the limits themselves can be resolved.
_GRID = [900 * (22000/900)**(i/300) for i in range(301)]
_LOCUS = [uv(planck(T)) for T in _GRID]

def _nearest(point):
    """Coarse grid, then golden-section search in log(T)."""
    i = min(range(len(_GRID)), key=lambda k: math.dist(point, _LOCUS[k]))
    lo = math.log(_GRID[max(i-1, 0)])
    hi = math.log(_GRID[min(i+1, len(_GRID)-1)])
    dist = lambda t: math.dist(point, uv(planck(math.exp(t))))
    g = (5**.5 - 1) / 2
    for _ in range(24):
        m1, m2 = hi - g*(hi-lo), lo + g*(hi-lo)
        if dist(m1) < dist(m2):
            hi = m2
        else:
            lo = m1
    return math.exp((lo+hi)/2)

def chromaticity(spec):
    X, Y, Z = xyz(_lift(spec))
    d = X + Y + Z
    if d <= 0:
        raise ValueError("spectrum has no visible energy")
    x, y = X/d, Y/d
    k = -2*x + 12*y + 3
    return {"x": x, "y": y, "u_prime": 4*x/k, "v_prime": 9*y/k}

def cct_duv(spec):
    """(CCT, Duv). CCT is None outside |Duv| <= 0.05 or 1000-20000 K."""
    u, v = uv(spec)
    T = _nearest((u, v))
    pu, pv = uv(planck(T))
    duv = math.copysign(math.dist((u, v), (pu, pv)), v - pv)
    if abs(duv) > .05 or not 999.5 <= T <= 20010:
        return None, duv
    return min(max(T, 1000.0), 20000.0), duv

def match_score(spec, cct):
    """8-band similarity to a blackbody, 0-100. NOT CRI or TLCI."""
    spec = validate.spectrum(spec)
    validate.kelvin(cct, "CCT")
    def bands(samples):
        if samples[0][0] > 400 or samples[-1][0] < 700:
            raise ValueError("match score needs coverage of 400-700 nm")
        b = [0.0]*8
        peak = max(p for _, p in samples)
        if peak <= 0:
            raise ValueError("no energy between 400 and 700 nm")
        for l, p, w in _fine(samples):
            if 400 <= l < 700:
                b[int((l-400) // 37.5)] += p / peak * w
        total = sum(b)
        if total <= 0 or not math.isfinite(total):
            raise ValueError("spectral match normalization failed")
        return [x/total for x in b]
    dev = sum(abs(a-b) for a, b in zip(bands(spec), bands(planck(cct)))) / 8
    return max(0.0, 100 * (1 - 2.5*dev))
