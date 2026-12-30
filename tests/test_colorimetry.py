import math, unittest
from lux import color

def mono(nm):
    return [(l, 1.0 if l == nm else 0.0) for l in range(380, 781, 5)]

def shaped(T, amount):
    """Synthetic: boost (+) or cut (-) green on a blackbody."""
    return [(l, p*(1 + amount*math.exp(-((l-540)/30)**2))) for l, p in color.planck(T)]

class Published(unittest.TestCase):
    """Published CIE 1931 2-degree chromaticities (quoted from secondary sources).
    Tolerance .002 covers the analytic CMF fit; it is NOT table conformance."""
    def near(self, spec, x, y):
        c = color.chromaticity(spec)
        self.assertAlmostEqual(c["x"], x, delta=.002)
        self.assertAlmostEqual(c["y"], y, delta=.002)
    def test_illuminant_a(self):
        self.near(color.planck(2856), .44757, .40745)
    def test_equal_energy(self):
        self.near([(l, 1.0) for l in range(360, 831, 5)], 1/3, 1/3)

class Synthetic(unittest.TestCase):
    """Self-consistency and mathematical cases, not external references."""
    def test_blackbody_round_trip(self):
        for T in (1000, 1001, 2856, 5600, 12200, 19999, 20000):
            cct, duv = color.cct_duv(color.planck(T))
            self.assertAlmostEqual(cct, T, delta=T*1e-4)
            self.assertLess(abs(duv), 1e-5)
    def test_outside_range(self):
        for T in (950, 21000):
            self.assertIsNone(color.cct_duv(color.planck(T))[0])
    def test_duv_sign(self):
        for T in (2500, 5600, 12000):
            self.assertGreater(color.cct_duv(shaped(T, .3))[1], 0)
            self.assertLess(color.cct_duv(shaped(T, -.3))[1], 0)
    def test_sampling(self):
        base = color.planck(5600)
        for step in (10, 20):
            s = [(l, p) for l, p in base if (l-380) % step == 0]
            self.assertAlmostEqual(color.cct_duv(s)[0], 5600, delta=15)
            self.assertGreater(color.match_score(s, 5600), 99.9)
    def test_scale_invariance(self):
        for k in (1e-300, 1e-15, 1e200):
            s = [(l, p*k) for l, p in color.planck(5600)]
            self.assertAlmostEqual(color.cct_duv(s)[0], 5600, delta=1)
    def test_monochromatic_and_zero(self):
        for nm in (450, 530, 630):
            self.assertIsNone(color.cct_duv(mono(nm))[0])
        with self.assertRaises(ValueError):
            color.cct_duv([(400, 0), (700, 0)])
    def test_score_needs_coverage(self):
        with self.assertRaises(ValueError):
            color.match_score([(500, 1), (600, 1)], 5600)

    def test_chromaticity_scale_invariance_across_extremes(self):
        base = color.chromaticity(color.planck(5600))
        for scale in (1e-300, 1e-150, 1e150, 1e200):
            scaled = [(wavelength, power * scale)
                      for wavelength, power in color.planck(5600)]
            result = color.chromaticity(scaled)
            self.assertAlmostEqual(result["x"], base["x"], places=12)
            self.assertAlmostEqual(result["y"], base["y"], places=12)

    def test_match_score_normalizes_only_visible_band(self):
        base = color.planck(5600)
        scaled_with_extreme_out_of_band_power = [
            (wavelength, power * 1e-150 if 400 <= wavelength <= 700 else 1e308)
            for wavelength, power in base
        ]
        self.assertAlmostEqual(
            color.match_score(scaled_with_extreme_out_of_band_power, 5600),
            color.match_score(base, 5600),
            places=10,
        )

    def test_planck_rejects_unrepresentable_underflow(self):
        with self.assertRaises(ValueError):
            color.planck(1e-300)

    def test_cmf_rejects_invalid_wavelength(self):
        for wavelength in (0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                color.cmf(wavelength)
