import math, os, tempfile, unittest
from lux import color, data, engine, flicker
from lux.__main__ import main

S, NAN = color.planck(5600), float("nan")

def file(text, suffix=".csv"):
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.write(fd, text.encode()); os.close(fd)
    return path

class Hardening(unittest.TestCase):
    def test_cie_illuminant_a(self):   # published CIE value
        c = color.chromaticity(color.planck(2856))
        self.assertAlmostEqual(c["x"], .44757, delta=.003)
        self.assertAlmostEqual(c["y"], .40745, delta=.003)
    def test_nonfinite_rejected(self):
        for kw in ({"lux": NAN}, {"lux": -5}, {"target_k": NAN}, {"target_lux": NAN},
                   {"flicker": [100, 100, NAN, 100]}, {"flicker": []}):
            with self.assertRaises(ValueError):
                engine.analyze(S, **kw)
        with self.assertRaises(ValueError):
            engine.gel(NAN, 5600)
    def test_out_of_domain(self):
        laser = [(l, math.exp(-((l-532)/5)**2)) for l in range(380, 781, 5)]
        for spec in (laser, color.planck(800)):
            r = engine.analyze(spec, 800, [100]*8)
            self.assertIsNone(r["cct"]); self.assertNotEqual(r["status"], "GREEN")
    def test_flicker_sine(self):
        x = [1 + .5*math.sin(2*math.pi*100*i/2000) for i in range(200)]
        m = flicker.metrics(x, 2000, .02)
        self.assertAlmostEqual(m["percent"], 50, delta=.1)
        self.assertAlmostEqual(m["index"], .5/math.pi, delta=.003)
        self.assertEqual((m["frequency_hz"], m["banding_risk"]), (100, "lower"))
    def test_imports(self):
        self.assertEqual(data.load(file("nm,power\n400,1\n"), 2), [[400, 1]])
        self.assertEqual(data.load(file('{"data":[[400,1]]}', ".json"), 2), [[400, 1]])
        for bad in ("400,1,9\n", "400,nan\n", "400,-1\n", "a\nb\n400,1\n", "", "1"*2_000_001):
            with self.assertRaises(ValueError):
                data.load(file(bad), 2)
    def test_mix(self):
        self.assertEqual(data.mix([S, S], [1, 1])[0][1], 2*S[0][1])
        with self.assertRaises(ValueError):
            data.mix([S, S[1:]], [1, 1])
    def test_cli(self):
        p = file("".join(f"{l},{v}\n" for l, v in S))
        for args in (["analyze", p], ["cct", p], ["validate", p], ["compare", p, p],
                     ["mix", p+"=1"], ["report", p, "--project", "a", "--id", "1"],
                     ["gels", "--source", "3200", "--target", "5600"]):
            self.assertEqual(main(args), 0, args)
        self.assertEqual(main(["analyze", p, "--lux", "nan"]), 2)
