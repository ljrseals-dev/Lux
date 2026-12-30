import math, unittest
from lux import color, data, engine, flicker

S, INF, NAN = color.planck(5600), float("inf"), float("nan")

class Contracts(unittest.TestCase):
    def bad_spectra(self):
        return {"dup": S + [S[-1]], "neg": [(400, -1)] + S[5:],
                "nan": [(380, NAN)] + S[1:], "inf": [(380, INF)] + S[1:], "text": [("a", "b")]*20,
                "huge": [(l, 1e308) for l, _ in S], "zero": [(l, 0) for l, _ in S]}

    def test_bad_spectra_never_green(self):
        for name, spec in self.bad_spectra().items():
            with self.subTest(name):
                try:
                    result = engine.analyze(spec, 800, [100]*8)
                except ValueError:
                    continue
                self.assertEqual((result["status"], result["validity"]), ("RED", "invalid"))
        self.assertEqual(engine.analyze([])["validity"], "insufficient")

    def test_analyze_sorts_unsorted_spectrum(self):
        result = engine.analyze(S[::-1], 800, [100] * 8)
        self.assertEqual(result["validity"], "valid")

    def test_public_color_functions(self):
        for spec in ([], S[::-1], [(400, -1), (500, 1)], [(400, NAN), (500, 1)]):
            with self.assertRaises(ValueError):
                color.cct_duv(spec)

    def test_bad_scalars(self):
        for kwargs in ({"lux": INF}, {"lux": "5"}, {"target_k": INF},
                       {"target_k": 500}, {"target_lux": 0}):
            with self.assertRaises(ValueError):
                engine.analyze(S, **kwargs)
        for args in ((500, 5600), (3200, 1e9), (INF, 5600)):
            with self.assertRaises(ValueError):
                engine.gel(*args)

    def test_bad_flicker(self):
        for samples, rate in (([1, INF, 1, 1], None), ([1, "a", 1, 1], None),
                              ([1, 2, 1, 2], 0), ([1, 2, 1, 2], NAN)):
            with self.assertRaises(ValueError):
                flicker.metrics(samples, rate)

    def test_narrow_band_not_green(self):
        peaks = [(l, sum(math.exp(-((l-c)/6)**2) for c in (450, 540, 610))) for l, _ in S]
        result = engine.analyze(peaks, 800, [100]*8)
        self.assertNotEqual(result["status"], "GREEN")
        self.assertIn(result["validity"], ("limited", "unsupported"))

    def test_valid_unchanged(self):
        result = engine.analyze(S, 800, [100]*8)
        self.assertEqual((result["status"], result["validity"]), ("GREEN", "valid"))

    def test_large_integer_and_malformed_spectrum(self):
        from lux import validate
        for value in (10**10000, True, "400"):
            with self.assertRaises(ValueError):
                validate.number(value, "value")
        for spec in (((400, 1, 2), (500, 1)), ((400, 1), (500, 1, 2)),
                     [(400, 1), (400, 2)], [(0, 1), (500, 1)]):
            with self.assertRaises(ValueError):
                validate.spectrum(spec)
        from itertools import count
        with self.assertRaises(ValueError):
            validate.spectrum(((w, 1) for w in count(1)))

    def test_flicker_metadata_types_and_large_finite_values(self):
        for rate, shutter in (("1000", None), (True, None), (1000, "0.02"),
                              (float("inf"), None)):
            with self.assertRaises(ValueError):
                flicker.metrics([1, 2, 1, 2], rate, shutter)
        self.assertEqual(flicker.metrics([1e308, 1e308, 1e308, 1e308])["percent"], 0)

    def test_match_score_large_finite_power(self):
        large = [(l, 1e308) for l, _ in S]
        self.assertTrue(math.isfinite(color.match_score(large, 5600)))

    def test_csv_row_limit_and_invalid_columns(self):
        import os, tempfile
        fd, path = tempfile.mkstemp(suffix=".csv")
        try:
            os.write(fd, ("1\n" * (data.MAX_ROWS + 1)).encode())
            os.close(fd)
            with self.assertRaises(ValueError):
                data.load(path, 1)
            with self.assertRaises(ValueError):
                data.load(path, True)
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_mix_overflow(self):
        big = [(400, 1e308), (500, 1e308)]
        with self.assertRaises(ValueError):
            data.mix([big, big], [1, 1])
