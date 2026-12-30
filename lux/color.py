"""Spectrum -> colorimetry. Spectra are lists of (nm, power)."""
import math
from . import validate

def _g(x, mu, a, b):
    return math.exp(-0.5 * ((x - mu) / (a if x < mu else b)) ** 2)

def cmf(l):
    """CIE 1931 2-degree analytic fit (Wyman, Sloan, Shirley 2013)."""
    return (1.056*_g(l,599.8,37.9,31.0) + .362*_g(l,442.0,16.0,26.7) - .065*_g(l,501.1,20.4,26.2),
            .821*_g(l,568.8,46.9,40.5) + .286*_g(l,530.9,16.3,31.1),
            1.217*_g(l,437.0,11.8,36.0) + .681*_g(l,459.0,26.0,13.8))

def planck(T):
    validate.number(T, "blackbody temperature", True)
    return [(l, 1 / ((l*1e-9)**5 * math.expm1(1.4388e-2 / (l*1e-9*T)))) for l in range(380, 781, 5)]

def xyz(spec):
    spec = validate.spectrum(spec)
    out = [0.0, 0.0, 0.0]
    for (l0, p0), (l1, p1) in zip(spec, spec[1:]):
        for i, c in enumerate(cmf((l0+l1)/2)):
            out[i] += c * (p0+p1)/2 * (l1-l0)
    if not all(map(math.isfinite, out)):
        raise ValueError("spectral values too large: integration overflowed")
    return out

def uv(spec):
    """CIE 1960 UCS, the space Duv and CCT are defined in."""
    X, Y, Z = xyz(spec)
    d = X + 15*Y + 3*Z
    if d <= 0:
        raise ValueError("spectrum has no visible energy")
    return 4*X/d, 6*Y/d

_LOCUS = [(T, uv(planck(T))) for T in (1000 * 20**(i/300) for i in range(301))]

def chromaticity(spec):
    X, Y, Z = xyz(spec)
    d = X + Y + Z
    if d <= 0:
        raise ValueError("spectrum has no visible energy")
    x, y = X/d, Y/d
    k = -2*x + 12*y + 3
    return {"x": x, "y": y, "u_prime": 4*x/k, "v_prime": 9*y/k}

def cct_duv(spec):
    """(CCT, Duv). CCT is None outside |Duv| <= 0.05 or 1000-20000 K."""
    u, v = uv(spec)
    T, (pu, pv) = min(_LOCUS, key=lambda r: math.dist((u, v), r[1]))
    duv = math.copysign(math.dist((u, v), (pu, pv)), v - pv)
    if abs(duv) > .05 or T <= _LOCUS[0][0] or T >= _LOCUS[-1][0] * .999:
        T = None
    return T, duv

def match_score(spec, cct):
    """8-band similarity to a blackbody, 0-100. NOT CRI or TLCI."""
    spec = validate.spectrum(spec)
    validate.kelvin(cct, "CCT")
    def bands(samples):
        b = [0.0]*8
        visible = [(l, p) for l, p in samples if 400 <= l < 700]
        if not visible:
            raise ValueError("no energy between 400 and 700 nm")
        peak = max(p for _, p in visible)
        if peak <= 0:
            raise ValueError("no energy between 400 and 700 nm")
        for l, p in visible:
            b[int((l-400) // 37.5)] += p / peak
        total = sum(b)
        if total <= 0 or not math.isfinite(total):
            raise ValueError("spectral match normalization failed")
        return [x/total for x in b]
    dev = sum(abs(a-b) for a, b in zip(bands(spec), bands(planck(cct)))) / 8
    return max(0.0, 100 * (1 - 2.5*dev))
