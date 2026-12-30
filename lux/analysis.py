"""Integrated analysis helpers for fixture measurement records."""
from . import color, fixtures


def analyze_fixture(record):
    """Return available fixture measurements and calculated spectral metrics.

    Values without explicit field-basis metadata remain UNKNOWN in provenance;
    calculation outputs are labeled CALCULATED.
    """
    item = fixtures.validate_record(record)
    provenance = item.source_provenance or {}
    declared_basis = provenance.get("field_basis", {})
    if not isinstance(declared_basis, dict):
        declared_basis = {}

    def field_basis(name):
        value = declared_basis.get(name, "UNKNOWN")
        return value if value in ("MEASURED", "CALCULATED", "HEURISTIC", "UNKNOWN") else "UNKNOWN"

    result = {
        "manufacturer": item.manufacturer,
        "model": item.model,
        "verification_status": item.verification_status,
        "measurements": {
            "cct_kelvin": {
                "value": item.cct_kelvin,
                "basis": field_basis("cct_kelvin") if item.cct_kelvin is not None else "UNKNOWN",
            },
            "duv": {
                "value": item.duv,
                "basis": field_basis("duv") if item.duv is not None else "UNKNOWN",
            },
            "illuminance_lux": {
                "value": item.illuminance_lux,
                "basis": field_basis("illuminance_lux") if item.illuminance_lux is not None else "UNKNOWN",
            },
        },
        "spectral_analysis": None,
        "limitations": [
            "Imported fixture records remain UNVERIFIED.",
            "Field basis is UNKNOWN unless explicitly supplied in source_provenance.field_basis.",
        ],
    }
    if item.spectrum:
        xyz = color.xyz(item.spectrum)
        chromaticity = color.chromaticity(item.spectrum)
        cct, duv = color.cct_duv(item.spectrum)
        result["spectral_analysis"] = {
            "xyz": xyz,
            "chromaticity": chromaticity,
            "cct_kelvin": cct,
            "duv": duv,
            "basis": "CALCULATED",
            "input_spectrum_basis": field_basis("spectrum"),
        }
    return result
