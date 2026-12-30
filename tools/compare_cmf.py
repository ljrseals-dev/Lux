"""Compare lux.color.cmf with a reference table: python -m tools.compare_cmf cie.csv
Columns: wavelength_nm,xbar,ybar,zbar. Download the table from the CIE yourself."""
import csv, hashlib, sys
from lux import color

def main(path):
    raw = open(path, "rb").read()
    rows = [[float(v) for v in r] for r in csv.reader(raw.decode("utf-8-sig").splitlines())
            if r and r[0].strip()[0].isdigit()]
    if not rows or any(len(r) != 4 for r in rows):
        raise SystemExit("expected rows of wavelength,x,y,z")
    print("sha256", hashlib.sha256(raw).hexdigest(), "rows", len(rows))
    for i, name in enumerate("xyz", 1):
        err, nm = max((abs(color.cmf(r[0])[i-1] - r[i]), r[0]) for r in rows)
        print(f"{name}bar max abs error {err:.5f} at {nm:g} nm")

if __name__ == "__main__":
    main(sys.argv[1])
