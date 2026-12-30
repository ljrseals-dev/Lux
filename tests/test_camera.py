import math
import unittest

from lux import camera


class CameraAssessmentTests(unittest.TestCase):
    def setUp(self):
        self.samples = [
            1.0 + 0.4 * math.sin(2 * math.pi * 100 * i / 5000)
            for i in range(1000)
        ]

    def test_shutter_angle_exposure(self):
        result = camera.assess(
            self.samples, 5000, 24, shutter_angle_deg=180,
            max_expected_frequency_hz=200,
        )
        self.assertAlmostEqual(result["exposure_time_s"], 1 / 48)
        self.assertEqual(result["compatibility"], "ESTIMATE_ONLY")

    def test_shutter_time_exposure(self):
        result = camera.assess(
            self.samples, 5000, 25, shutter_time_s=0.02,
            max_expected_frequency_hz=200,
        )
        self.assertEqual(result["shutter_time_s"], 0.02)

    def test_missing_bandwidth_remains_unknown(self):
        result = camera.assess(self.samples, 5000, 24, shutter_angle_deg=180)
        self.assertEqual(result["compatibility"], "UNKNOWN_BANDWIDTH")
        self.assertEqual(result["rolling_shutter"]["status"], "UNKNOWN")

    def test_readout_timing_is_estimate_only(self):
        result = camera.assess(
            self.samples, 5000, 24, shutter_angle_deg=180,
            max_expected_frequency_hz=200, sensor_readout_time_s=0.01,
        )
        self.assertEqual(result["rolling_shutter"]["status"], "ESTIMATE_ONLY")
        self.assertAlmostEqual(
            result["rolling_shutter"]["cycles_during_readout"],
            result["temporal_measurement"]["frequency_hz"] * 0.01,
        )

    def test_requires_exactly_one_shutter_specification(self):
        with self.assertRaisesRegex(ValueError, "exactly one"):
            camera.assess(self.samples, 5000, 24)
        with self.assertRaisesRegex(ValueError, "exactly one"):
            camera.assess(self.samples, 5000, 24,
                          shutter_angle_deg=180, shutter_time_s=0.02)

    def test_invalid_shutter_angle(self):
        with self.assertRaisesRegex(ValueError, "360"):
            camera.assess(self.samples, 5000, 24, shutter_angle_deg=361)


if __name__ == "__main__":
    unittest.main()
