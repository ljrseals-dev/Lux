import unittest

from lux import color


class IntegrationWeightRegression(unittest.TestCase):
    def assert_cached_matches_midpoint_reference(self, spectrum):
        expected = [0.0, 0.0, 0.0]
        for wavelength, power, width in color._fine(spectrum):
            functions = color.cmf(wavelength)
            for channel in range(3):
                expected[channel] += functions[channel] * power * width
        actual = color.xyz(spectrum)
        for left, right in zip(actual, expected):
            self.assertAlmostEqual(
                left, right, delta=max(abs(right) * 1e-12, 1e-200)
            )

    def test_cached_weights_match_original_midpoint_integration(self):
        for spectrum in (
            color.planck(1000),
            color.planck(5600),
            [(380, 1.0), (390, 0.8), (420, 0.4), (500, 0.2), (780, 0.1)],
        ):
            self.assert_cached_matches_midpoint_reference(spectrum)

    def test_different_wavelength_grids_have_separate_weights(self):
        first = color.planck(5600)
        second = [
            (wavelength, power)
            for wavelength, power in first
            if wavelength % 10 == 0
        ]
        self.assert_cached_matches_midpoint_reference(first)
        self.assert_cached_matches_midpoint_reference(second)
