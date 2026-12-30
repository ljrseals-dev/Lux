import json
import os
import tempfile
import unittest

from lux import color, fixtures


class FixtureTests(unittest.TestCase):
    def setUp(self):
        spectrum = color.planck(5600)
        self.left = fixtures.from_dict({
            "manufacturer": "Example (synthetic)",
            "model": "A",
            "category": "LED",
            "source_type": "synthetic SPD",
            "spectrum": spectrum,
            "cct_kelvin": 5600,
            "duv": 0.001,
            "illuminance_lux": 800,
            "measurement_conditions": {"distance_m": 1},
            "source_provenance": {"kind": "synthetic_test_data"},
            "uncertainty": {"illuminance_lux": 5},
            "operating_limitations": ["synthetic only"],
        })
        self.right = fixtures.from_dict({
            "manufacturer": "Example (synthetic)",
            "model": "B",
            "category": "LED",
            "source_type": "synthetic SPD",
            "spectrum": [(w, p * 0.5) for w, p in spectrum],
            "cct_kelvin": 5700,
            "duv": -0.001,
            "illuminance_lux": 400,
            "verification_status": "UNVERIFIED",
        })

    def test_defaults_unknown_fields_and_unverified_status(self):
        record = fixtures.from_dict({"manufacturer": "X", "model": "Y"})
        self.assertEqual(record.category, "UNKNOWN")
        self.assertEqual(record.verification_status, "UNVERIFIED")
        self.assertIsNone(record.cct_kelvin)
        self.assertEqual(record.spectrum, ())

    def test_rejects_claimed_verified_status(self):
        with self.assertRaisesRegex(ValueError, "must remain UNVERIFIED"):
            fixtures.from_dict({
                "manufacturer": "X", "model": "Y",
                "verification_status": "INDEPENDENTLY_VERIFIED",
            })

    def test_signed_duv_is_supported(self):
        record = fixtures.from_dict({
            "manufacturer": "X", "model": "Y", "duv": -0.012,
        })
        self.assertEqual(record.duv, -0.012)

    def test_rejects_nonfinite_provenance_metadata(self):
        with self.assertRaisesRegex(ValueError, "finite JSON-compatible"):
            fixtures.from_dict({
                "manufacturer": "X", "model": "Y",
                "source_provenance": {"uncertainty": float("nan")},
            })

    def test_rejects_invalid_numeric_and_spectral_fields(self):
        invalid = [
            {"manufacturer": "X", "model": "Y", "cct_kelvin": 500},
            {"manufacturer": "X", "model": "Y", "illuminance_lux": -1},
            {"manufacturer": "X", "model": "Y", "spectrum": [(400, -1), (500, 1)]},
            {"manufacturer": "X", "model": "Y", "measurement_conditions": []},
        ]
        for record in invalid:
            with self.subTest(record=record):
                with self.assertRaises(ValueError):
                    fixtures.from_dict(record)

    def test_json_round_trip_is_deterministic(self):
        encoded = fixtures.export_json(self.left)
        decoded = fixtures.from_dict(json.loads(encoded))
        self.assertEqual(fixtures.export_json(decoded), encoded)
        self.assertIn('"verification_status": "UNVERIFIED"', encoded)

    def test_json_file_import_export(self):
        handle = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
        try:
            handle.write(fixtures.export_json(self.left))
            handle.close()
            loaded = fixtures.load_json(handle.name)
            self.assertEqual(loaded.model, "A")
            output = handle.name + ".out"
            fixtures.export_json(loaded, output)
            with open(output, encoding="utf-8") as source:
                self.assertEqual(source.read(), fixtures.export_json(loaded))
            os.unlink(output)
        finally:
            if os.path.exists(handle.name):
                os.unlink(handle.name)

    def test_comparison_available_and_unknown_fields(self):
        result = fixtures.compare(self.left, self.right)
        self.assertEqual(result["cct_difference_kelvin"], 100)
        self.assertEqual(result["duv_difference"], -0.002)
        self.assertEqual(result["illuminance_ratio"], 0.5)
        self.assertAlmostEqual(result["spectral_similarity"], 100.0)
        unknown = fixtures.compare(
            fixtures.from_dict({"manufacturer": "X", "model": "unknown"}),
            self.right,
        )
        self.assertIsNone(unknown["cct_difference_kelvin"])
        self.assertIn("cct_difference_kelvin", unknown["unknown"])

    def test_spectral_comparison_requires_identical_grid(self):
        changed = fixtures.from_dict({
            "manufacturer": "X", "model": "different grid",
            "spectrum": [(400, 1), (500, 1), (600, 1)],
        })
        base = fixtures.from_dict({
            "manufacturer": "X", "model": "base",
            "spectrum": [(400, 1), (500, 1), (600, 1)],
        })
        self.assertEqual(fixtures.compare(base, changed)["spectral_similarity"], 100.0)
        other_grid = fixtures.from_dict({
            "manufacturer": "X", "model": "other grid",
            "spectrum": [(400, 1), (550, 1), (600, 1)],
        })
        with self.assertRaisesRegex(ValueError, "identical wavelength grids"):
            fixtures.compare(base, other_grid)


if __name__ == "__main__":
    unittest.main()
