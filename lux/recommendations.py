"""Evidence-graded cinematography lighting recommendations."""

VALID_BASES = ("MEASURED", "CALCULATED", "HEURISTIC", "UNKNOWN")


def _recommendation(text, basis, confidence, evidence, limitations):
    if basis not in VALID_BASES:
        basis = "UNKNOWN"
    return {
        "recommendation": text,
        "basis": basis,
        "confidence": confidence,
        "evidence": evidence,
        "limitations": list(limitations),
    }


def generate(comparison, target_cct_kelvin=None, camera_assessment=None):
    """Generate conservative recommendations from a fixture comparison.

    Thresholds are explicitly heuristic. Calculated comparison values are not
    promoted to verified measurements; fixture provenance remains unverified.
    """
    if not isinstance(comparison, dict):
        raise ValueError("comparison must be a dictionary")
    recommendations = []
    unknown = list(comparison.get("unknown", []))
    source_limitations = list(comparison.get("limitations", []))
    confidence = "LOW"

    cct_delta = comparison.get("cct_difference_kelvin")
    if cct_delta is None:
        unknown.append("CCT-based matching recommendation")
    elif abs(cct_delta) > 250:
        recommendations.append(_recommendation(
            "The fixtures differ materially in reported CCT; measure both under the same conditions and apply a measured spectral correction if needed.",
            "HEURISTIC", confidence,
            {"cct_difference_kelvin": cct_delta, "threshold_kelvin": 250},
            source_limitations + ["The 250 K threshold is a heuristic, not a standard."],
        ))

    duv_delta = comparison.get("duv_difference")
    if duv_delta is None:
        unknown.append("Duv-based tint recommendation")
    elif abs(duv_delta) > 0.006:
        recommendations.append(_recommendation(
            "The reported Duv values differ; verify tint with a calibrated measurement before selecting plus/minus-green correction.",
            "HEURISTIC", confidence,
            {"duv_difference": duv_delta, "threshold": 0.006},
            source_limitations + ["The tint threshold is a heuristic; instrument uncertainty is not modeled."],
        ))

    similarity = comparison.get("spectral_similarity")
    if similarity is None:
        unknown.append("spectral matching recommendation")
    elif similarity < 90:
        recommendations.append(_recommendation(
            "The measured SPD shapes differ; conduct a camera and subject test before mixing these fixtures.",
            "HEURISTIC", confidence,
            {"spectral_similarity": similarity, "threshold": 90},
            source_limitations + ["The proprietary SPD score is not CRI, TLCI or TM-30."],
        ))

    illuminance_ratio = comparison.get("illuminance_ratio")
    if illuminance_ratio is None:
        unknown.append("relative illuminance recommendation")
    elif illuminance_ratio < 0.5 or illuminance_ratio > 2.0:
        recommendations.append(_recommendation(
            "The reported illuminance differs by more than a factor of two; confirm distance, beam angle and measurement geometry before adjusting key/fill balance.",
            "HEURISTIC", confidence,
            {"illuminance_ratio": illuminance_ratio},
            source_limitations + ["Illuminance comparisons require equivalent measurement geometry."],
        ))

    if target_cct_kelvin is not None:
        if isinstance(target_cct_kelvin, bool) or not isinstance(target_cct_kelvin, (int, float)):
            raise ValueError("target CCT must be numeric")
        if not 1000 <= target_cct_kelvin <= 20000:
            raise ValueError("target CCT must be within 1000-20000 K")
        for side in ("left", "right"):
            fixture = comparison.get(side, {})
            measured_cct = fixture.get("cct_kelvin")
            if measured_cct is None:
                unknown.append("{} fixture target-CCT correction".format(side))
                continue
            mired_shift = 1e6 / target_cct_kelvin - 1e6 / measured_cct
            if abs(mired_shift) >= 10.0:
                recommendations.append(_recommendation(
                    "The {} fixture differs from the target by {:+.1f} mired; evaluate a measured gel transmission curve or adjust the source, then remeasure.".format(side, mired_shift),
                    "HEURISTIC", confidence,
                    {
                        "fixture": side,
                        "reported_cct_kelvin": measured_cct,
                        "target_cct_kelvin": target_cct_kelvin,
                        "calculated_mired_shift": mired_shift,
                    },
                    source_limitations + [
                        "Mired shift is a calculated estimate, not a physical gel transmission specification."
                    ],
                ))

    if camera_assessment is None:
        unknown.append("camera compatibility")
    else:
        status = camera_assessment.get("compatibility", "UNKNOWN")
        if status != "ESTIMATE_ONLY":
            recommendations.append(_recommendation(
                "Do not assume camera compatibility; improve temporal measurement or perform a recorded camera test.",
                "UNKNOWN", "LOW",
                {"camera_assessment": status},
                ["Lux does not certify camera compatibility or model sensor readout behavior."],
            ))
        else:
            recommendations.append(_recommendation(
                "Treat the timing result as preliminary and perform a camera test at the intended frame rate, shutter and sensor mode.",
                "HEURISTIC", "LOW",
                {"camera_assessment": status},
                ["An estimate is not a guarantee against flicker or rolling-shutter artifacts."],
            ))

    return {
        "recommendations": recommendations,
        "unknown": sorted(set(unknown)),
        "confidence": confidence if recommendations else "UNKNOWN",
        "limitations": source_limitations + [
            "Recommendations are conservative heuristics, not calibrated probabilities or certification."
        ],
    }
