import math
import unittest

from lux import flicker


class FlickerSamplingTests(unittest.TestCase):
    def test_original_metrics_contract_remains(self):
        result = flicker.metrics([1, 2, 1, 2], rate_hz=100, shutter_s=0.02)
        self.assertIn("percent", result)
        self.assertIn("index", result)
        self.assertIn("frequency_hz", result)
        self.assertIn("shutter_cycles", result)

    def test_unknown_bandwidth_is_not_called_adequate(self):
        samples = [1.0 + 0.5 * math.sin(2 * math.pi * i / 20) for i in range(200)]
        result = flicker.analyze_waveform(samples, 1000)
        self.assertEqual(result["sampling"]["status"], "UNKNOWN")
        self.assertIn("UNKNOWN", result["sampling"]["aliasing_warning"])

    def test_declared_band_adequacy(self):
        samples = [1.0 + 0.5 * math.sin(2 * math.pi * 100 * i / 5000) for i in range(1000)]
        result = flicker.analyze_waveform(
            samples, 5000, max_expected_frequency_hz=200, min_observed_cycles=5
        )
        self.assertEqual(result["sampling"]["status"], "ADEQUATE_FOR_DECLARED_BAND")

    def test_nyquist_aliasing_warning(self):
        result = flicker.analyze_waveform([1, 2, 1, 2] * 10, 100,
                                          max_expected_frequency_hz=60)
        self.assertEqual(result["sampling"]["status"], "INADEQUATE")
        self.assertIn("EXCEEDS_NYQUIST", result["sampling"]["aliasing_warning"])

    def test_undersampled_oversampling_ratio(self):
        result = flicker.analyze_waveform([1, 2, 1, 2] * 20, 1000,
                                          max_expected_frequency_hz=250)
        self.assertEqual(result["sampling"]["status"], "INADEQUATE")
        self.assertIn("5X", result["sampling"]["aliasing_warning"])

    def test_record_too_short(self):
        result = flicker.analyze_waveform([1, 2, 1, 2] * 4, 1000,
                                          max_expected_frequency_hz=100,
                                          min_observed_cycles=5)
        self.assertEqual(result["sampling"]["status"], "INADEQUATE")
        self.assertIn("TOO_SHORT", result["sampling"]["aliasing_warning"])


if __name__ == "__main__":
    unittest.main()
