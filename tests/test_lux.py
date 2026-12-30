import math, unittest
from lux import color, engine

class Lux(unittest.TestCase):
    def test_blackbody(self):
        for T in (3200, 5600):
            cct, duv = color.cct_duv(color.planck(T))
            self.assertAlmostEqual(cct, T, delta=40)
            self.assertLess(abs(duv), .001)
    def test_d65_like_tint_sign(self):
        green = [(l, p*(1 + .5*math.exp(-((l-540)/30)**2))) for l, p in color.planck(5600)]
        self.assertGreater(color.cct_duv(green)[1], .006)
    def test_gel_direction(self):
        self.assertEqual(engine.gel(5600, 3200)[1], "full CTO")
        self.assertEqual(engine.gel(3200, 5600)[1], "full CTB")
    def test_flicker_is_red(self):
        r = engine.analyze(color.planck(5600), 800, [70, 130, 70, 130])
        self.assertEqual(r["status"], "RED")
    def test_unknown_never_green(self):
        self.assertEqual(engine.analyze(color.planck(5600))["status"], "AMBER")
        self.assertEqual(engine.analyze(None)["status"], "RED")
    def test_all_good(self):
        r = engine.analyze(color.planck(5600), 800, [100]*8)
        self.assertEqual(r["status"], "GREEN")
