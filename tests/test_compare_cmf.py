import os
import tempfile
import unittest

from lux import color
from tools.compare_cmf import compare, read_reference


class CompareCmfCsvTests(unittest.TestCase):
    def write_csv(self, content):
        handle = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", delete=False)
        try:
            handle.write(content)
            return handle.name
        finally:
            handle.close()

    def read_text(self, content):
        path = self.write_csv(content)
        try:
            return read_reference(path)
        finally:
            os.unlink(path)

    def test_valid_csv_hash_rows_and_blank_lines(self):
        reference = self.read_text(
            "wavelength_nm,xbar,ybar,zbar\n"
            "\n"
            "400,{:.17g},{:.17g},{:.17g}\n"
            "401,{:.17g},{:.17g},{:.17g}\n".format(*color.cmf(400), *color.cmf(401))
        )
        self.assertEqual(reference["row_count"], 2)
        self.assertEqual(len(reference["sha256"]), 64)
        self.assertEqual(reference["wavelength_min_nm"], 400.0)
        self.assertEqual(reference["wavelength_max_nm"], 401.0)

    def test_official_cie_header_is_accepted_and_not_misidentified(self):
        reference = self.read_text(
            "lambda,x_bar,y_bar,z_bar\\n"
            "400,{:.17g},{:.17g},{:.17g}\\n".format(*color.cmf(400))
        )
        self.assertEqual(reference["header_kind"], "cie_2019")
        result = compare(reference)
        self.assertFalse(result["official_cie_reference_identified"])
        self.assertEqual(
            result["reference_provenance"]["authority"],
            "UNVERIFIED_USER_SUPPLIED",
        )

    def test_compare_is_self_consistent_not_external_validation(self):
        reference = self.read_text(
            "wavelength_nm,xbar,ybar,zbar\n"
            "400,{:.17g},{:.17g},{:.17g}\n"
            "401,{:.17g},{:.17g},{:.17g}\n".format(*color.cmf(400), *color.cmf(401))
        )
        result = compare(reference)
        self.assertFalse(result["official_cie_table_conformance"])
        self.assertEqual(result["metrics"]["xbar"]["maximum_absolute_error"], 0.0)

    def test_rejects_bad_header(self):
        with self.assertRaisesRegex(ValueError, "bad CSV header"):
            self.read_text("lambda,x,y,z\n400,1,2,3\n")

    def test_rejects_empty_dataset(self):
        with self.assertRaisesRegex(ValueError, "no data rows"):
            self.read_text("wavelength_nm,xbar,ybar,zbar\n\n")

    def test_rejects_wrong_column_count(self):
        with self.assertRaisesRegex(ValueError, "expected 4 columns"):
            self.read_text("wavelength_nm,xbar,ybar,zbar\n400,1,2\n")

    def test_rejects_malformed_numeric_value(self):
        with self.assertRaisesRegex(ValueError, "malformed numeric"):
            self.read_text("wavelength_nm,xbar,ybar,zbar\n400,one,2,3\n")

    def test_rejects_nonfinite_values(self):
        with self.assertRaisesRegex(ValueError, "finite"):
            self.read_text("wavelength_nm,xbar,ybar,zbar\n400,nan,2,3\n")

    def test_rejects_duplicate_and_unordered_wavelengths(self):
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            self.read_text("wavelength_nm,xbar,ybar,zbar\n400,1,2,3\n400,1,2,3\n")
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            self.read_text("wavelength_nm,xbar,ybar,zbar\n401,1,2,3\n400,1,2,3\n")

    def test_rejects_negative_cmf_and_nonpositive_wavelength(self):
        with self.assertRaisesRegex(ValueError, "nonnegative"):
            self.read_text("wavelength_nm,xbar,ybar,zbar\n400,-1,2,3\n")
        with self.assertRaisesRegex(ValueError, "positive"):
            self.read_text("wavelength_nm,xbar,ybar,zbar\n0,1,2,3\n")


if __name__ == "__main__":
    unittest.main()
