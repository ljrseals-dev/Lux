"""Integrated cinematography lighting comparison and recommendation API."""
from . import analysis, fixtures, gel, recommendations


def compare_pair(key_fixture, fill_fixture, target_cct_kelvin=None,
                 camera_assessment=None, key_gel_profiles=None,
                 fill_gel_profiles=None):
    """Compare key/fill fixtures and integrate optional measured gel reports."""
    key = fixtures.validate_record(key_fixture)
    fill = fixtures.validate_record(fill_fixture)
    comparison = fixtures.compare(key, fill)
    advice = recommendations.generate(
        comparison,
        target_cct_kelvin=target_cct_kelvin,
        camera_assessment=camera_assessment,
    )
    gel_corrections = {}
    if key_gel_profiles:
        if not key.spectrum:
            raise ValueError("key fixture has no SPD for measured gel correction")
        gel_corrections["key"] = gel.analyze_correction(
            key.spectrum, key_gel_profiles
        )
    if fill_gel_profiles:
        if not fill.spectrum:
            raise ValueError("fill fixture has no SPD for measured gel correction")
        gel_corrections["fill"] = gel.analyze_correction(
            fill.spectrum, fill_gel_profiles
        )
    return {
        "key": {
            "manufacturer": comparison["left"]["manufacturer"],
            "model": comparison["left"]["model"],
        },
        "fill": {
            "manufacturer": comparison["right"]["manufacturer"],
            "model": comparison["right"]["model"],
        },
        "fixture_analysis": {
            "key": analysis.analyze_fixture(key),
            "fill": analysis.analyze_fixture(fill),
        },
        "comparison": comparison,
        "gel_corrections": gel_corrections,
        "camera_assessment": camera_assessment,
        "recommendations": advice,
        "limitations": [
            "Fixture records are not independently manufacturer-verified.",
            "Camera compatibility remains an estimate or UNKNOWN.",
            "No recommendation substitutes for on-set measurement and camera testing.",
        ],
    }
