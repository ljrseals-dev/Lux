import csv
import os
import tempfile
import unittest

from lux import color, gel


class GelTransmissionTests(unittest.TestCase):
    def setUp(self):
        self.source = color.planck(5600)
        self.flat = gel.create_profile(
            [(380, 0.5), (780, 0.5)],
            name="synthetic neutral-density",
            provenance="synthetic unit-test profile",
            synthetic=True,
        )

    def test_profile_validation(self):
        self.assertEqual(gel.validate_profile([(400, 0), (700, 1)]),
                         ((400.0, 0.0), (700.0, 1.0)))
        for invalid in (
            [(400, -0.1), (700, 0.5)],
            [(400, 0.5), (700, 1.1)],
            [(400, 0.5), (400, 0.6)],
            [(500, 0.5), (400, 0.6)],
            [(400, float("nan")), (700, 0.5)],
            [(400, 0.5)],
        ):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    gel.validate_profile(invalid)

    def test_piecewise_linear_interpolation(self):
        profile = gel.create_profile([(400, 0.2), (500, 0.6), (600, 1.0)])
        self.assertAlmostEqual(gel.interpolate(profile, 450), 0.4)
        self.assertEqual(gel.interpolate(profile, 400), 0.2)
        self.assertEqual(gel.interpolate(profile, 600), 1.0)

    def test_no_extrapolation(self):
        profile = gel.create_profile([(400, 0.5), (700, 0.5)])
        for wavelength in (399.999, 700.001):
            with self.assertRaisesRegex(ValueError, "extrapolation is forbidden"):
                gel.interpolate(profile, wavelength)

    def test_source_must_be_fully_covered(self):
        profile = gel.create_profile([(400, 0.5), (700, 0.5)])
        with self.assertRaisesRegex(ValueError, "complete source SPD"):
            gel.apply_transmission(self.source, profile)

    def test_flat_transmission_scales_spd(self):
        corrected = gel.apply_transmission(self.source, self.flat)
        self.assertEqual(len(corrected), len(self.source))
        for (_, before), (_, after) in zip(self.source, corrected):
            self.assertAlmostEqual(after, before * 0.5, places=12)

    def test_stacked_profiles_multiply(self):
        half = self.flat
        quarter = gel.create_profile(
            [(380, 0.5), (780, 0.5)],
            name="synthetic half transmission",
            provenance="synthetic test",
            synthetic=True,
        )
        corrected = gel.apply_stacked_transmission(self.source, [half, quarter])
        for (_, before), (_, after) in zip(self.source, corrected):
            self.assertAlmostEqual(after, before * 0.25, places=12)

    def test_empty_stack_rejected(self):
        with self.assertRaisesRegex(ValueError, "at least one"):
            gel.apply_stacked_transmission(self.source, [])

    def test_zero_energy_output_rejected(self):
        opaque = gel.create_profile([(380, 0.0), (780, 0.0)], synthetic=True)
        with self.assertRaisesRegex(ValueError, "removes all"):
            gel.apply_transmission(self.source, opaque)

    def test_csv_import_and_synthetic_provenance(self):
        handle = tempfile.NamedTemporaryFile(mode="w", newline="", suffix=".csv", delete=False)
        try:
            writer = csv.writer(handle)
            writer.writerow(["wavelength_nm", "transmission"])
            writer.writerow([380, 0.8])
            writer.writerow([780, 0.7])
            handle.close()
            profile = gel.load_csv(
                handle.name,
                name="test profile",
                provenance="generated for unit test",
                synthetic=True,
            )
            self.assertEqual(profile.data_status, "SYNTHETIC")
            self.assertEqual(profile.provenance, "generated for unit test")
            self.assertEqual(len(profile.samples), 2)
        finally:
            if os.path.exists(handle.name):
                os.unlink(handle.name)

    def test_csv_rejects_transmission_above_one(self):
        handle = tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False)
        try:
            handle.write("wavelength,transmission\n380,0.5\n780,1.01\n")
            handle.close()
            with self.assertRaisesRegex(ValueError, "between 0 and 1"):
                gel.load_csv(handle.name)
        finally:
            if os.path.exists(handle.name):
                os.unlink(handle.name)

    def test_analysis_report_contains_before_after_and_provenance(self):
        report = gel.correction_report(self.source, [self.flat])
        self.assertIn("before", report)
        self.assertIn("after", report)
        self.assertEqual(report["profiles"][0]["data_status"], "SYNTHETIC")
        self.assertEqual(len(report["corrected_spd"]), len(self.source))
        self.assertIn("xyz", report["after"])


if __name__ == "__main__":
    unittest.main()
