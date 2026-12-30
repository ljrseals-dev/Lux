import unittest

from lux import analysis, color, fixtures, gel, lighting, recommendations


class LightingIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.key = fixtures.from_dict({
            "manufacturer": "Synthetic", "model": "Key",
            "spectrum": color.planck(3200),
            "cct_kelvin": 3200, "duv": 0.001, "illuminance_lux": 1000,
            "source_provenance": {
                "kind": "synthetic_test_data",
                "field_basis": {
                    "cct_kelvin": "MEASURED",
                    "duv": "MEASURED",
                    "illuminance_lux": "MEASURED",
                    "spectrum": "MEASURED",
                },
            },
        })
        self.fill = fixtures.from_dict({
            "manufacturer": "Synthetic", "model": "Fill",
            "spectrum": color.planck(5600),
            "cct_kelvin": 5600, "duv": -0.01, "illuminance_lux": 300,
        })

    def test_analyze_fixture_marks_calculated_spectrum(self):
        result = analysis.analyze_fixture(self.key)
        self.assertEqual(result["spectral_analysis"]["basis"], "CALCULATED")
        self.assertEqual(result["spectral_analysis"]["input_spectrum_basis"], "MEASURED")
        self.assertEqual(result["measurements"]["cct_kelvin"]["basis"], "MEASURED")
        self.assertEqual(result["verification_status"], "UNVERIFIED")

    def test_recommendations_identify_basis_and_unknowns(self):
        comparison = fixtures.compare(self.key, self.fill)
        result = recommendations.generate(comparison)
        self.assertTrue(result["recommendations"])
        self.assertTrue(all(
            item["basis"] in ("MEASURED", "CALCULATED", "HEURISTIC", "UNKNOWN")
            for item in result["recommendations"]
        ))
        self.assertIn("camera compatibility", result["unknown"])

    def test_camera_estimate_does_not_become_certification(self):
        result = recommendations.generate(
            fixtures.compare(self.key, self.fill),
            camera_assessment={"compatibility": "ESTIMATE_ONLY"},
        )
        camera_recs = [
            item for item in result["recommendations"]
            if "camera test" in item["recommendation"]
        ]
        self.assertTrue(camera_recs)
        self.assertEqual(camera_recs[0]["basis"], "HEURISTIC")

    def test_integrated_key_fill_workflow(self):
        result = lighting.compare_pair(self.key, self.fill, target_cct_kelvin=5600)
        self.assertIn("comparison", result)
        self.assertIn("recommendations", result)
        self.assertEqual(result["key"]["model"], "Key")

    def test_target_cct_generates_mired_guidance(self):
        result = recommendations.generate(
            fixtures.compare(self.key, self.fill), target_cct_kelvin=5600
        )
        target_recs = [
            item for item in result["recommendations"]
            if "mired" in item["recommendation"]
        ]
        self.assertTrue(target_recs)
        self.assertEqual(target_recs[0]["basis"], "HEURISTIC")
        self.assertIn("calculated_mired_shift", target_recs[0]["evidence"])

    def test_integrated_measured_gel_report(self):
        profile = gel.create_profile(
            [(380, 0.7), (780, 0.7)],
            name="synthetic gel",
            provenance="synthetic integration test",
            synthetic=True,
        )
        result = lighting.compare_pair(
            self.key, self.fill, target_cct_kelvin=5600,
            key_gel_profiles=[profile],
        )
        self.assertIn("key", result["gel_corrections"])
        self.assertEqual(
            result["gel_corrections"]["key"]["profiles"][0]["data_status"],
            "SYNTHETIC",
        )
        self.assertIn("fixture_analysis", result)

    def test_target_cct_validation(self):
        with self.assertRaises(ValueError):
            recommendations.generate({}, target_cct_kelvin=500)


if __name__ == "__main__":
    unittest.main()
