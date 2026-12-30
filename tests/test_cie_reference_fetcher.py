import unittest

from tools.fetch_cie_reference import _validate_csv


class CieReferenceFetcherTests(unittest.TestCase):
    def make_csv(self):
        rows = ["lambda,x_bar,y_bar,z_bar"]
        for wavelength in range(360, 831):
            rows.append("{},0.1,0.2,0.3".format(wavelength))
        return ("\n".join(rows) + "\n").encode("utf-8")

    def test_validated_cie_structure(self):
        self.assertEqual(_validate_csv(self.make_csv()), 471)

    def test_rejects_wrong_header(self):
        with self.assertRaisesRegex(ValueError, "header"):
            _validate_csv(b"wavelength,x,y,z\n360,0.1,0.2,0.3\n")

    def test_rejects_wrong_row_count(self):
        with self.assertRaisesRegex(ValueError, "471"):
            _validate_csv(b"lambda,x_bar,y_bar,z_bar\n360,0.1,0.2,0.3\n")

    def test_rejects_nonfinite_values(self):
        rows = self.make_csv().decode("utf-8").replace("400,0.1", "400,nan")
        with self.assertRaisesRegex(ValueError, "non-finite"):
            _validate_csv(rows.encode("utf-8"))

    def test_rejects_negative_cmf_values(self):
        rows = self.make_csv().decode("utf-8").replace("400,0.1", "400,-0.1")
        with self.assertRaisesRegex(ValueError, "nonnegative"):
            _validate_csv(rows.encode("utf-8"))


if __name__ == "__main__":
    unittest.main()
