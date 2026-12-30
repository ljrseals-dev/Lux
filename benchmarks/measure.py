"""Reproducible dependency-free Lux benchmark runner."""
import argparse
import importlib.util
import json
import math
import os
import platform
import statistics
import subprocess
import sys
import time


def timed(name, function, iterations, repeats):
    function()  # warm-up
    values = []
    for _ in range(repeats):
        start = time.perf_counter()
        for _ in range(iterations):
            function()
        values.append((time.perf_counter() - start) / iterations * 1000.0)
    return {
        "status": "VERIFIED",
        "median_ms_per_call": statistics.median(values),
        "repeat_medians_ms": values,
        "iterations_per_repeat": iterations,
        "repeat_count": repeats,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--repeats", type=int, default=7)
    args = parser.parse_args()

    root = os.path.abspath(args.source_root)
    sys.path.insert(0, root)

    import lux
    from lux import color, engine, flicker

    spectrum = color.planck(5600)
    samples = [
        1.0 + 0.4 * math.sin(2.0 * math.pi * 100.0 * i / 5000.0)
        for i in range(256)
    ]
    wavelengths = [
        350.0 + ((i * 0.491) % 500.0)
        for i in range(10000)
    ]

    temperature_counter = [0]

    def unique_spectrum():
        temperature = 1000.0 + ((temperature_counter[0] * 137.0) % 19000.0)
        temperature_counter[0] += 1
        return color.planck(temperature)

    def import_time():
        env = dict(os.environ)
        env["PYTHONPATH"] = root
        start = time.perf_counter()
        subprocess.check_call([
            sys.executable, "-c",
            "import lux.color, lux.engine, lux.flicker"
        ], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return (time.perf_counter() - start) * 1000.0

    import_values = [import_time() for _ in range(args.repeats)]
    results = {
        "import": {
            "status": "VERIFIED",
            "median_ms_per_import": statistics.median(import_values),
            "repeat_medians_ms": import_values,
            "repeat_count": args.repeats,
        },
        "cmf_evaluation": timed(
            "cmf", lambda: [color.cmf(w) for w in wavelengths],
            1, args.repeats,
        ),
        "xyz_integration": timed(
            "xyz", lambda: color.xyz(spectrum), 20, args.repeats,
        ),
        "cct_duv": timed(
            "cct_duv", lambda: color.cct_duv(spectrum), 3, args.repeats,
        ),
        "cct_duv_unique": timed(
            "cct_duv_unique", lambda: color.cct_duv(unique_spectrum()),
            1, args.repeats,
        ),
        "full_analysis": timed(
            "full_analysis",
            lambda: engine.analyze(spectrum, lux=600, flicker=samples),
            3, args.repeats,
        ),
        "full_analysis_unique": timed(
            "full_analysis_unique",
            lambda: engine.analyze(unique_spectrum(), lux=600, flicker=samples),
            1, args.repeats,
        ),
        "flicker_metrics": timed(
            "flicker", lambda: flicker.metrics(samples), 5, args.repeats,
        ),
    }

    if importlib.util.find_spec("lux.gel") is not None:
        from lux import gel
        profile = gel.create_profile(
            [(380, 0.82), (500, 0.55), (780, 0.24)],
            name="synthetic benchmark profile",
            provenance="synthetic benchmark data",
            synthetic=True,
        )
        results["gel_transmission"] = timed(
            "gel", lambda: gel.apply_transmission(spectrum, profile),
            20, args.repeats,
        )
    else:
        results["gel_transmission"] = {"status": "NOT IMPLEMENTED"}

    if importlib.util.find_spec("lux.fixtures") is not None:
        from lux import fixtures
        left = fixtures.from_dict({
            "manufacturer": "synthetic", "model": "A", "spectrum": spectrum,
            "cct_kelvin": 5600, "duv": 0.001, "illuminance_lux": 800,
        })
        right = fixtures.from_dict({
            "manufacturer": "synthetic", "model": "B", "spectrum": spectrum,
            "cct_kelvin": 5600, "duv": 0.001, "illuminance_lux": 600,
        })
        results["fixture_comparison"] = timed(
            "fixtures", lambda: fixtures.compare(left, right),
            20, args.repeats,
        )
    else:
        results["fixture_comparison"] = {"status": "NOT IMPLEMENTED"}

    try:
        import resource
        peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        memory = {
            "status": "VERIFIED",
            "peak_rss_raw": peak_rss,
            "unit": "KiB on Linux; platform-specific elsewhere",
        }
    except (ImportError, AttributeError):
        memory = {"status": "NOT AVAILABLE"}

    document = {
        "schema_version": 1,
        "source_root": root,
        "lux_version": getattr(lux, "__version__", "unknown"),
        "environment": {
            "python": sys.version,
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "cpu_count": os.cpu_count(),
        },
        "method": {
            "repeats": args.repeats,
            "warmup": "one warm-up call per measured operation",
            "timing": "time.perf_counter; median milliseconds per call",
            "spectrum": "Lux Planckian SPD at 5600 K (380-780 nm, 5 nm samples)",
            "flicker_samples": 256,
            "cmf_samples_per_repeat": len(wavelengths),
            "note": "M2 and candidate must run in the same workflow job, runner and Python version.",
        },
        "benchmarks": results,
        "memory": memory,
    }
    with open(args.output, "w", encoding="utf-8") as target:
        json.dump(document, target, sort_keys=True, indent=2, allow_nan=False)
        target.write("\n")


if __name__ == "__main__":
    main()
