"""Compare Lux's analytic CMF approximation with a user-supplied CSV.

CSV schema (exact header):
    wavelength_nm,xbar,ybar,zbar

No reference data is downloaded or bundled. The input file's SHA-256 and
dataset metadata are emitted so comparisons are reproducible.
"""
import argparse
import csv
import hashlib
import json
import math
import sys

from lux import color


EXPECTED_HEADER = ["wavelength_nm", "xbar", "ybar", "zbar"]


def read_reference(path):
    """Read and strictly validate a reference CSV.

    Completely blank lines are ignored. Every nonblank data row must contain
    exactly four finite numeric values. Wavelengths must be positive and
    strictly increasing; CMF values must be nonnegative.
    """
    with open(path, "rb") as source:
        raw = source.read()
    text = raw.decode("utf-8-sig")
    reader = csv.reader(text.splitlines(), strict=True)
    try:
        header = next(reader, None)
        if header is None:
            raise ValueError("reference CSV is empty")
        normalized = [field.strip().lower() for field in header]
        if normalized != EXPECTED_HEADER:
            raise ValueError("bad CSV header; expected " + ",".join(EXPECTED_HEADER))

        rows = []
        previous_wavelength = None
        for row in reader:
            if not row or all(not field.strip() for field in row):
                continue
            line_number = reader.line_num
            if len(row) != 4:
                raise ValueError("line {}: expected 4 columns".format(line_number))
            try:
                values = [float(field.strip()) for field in row]
            except (TypeError, ValueError, OverflowError):
                raise ValueError("line {}: malformed numeric value".format(line_number))
            if not all(math.isfinite(value) for value in values):
                raise ValueError("line {}: values must be finite".format(line_number))
            wavelength = values[0]
            if wavelength <= 0.0:
                raise ValueError("line {}: wavelength must be positive".format(line_number))
            if previous_wavelength is not None and wavelength <= previous_wavelength:
                raise ValueError(
                    "line {}: wavelengths must be strictly increasing and unique".format(line_number)
                )
            if any(value < 0.0 for value in values[1:]):
                raise ValueError("line {}: CMF values must be nonnegative".format(line_number))
            rows.append(tuple(values))
            previous_wavelength = wavelength
    except csv.Error as error:
        raise ValueError("malformed CSV: {}".format(error))

    if not rows:
        raise ValueError("reference CSV contains no data rows")
    return {
        "sha256": hashlib.sha256(raw).hexdigest(),
        "row_count": len(rows),
        "wavelength_min_nm": rows[0][0],
        "wavelength_max_nm": rows[-1][0],
        "rows": rows,
    }


def compare(reference):
    """Compare all three analytic-fit CMFs with validated reference rows."""
    names = ("xbar", "ybar", "zbar")
    metrics = {}
    for index, name in enumerate(names, 1):
        errors = [
            (abs(color.cmf(row[0])[index - 1] - row[index]), row[0])
            for row in reference["rows"]
        ]
        error, wavelength = max(errors, key=lambda item: (item[0], -item[1]))
        metrics[name] = {
            "maximum_absolute_error": error,
            "wavelength_nm": wavelength,
        }
    return {
        "reference_sha256": reference["sha256"],
        "row_count": reference["row_count"],
        "wavelength_range_nm": [
            reference["wavelength_min_nm"], reference["wavelength_max_nm"]
        ],
        "method": "Wyman-Sloan-Shirley analytic approximation",
        "official_cie_table_conformance": False,
        "metrics": metrics,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference_csv", help="externally supplied CMF reference CSV")
    args = parser.parse_args(argv)
    try:
        reference = read_reference(args.reference_csv)
        result = compare(reference)
    except (OSError, UnicodeError, ValueError) as error:
        print("compare_cmf: {}".format(error), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
