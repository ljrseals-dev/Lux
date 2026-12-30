"""Integrated cinematography lighting comparison and recommendation API."""
from . import fixtures, recommendations


def compare_pair(key_fixture, fill_fixture, target_cct_kelvin=None,
                 camera_assessment=None):
    """Compare two fixture records and generate evidence-graded advice."""
    comparison = fixtures.compare(key_fixture, fill_fixture)
    advice = recommendations.generate(
        comparison,
        target_cct_kelvin=target_cct_kelvin,
        camera_assessment=camera_assessment,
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
        "comparison": comparison,
        "recommendations": advice,
        "limitations": [
            "Fixture records are not independently manufacturer-verified.",
            "Camera compatibility remains an estimate or UNKNOWN.",
            "No recommendation substitutes for on-set measurement and camera testing.",
        ],
    }
