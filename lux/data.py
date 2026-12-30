"""Untrusted-input loading (CSV/JSON), fixture profiles, mixing."""
import csv, json, math, os
from . import validate

MAX_BYTES = 2_000_000
MAX_ROWS = 100_000

def _read(path):
    with open(path, "rb") as f:
        raw = f.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError(f"{path}: larger than {MAX_BYTES} bytes")
    return raw.decode("utf-8-sig")

def load(path, columns):
    """columns=2: nm,power. columns=1: one sample per row. JSON: list, or {"data": list}."""
    text = _read(path)
    if path.lower().endswith(".json"):
        doc = json.loads(text)
        items = doc.get("data") if isinstance(doc, dict) else doc
        if not isinstance(items, list):
            raise ValueError(f"{path}: expected a list")
        rows = [r if isinstance(r, list) else [r] for r in items]
    else:
        rows = [r for r in csv.reader(text.splitlines()) if r and not r[0].startswith("#")]
        if rows:
            try:
                float(rows[0][0])
            except ValueError:
                rows = rows[1:]          # exactly one header row
    if len(rows) > MAX_ROWS:
        raise ValueError(f"{path}: more than {MAX_ROWS} data rows")
    if isinstance(columns, bool) or not isinstance(columns, int) or columns < 1:
        raise ValueError("columns must be a positive integer")
    out = []
    for n, r in enumerate(rows, 1):
        try:
            if len(r) != columns or any(isinstance(x, bool) for x in r):
                raise ValueError
            vals = [float(x) for x in r]
            if not all(math.isfinite(v) and v >= 0 for v in vals):
                raise ValueError
        except (ValueError, TypeError):
            raise ValueError(f"{path}: bad data row {n}")
        out.append(vals)
    if not out:
        raise ValueError(f"{path}: no data")
    return out

def mix(spectra, weights):
    """Weighted sum of measured spectra on an identical wavelength grid (no resampling)."""
    if len(spectra) != len(weights) or not spectra:
        raise ValueError("one weight per spectrum")
    for w in weights:
        validate.number(w, "mix weight")
    spectra = [validate.spectrum(s) for s in spectra]
    grid = [l for l, _ in spectra[0]]
    if any([l for l, _ in s] != grid for s in spectra):
        raise ValueError("spectra must share the same wavelengths")
    return validate.spectrum([(l, sum(w*s[i][1] for s, w in zip(spectra, weights))) for i, l in enumerate(grid)])

FIXTURE_KEYS = {"manufacturer", "model", "type", "source", "last_verified"}

def fixture(path):
    d = json.loads(_read(path))
    if not isinstance(d, dict) or any(not d.get(k) for k in FIXTURE_KEYS):
        raise ValueError(f"fixture profile needs: {', '.join(sorted(FIXTURE_KEYS))}")
    return d
