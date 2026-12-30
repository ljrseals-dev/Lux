"""Explicitly acquire and verify the official CIE 1931 2-degree CMF CSV.

This command performs network access only when invoked by the user. The data
asset remains CC BY-SA 4.0 and is not automatically bundled or fetched at
import, install or test time.
"""
import argparse
import csv
import hashlib
import json
import os
import sys
from urllib.request import Request, urlopen

CSV_URL = "https://files.cie.co.at/Publications-datasets/CIE_xyz_1931_2deg.csv"
METADATA_URL = CSV_URL + "_metadata.json"
EXPECTED_SHA256 = "fa663e3535a7e0763a745993a1f0a192eb0275ac46ad2d1befd7626841e713c1"
EXPECTED_MD5 = "17cca777db64b17170f06f67ce9d3ab7"
MAX_CSV_BYTES = 2 * 1024 * 1024
MAX_METADATA_BYTES = 256 * 1024


def _download(url, limit):
    request = Request(url, headers={"User-Agent": "Lux-CIE-reference-fetch/1.0"})
    with urlopen(request, timeout=30) as response:
        raw = response.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("download exceeds configured size limit")
    return raw


def _validate_csv(raw):
    text = raw.decode("utf-8-sig")
    reader = csv.reader(text.splitlines(), strict=True)
    header = next(reader, None)
    if header is None or [v.strip().lower() for v in header] != [
        "lambda", "x_bar", "y_bar", "z_bar"
    ]:
        raise ValueError("official CIE CSV header did not match expected schema")
    rows = []
    for line, row in enumerate(reader, 2):
        if not row or all(not field.strip() for field in row):
            continue
        if len(row) != 4:
            raise ValueError("line {}: expected four columns".format(line))
        values = [float(field.strip()) for field in row]
        if not all(__import__("math").isfinite(value) for value in values):
            raise ValueError("line {}: non-finite value".format(line))
        rows.append(values)
    if len(rows) != 471:
        raise ValueError("expected 471 data rows, got {}".format(len(rows)))
    if rows[0][0] != 360 or rows[-1][0] != 830:
        raise ValueError("unexpected CIE wavelength range")
    if any(right[0] - left[0] != 1 for left, right in zip(rows, rows[1:])):
        raise ValueError("expected a 1 nm wavelength interval")
    if any(any(value < 0 for value in row[1:]) for row in rows):
        raise ValueError("CMF values must be nonnegative")
    return len(rows)


def _validate_publisher_values(raw):
    """Cross-check CIE's independently published sample row and column sums.

    The publisher metadata is an additional integrity check after both
    publisher-declared file hashes have matched. It is not a substitute for
    the cryptographic checksum or a numerical conformance assessment.
    """
    text = raw.decode("utf-8-sig")
    reader = csv.reader(text.splitlines(), strict=True)
    next(reader, None)
    rows = []
    for row in reader:
        if row and any(field.strip() for field in row):
            rows.append([float(field.strip()) for field in row])

    if len(rows) != 471:
        raise ValueError("publisher validation: expected 471 rows")
    sample = rows[119]
    expected_sample = (479.0, 0.1042979, 0.1334528, 0.8566193)
    if any(abs(actual - expected) > 5e-10
           for actual, expected in zip(sample, expected_sample)):
        raise ValueError("publisher validation: sample row 120 did not match")
    expected_sums = (280245.0, 106.865469489595,
                     106.8569171011719, 106.892251278636)
    actual_sums = tuple(sum(row[column] for row in rows)
                        for column in range(4))
    if any(abs(actual - expected) > 1e-9
           for actual, expected in zip(actual_sums, expected_sums)):
        raise ValueError("publisher validation: column sums did not match")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, help="destination CSV path")
    parser.add_argument(
        "--accept-license", required=True, choices=("CC-BY-SA-4.0",),
        help="explicitly acknowledge the CIE dataset's CC BY-SA 4.0 terms",
    )
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)

    metadata_path = args.output + "_metadata.json"
    if not args.overwrite and (os.path.exists(args.output) or os.path.exists(metadata_path)):
        print("fetch_cie_reference: destination already exists; use --overwrite explicitly",
              file=sys.stderr)
        return 2

    try:
        metadata_raw = _download(METADATA_URL, MAX_METADATA_BYTES)
        metadata = json.loads(metadata_raw.decode("utf-8"))
        if metadata.get("identifier", {}).get("identifier") != "10.25039/CIE.DS.xvudnb9b":
            raise ValueError("publisher metadata DOI did not match the CIE dataset")
        if metadata.get("publicationYear") != "2019":
            raise ValueError("publisher metadata publication year changed")
        descriptions = metadata.get("descriptions", [])
        if not any(
            "360 nm to 830 nm" in item.get("description", "")
            and "wavelength increment: 1 nm" in item.get("description", "")
            for item in descriptions
        ):
            raise ValueError("publisher metadata wavelength range or interval changed")
        datatable = metadata.get("datatableInfo", {})
        if datatable.get("interpolationMethod") != "linear":
            raise ValueError("publisher interpolation metadata changed")
        if datatable.get("extrapolationMethod") != "zero":
            raise ValueError("publisher extrapolation metadata changed")
        rights = metadata.get("rightsList", [])
        if not any(
            item.get("rightsIdentifier") == "CC BY-SA 4.0"
            for item in rights
        ):
            raise ValueError("publisher metadata did not declare CC BY-SA 4.0")
        checksums = {
            item.get("hashMethod"): item.get("checksum")
            for item in metadata.get("checksums", [])
        }
        if (checksums.get("sha256") != EXPECTED_SHA256
                or checksums.get("md5") != EXPECTED_MD5):
            raise ValueError("publisher metadata checksum values changed")

        raw = _download(CSV_URL, MAX_CSV_BYTES)
        sha256 = hashlib.sha256(raw).hexdigest()
        md5 = hashlib.md5(raw).hexdigest()
        if sha256 != EXPECTED_SHA256 or md5 != EXPECTED_MD5:
            raise ValueError("downloaded CIE CSV failed publisher checksum verification")
        row_count = _validate_csv(raw)
        _validate_publisher_values(raw)

        parent = os.path.dirname(os.path.abspath(args.output))
        if not os.path.isdir(parent):
            raise ValueError("output directory does not exist")
        csv_temporary = args.output + ".tmp"
        metadata_temporary = metadata_path + ".tmp"
        try:
            with open(csv_temporary, "wb") as target:
                target.write(raw)
            with open(metadata_temporary, "wb") as target:
                target.write(metadata_raw)
            os.replace(csv_temporary, args.output)
            os.replace(metadata_temporary, metadata_path)
        finally:
            for temporary in (csv_temporary, metadata_temporary):
                if os.path.exists(temporary):
                    os.unlink(temporary)

    except (OSError, UnicodeError, ValueError, csv.Error, TimeoutError) as error:
        print("fetch_cie_reference: {}".format(error), file=sys.stderr)
        return 2

    print(json.dumps({
        "status": "VERIFIED",
        "dataset": "CIE 1931 2-degree standard observer",
        "doi": "10.25039/CIE.DS.xvudnb9b",
        "license": "CC BY-SA 4.0",
        "row_count": row_count,
        "wavelength_range_nm": [360, 830],
        "sampling_interval_nm": 1,
        "sha256": sha256,
        "md5": md5,
        "csv_path": args.output,
        "metadata_path": metadata_path,
        "note": "Keep the dataset under its separate CC BY-SA 4.0 attribution and ShareAlike terms.",
    }, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
