"""Fixture records, provenance-aware JSON I/O and measured-data comparison.

Lux does not authenticate manufacturer claims. Imported records default to
UNVERIFIED; a supplied verification date is metadata, not proof of verification.
"""
from dataclasses import dataclass
import json
import math

from . import color, data, validate


@dataclass(frozen=True)
class FixtureRecord:
    manufacturer: str
    model: str
    category: str = "UNKNOWN"
    source_type: str = "UNKNOWN"
    spectrum: tuple = ()
    cct_kelvin: object = None
    duv: object = None
    illuminance_lux: object = None
    measurement_conditions: object = None
    source_provenance: object = None
    verification_date: object = None
    uncertainty: object = None
    operating_limitations: tuple = ()
    verification_status: str = "UNVERIFIED"


def _optional_number(value, name, positive=False):
    if value is None:
        return None
    return float(validate.number(value, name, positive))


def validate_record(record):
    """Validate a FixtureRecord or mapping without upgrading its trust status."""
    if isinstance(record, FixtureRecord):
        source = record.__dict__
    elif isinstance(record, dict):
        source = record
    else:
        raise ValueError("fixture record must be a mapping or FixtureRecord")

    manufacturer = source.get("manufacturer") or "UNKNOWN"
    model = source.get("model") or "UNKNOWN"
    if not isinstance(manufacturer, str) or not isinstance(model, str):
        raise ValueError("fixture manufacturer and model must be strings")
    if not manufacturer.strip() or not model.strip():
        raise ValueError("fixture manufacturer and model must not be empty")

    category = source.get("category") or "UNKNOWN"
    source_type = source.get("source_type") or "UNKNOWN"
    if not isinstance(category, str) or not isinstance(source_type, str):
        raise ValueError("fixture category and source_type must be strings")

    spectrum = source.get("spectrum") or ()
    if spectrum:
        spectrum = tuple(validate.spectrum(spectrum))
    else:
        spectrum = ()

    cct = _optional_number(source.get("cct_kelvin"), "fixture CCT", True)
    if cct is not None and not 1000 <= cct <= 20000:
        raise ValueError("fixture CCT must be within 1000-20000 K")
    duv_value = source.get("duv")
    if duv_value is None:
        duv = None
    else:
        if isinstance(duv_value, bool) or not isinstance(duv_value, (int, float)):
            raise ValueError("fixture Duv must be a finite signed number")
        if not math.isfinite(duv_value) or abs(duv_value) > 1.0:
            raise ValueError("fixture Duv magnitude is outside the accepted numeric domain")
        duv = float(duv_value)
    illuminance = _optional_number(source.get("illuminance_lux"), "fixture illuminance")

    def mapping_or_none(value, name):
        if value is not None and not isinstance(value, dict):
            raise ValueError("{} must be a JSON object or null".format(name))
        return value

    conditions = mapping_or_none(source.get("measurement_conditions"), "measurement_conditions")
    provenance = mapping_or_none(source.get("source_provenance"), "source_provenance")
    uncertainty = mapping_or_none(source.get("uncertainty"), "uncertainty")
    for name, value in (
        ("measurement_conditions", conditions),
        ("source_provenance", provenance),
        ("uncertainty", uncertainty),
    ):
        try:
            json.dumps(value, allow_nan=False)
        except (TypeError, ValueError):
            raise ValueError("{} must contain finite JSON-compatible values".format(name))
    limitations = source.get("operating_limitations") or ()
    if not isinstance(limitations, (list, tuple)) or any(not isinstance(v, str) for v in limitations):
        raise ValueError("operating_limitations must be a list of strings")

    verification_date = source.get("verification_date")
    if verification_date is not None and not isinstance(verification_date, str):
        raise ValueError("verification_date must be a string or null")

    # Import never authenticates a claimed status. Only UNVERIFIED is accepted
    # until Lux has a separately designed, auditable verification mechanism.
    status = source.get("verification_status", "UNVERIFIED")
    if status != "UNVERIFIED":
        raise ValueError("fixture verification_status must remain UNVERIFIED")

    return FixtureRecord(
        manufacturer=manufacturer.strip(),
        model=model.strip(),
        category=category,
        source_type=source_type,
        spectrum=spectrum,
        cct_kelvin=cct,
        duv=duv,
        illuminance_lux=illuminance,
        measurement_conditions=conditions,
        source_provenance=provenance,
        verification_date=verification_date,
        uncertainty=uncertainty,
        operating_limitations=tuple(limitations),
        verification_status="UNVERIFIED",
    )


def from_dict(document):
    """Construct a validated record from a decoded JSON object."""
    return validate_record(document)


def load_json(path):
    """Load one bounded fixture JSON document using Lux's bounded reader."""
    raw = data._read(path)
    try:
        document = json.loads(raw)
    except (TypeError, ValueError) as error:
        raise ValueError("fixture JSON is malformed: {}".format(error))
    return from_dict(document)


def to_dict(record):
    """Serialize a record to a deterministic JSON-compatible dictionary."""
    item = validate_record(record)
    return {
        "manufacturer": item.manufacturer,
        "model": item.model,
        "category": item.category,
        "source_type": item.source_type,
        "spectrum": [list(pair) for pair in item.spectrum],
        "cct_kelvin": item.cct_kelvin,
        "duv": item.duv,
        "illuminance_lux": item.illuminance_lux,
        "measurement_conditions": item.measurement_conditions,
        "source_provenance": item.source_provenance,
        "verification_date": item.verification_date,
        "uncertainty": item.uncertainty,
        "operating_limitations": list(item.operating_limitations),
        "verification_status": "UNVERIFIED",
    }


def export_json(record, path=None):
    """Return deterministic JSON; optionally write it to path."""
    encoded = json.dumps(to_dict(record), sort_keys=True, indent=2, allow_nan=False) + "\n"
    if path is not None:
        with open(path, "w", encoding="utf-8", newline="\n") as target:
            target.write(encoded)
    return encoded


def _spectral_similarity(left, right):
    """Compare normalized measured SPD shapes on an identical wavelength grid.

    Score is a proprietary 0-100 shape similarity, not CRI/TLCI/TM-30.
    No resampling or extrapolation is performed.
    """
    a = validate.spectrum(left)
    b = validate.spectrum(right)
    if [p[0] for p in a] != [p[0] for p in b]:
        raise ValueError("fixture spectra must use identical wavelength grids")
    if len(a) < 2:
        raise ValueError("fixture spectra need at least two samples")

    area_a = 0.0
    area_b = 0.0
    difference = 0.0
    for (wa0, pa0), (wa1, pa1), (_, pb0), (_, pb1) in zip(
        a, a[1:], b, b[1:]
    ):
        width = wa1 - wa0
        area_a += width * (pa0 + pa1) / 2.0
        area_b += width * (pb0 + pb1) / 2.0
    if not math.isfinite(area_a) or not math.isfinite(area_b):
        raise ValueError("fixture spectral integration overflowed")
    if area_a <= 0.0 or area_b <= 0.0:
        raise ValueError("fixture spectra must contain positive integrated energy")
    for (wa0, pa0), (wa1, pa1), (_, pb0), (_, pb1) in zip(
        a, a[1:], b, b[1:]
    ):
        width = wa1 - wa0
        d0 = abs(pa0 / area_a - pb0 / area_b)
        d1 = abs(pa1 / area_a - pb1 / area_b)
        difference += width * (d0 + d1) / 2.0
    if not math.isfinite(difference):
        raise ValueError("fixture spectral comparison overflowed")
    return max(0.0, min(100.0, 100.0 * (1.0 - 0.5 * difference)))


def compare(left, right):
    """Compare available fixture measurements; missing fields stay null."""
    a = validate_record(left)
    b = validate_record(right)
    result = {
        "left": {
            "manufacturer": a.manufacturer, "model": a.model,
            "cct_kelvin": a.cct_kelvin, "duv": a.duv,
            "illuminance_lux": a.illuminance_lux,
            "verification_status": a.verification_status,
        },
        "right": {
            "manufacturer": b.manufacturer, "model": b.model,
            "cct_kelvin": b.cct_kelvin, "duv": b.duv,
            "illuminance_lux": b.illuminance_lux,
            "verification_status": b.verification_status,
        },
        "cct_difference_kelvin": None,
        "duv_difference": None,
        "illuminance_ratio": None,
        "spectral_similarity": None,
        "unknown": [],
        "limitations": [
            "fixture records are not independently manufacturer-verified",
            "spectral similarity is a proprietary SPD-shape score, not CRI/TLCI/TM-30",
        ],
    }
    if a.cct_kelvin is not None and b.cct_kelvin is not None:
        result["cct_difference_kelvin"] = b.cct_kelvin - a.cct_kelvin
    else:
        result["unknown"].append("cct_difference_kelvin")
    if a.duv is not None and b.duv is not None:
        result["duv_difference"] = b.duv - a.duv
    else:
        result["unknown"].append("duv_difference")
    if a.illuminance_lux is not None and b.illuminance_lux is not None:
        if a.illuminance_lux > 0:
            ratio = b.illuminance_lux / a.illuminance_lux
            if math.isfinite(ratio):
                result["illuminance_ratio"] = ratio
            else:
                result["unknown"].append("illuminance_ratio: numeric overflow")
        else:
            result["unknown"].append("illuminance_ratio: left illuminance is zero")
    else:
        result["unknown"].append("illuminance_ratio")
    if a.spectrum and b.spectrum:
        result["spectral_similarity"] = _spectral_similarity(a.spectrum, b.spectrum)
    else:
        result["unknown"].append("spectral_similarity")
    return result
