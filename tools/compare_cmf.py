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


EXPECTED_HEADERS = {
    ("wavelength_nm", "xbar", "ybar", "zbar"): "generic",
    ("lambda", "x_bar", "y_bar", "z_bar"): "cie_2019",
}
CIE_1931_2DEG_SHA256 = "fa663e3535a7e0763a745993a1f0a192eb0275ac46ad2d1befd7626841e713c1"
CIE_1931_2DEG_METADATA = {
    "publisher": "International Commission on Illumination (CIE)",
    "title": "Colour-matching functions of CIE 1931 standard colorimetric observer",
    "publication_year": 2019,
    "doi": "10.25039/CIE.DS.xvudnb9b",
    "original_source": "CIE 018:2019, Table 6",
    "license": "CC BY-SA 4.0",
    "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
    "wavelength_range_nm": [360, 830],
    "sampling_interval_nm": 1,
    "interpolation_method": "linear",
    "extrapolation_method": "zero",
    "publisher_sha256": CIE_1931_2DEG_SHA256,
}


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
        if tuple(normalized) not in EXPECTED_HEADERS:
            raise ValueError(
                "bad CSV header; expected wavelength_nm,xbar,ybar,zbar "
                "or lambda,x_bar,y_bar,z_bar"
            )
        header_kind = EXPECTED_HEADERS[tuple(normalized)]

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
        "header_kind": header_kind,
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
    is_official_cie = reference["sha256"] == CIE_1931_2DEG_SHA256
    provenance = (
        dict(CIE_1931_2DEG_METADATA)
        if is_official_cie else {
            "authority": "UNVERIFIED_USER_SUPPLIED",
            "dataset_version": "UNKNOWN",
            "license": "UNKNOWN",
        }
    )
    provenance["local_sha256"] = reference["sha256"]
    provenance["hash_matches_publisher"] = is_official_cie
    return {
        "reference_sha256": reference["sha256"],
        "reference_header_kind": reference["header_kind"],
        "reference_provenance": provenance,
        "official_cie_reference_identified": is_official_cie,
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
