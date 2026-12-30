"""Camera timing estimates for sampled lighting modulation.

This module reports measurement adequacy and timing relationships. It is not
a camera compatibility certification and does not model undocumented sensor
readout behavior.
"""
from . import validate
from . import flicker as flicker_module


def assess(samples, sample_rate_hz, frame_rate_hz, shutter_angle_deg=None,
           shutter_time_s=None, max_expected_frequency_hz=None,
           sensor_readout_time_s=None):
    """Assess a waveform against an explicitly supplied acquisition setup."""
    validate.number(frame_rate_hz, "frame rate", True)
    if (shutter_angle_deg is None) == (shutter_time_s is None):
        raise ValueError("provide exactly one of shutter_angle_deg or shutter_time_s")
    if shutter_angle_deg is not None:
        validate.number(shutter_angle_deg, "shutter angle", True)
        if shutter_angle_deg > 360.0:
            raise ValueError("shutter angle must not exceed 360 degrees")
        exposure_s = shutter_angle_deg / (360.0 * frame_rate_hz)
    else:
        validate.number(shutter_time_s, "shutter time", True)
        exposure_s = float(shutter_time_s)
    if sensor_readout_time_s is not None:
        validate.number(sensor_readout_time_s, "sensor readout time", True)

    temporal = flicker_module.analyze_waveform(
        samples,
        sample_rate_hz,
        max_expected_frequency_hz=max_expected_frequency_hz,
    )
    dominant = temporal.get("frequency_hz")
    result = {
        "frame_rate_hz": float(frame_rate_hz),
        "exposure_time_s": exposure_s,
        "shutter_angle_deg": (
            float(shutter_angle_deg) if shutter_angle_deg is not None else None
        ),
        "shutter_time_s": (
            float(shutter_time_s) if shutter_time_s is not None else exposure_s
        ),
        "temporal_measurement": temporal,
        "cycles_per_exposure": (
            dominant * exposure_s if dominant is not None else None
        ),
        "cycles_per_frame": (
            dominant / frame_rate_hz if dominant is not None else None
        ),
        "rolling_shutter": {
            "status": "UNKNOWN",
            "reason": "sensor readout timing was not supplied",
            "sensor_readout_time_s": None,
            "cycles_during_readout": None,
        },
        "compatibility": "NOT_ASSESSED",
        "basis": "CALCULATED",
        "limitations": [
            "This is not camera compatibility certification.",
            "Sensor readout mode, row timing, exposure behavior and sensor response are not inferred.",
            "The dominant DFT component may be aliased if the acquisition bandwidth is unknown.",
        ],
    }
    if sensor_readout_time_s is not None:
        cycles = dominant * sensor_readout_time_s if dominant is not None else None
        result["rolling_shutter"] = {
            "status": "ESTIMATE_ONLY",
            "reason": "timing product only; sensor row-readout model is unavailable",
            "sensor_readout_time_s": float(sensor_readout_time_s),
            "cycles_during_readout": cycles,
        }
    sampling_status = temporal["sampling"]["status"]
    if sampling_status == "ADEQUATE_FOR_DECLARED_BAND":
        result["compatibility"] = "ESTIMATE_ONLY"
    elif sampling_status == "INADEQUATE":
        result["compatibility"] = "INSUFFICIENT_MEASUREMENT"
    else:
        result["compatibility"] = "UNKNOWN_BANDWIDTH"
    return result
