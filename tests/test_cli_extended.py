import csv
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest

from lux import color


class ExtendedCliTests(unittest.TestCase):
    def write_csv(self, rows, header):
        handle = tempfile.NamedTemporaryFile(mode="w", newline="", suffix=".csv", delete=False)
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)
        handle.close()
        self.addCleanup(lambda: os.path.exists(handle.name) and os.unlink(handle.name))
        return handle.name

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "lux", *args],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
        )

    def test_gel_apply_cli_uses_measured_transmission(self):
        spectrum = color.planck(5600)
        source_path = self.write_csv(spectrum, ["wavelength_nm", "power"])
        gel_path = self.write_csv(
            [(380, 0.5), (780, 0.5)], ["wavelength_nm", "transmission"]
        )
        result = self.run_cli("gel-apply", source_path, gel_path)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["profiles"][0]["data_status"], "USER_SUPPLIED")
        self.assertIn("before", report)
        self.assertIn("after", report)

    def test_fixture_compare_cli(self):
        left = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
        right = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
        self.addCleanup(lambda: os.path.exists(left.name) and os.unlink(left.name))
        self.addCleanup(lambda: os.path.exists(right.name) and os.unlink(right.name))
        json.dump({"manufacturer": "unknown", "model": "left", "cct_kelvin": 3200}, left)
        json.dump({"manufacturer": "unknown", "model": "right", "cct_kelvin": 5600}, right)
        left.close()
        right.close()
        result = self.run_cli("fixture-compare", left.name, right.name)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["cct_difference_kelvin"], 2400.0)

    def test_camera_cli(self):
        rows = [
            (1.0 + 0.4 * math.sin(2 * math.pi * 100 * i / 5000),)
            for i in range(1000)
        ]
        samples = self.write_csv(rows, ["sample"])
        result = self.run_cli(
            "camera", samples, "--sample-rate", "5000", "--frame-rate", "24",
            "--shutter-angle", "180", "--max-frequency", "200",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["compatibility"], "ESTIMATE_ONLY")

    def test_lighting_cli_generates_integrated_report(self):
        left = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
        right = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
        self.addCleanup(lambda: os.path.exists(left.name) and os.unlink(left.name))
        self.addCleanup(lambda: os.path.exists(right.name) and os.unlink(right.name))
        json.dump({
            "manufacturer": "synthetic", "model": "key", "cct_kelvin": 3200,
            "duv": 0.001, "illuminance_lux": 900,
        }, left)
        json.dump({
            "manufacturer": "synthetic", "model": "fill", "cct_kelvin": 5600,
            "duv": -0.001, "illuminance_lux": 300,
        }, right)
        left.close()
        right.close()
        result = self.run_cli(
            "lighting", left.name, right.name, "--target-cct", "5600"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertIn("comparison", report)
        self.assertIn("recommendations", report)
        self.assertEqual(report["key"]["model"], "key")

    def test_camera_cli_requires_shutter(self):
        result = self.run_cli(
            "camera", "unused.csv", "--sample-rate", "5000", "--frame-rate", "24"
        )
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
