import argparse
import json
import sys

from . import (
    __version__, camera, color, data, engine, flicker, fixtures, gel, lighting,
)


def measure(path, args, illuminance=None, samples=None):
    spectrum = data.load(path, 2)
    return engine.analyze(
        spectrum, illuminance, samples, args.target_k, args.target_lux
    ), spectrum


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="lux", description="Lux offline cinematography lighting toolkit"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    def command(name, *files):
        item = sub.add_parser(name)
        for filename in files:
            item.add_argument(filename)
        item.add_argument("--target-k", type=float, default=5600)
        item.add_argument("--target-lux", type=float, default=800)
        return item

    for name in ("analyze", "report"):
        item = command(name, "spectrum")
        item.add_argument("--lux", type=float)
        item.add_argument("--flicker")
        if name == "report":
            item.add_argument("--project", required=True)
            item.add_argument("--id", required=True)
            item.add_argument("--fixture")
            item.add_argument("--conditions", default="not recorded")

    command("cct", "spectrum")
    command("validate", "spectrum")
    command("compare", "key", "fill")

    item = sub.add_parser("mix")
    item.add_argument("parts", nargs="+", help="file.csv=weight")

    item = sub.add_parser("flicker")
    item.add_argument("samples")
    item.add_argument("--rate", type=float)
    item.add_argument("--shutter", type=float)
    item.add_argument("--max-frequency", type=float)

    for name in ("gel", "gels"):
        item = sub.add_parser(name)
        item.add_argument("values", type=float, nargs="*")
        item.add_argument("--source", type=float)
        item.add_argument("--target", type=float)

    item = sub.add_parser("gel-apply", help="apply measured gel transmission CSV profiles")
    item.add_argument("spectrum")
    item.add_argument("profiles", nargs="+")

    item = sub.add_parser("fixture-compare", help="compare two fixture JSON records")
    item.add_argument("left")
    item.add_argument("right")

    item = sub.add_parser("camera", help="assess measured flicker against camera timing")
    item.add_argument("samples")
    item.add_argument("--sample-rate", type=float, required=True)
    item.add_argument("--frame-rate", type=float, required=True)
    shutter = item.add_mutually_exclusive_group(required=True)
    shutter.add_argument("--shutter-angle", type=float)
    shutter.add_argument("--shutter-time", type=float)
    item.add_argument("--max-frequency", type=float)
    item.add_argument("--sensor-readout", type=float)

    item = sub.add_parser("lighting", help="generate an integrated key/fill lighting report")
    item.add_argument("key_fixture")
    item.add_argument("fill_fixture")
    item.add_argument("--target-cct", type=float)
    item.add_argument("--key-gel", action="append", default=[])
    item.add_argument("--fill-gel", action="append", default=[])
    item.add_argument("--camera-samples")
    item.add_argument("--sample-rate", type=float)
    item.add_argument("--frame-rate", type=float)
    item.add_argument("--shutter-angle", type=float)
    item.add_argument("--shutter-time", type=float)
    item.add_argument("--max-frequency", type=float)
    item.add_argument("--sensor-readout", type=float)

    sub.add_parser("demo")
    args = parser.parse_args(argv)

    try:
        if args.cmd in ("gel", "gels"):
            values = args.values or [args.source, args.target]
            if len(values) != 2 or None in values:
                raise ValueError("give source and target Kelvin")
            shift, label = engine.gel(*values)
            print("{}  ({:+.0f} mired)".format(label, shift))
            return 0

        if args.cmd == "demo":
            result = engine.analyze(color.planck(3200), illuminance=350)

        elif args.cmd == "flicker":
            samples = [row[0] for row in data.load(args.samples, 1)]
            if args.rate is None:
                result = flicker.metrics(samples, shutter_s=args.shutter)
            else:
                result = flicker.analyze_waveform(
                    samples, args.rate,
                    max_expected_frequency_hz=args.max_frequency,
                    shutter_s=args.shutter,
                )

        elif args.cmd == "gel-apply":
            spectrum = data.load(args.spectrum, 2)
            profiles = [gel.load_csv(path) for path in args.profiles]
            result = gel.correction_report(spectrum, profiles)

        elif args.cmd == "fixture-compare":
            result = fixtures.compare(
                fixtures.load_json(args.left),
                fixtures.load_json(args.right),
            )

        elif args.cmd == "camera":
            samples = [row[0] for row in data.load(args.samples, 1)]
            result = camera.assess(
                samples,
                args.sample_rate,
                args.frame_rate,
                shutter_angle_deg=args.shutter_angle,
                shutter_time_s=args.shutter_time,
                max_expected_frequency_hz=args.max_frequency,
                sensor_readout_time_s=args.sensor_readout,
            )

        elif args.cmd == "lighting":
            camera_result = None
            if args.camera_samples:
                if args.sample_rate is None or args.frame_rate is None:
                    raise ValueError("camera samples require --sample-rate and --frame-rate")
                if (args.shutter_angle is None) == (args.shutter_time is None):
                    raise ValueError("camera samples require exactly one shutter option")
                samples = [row[0] for row in data.load(args.camera_samples, 1)]
                camera_result = camera.assess(
                    samples, args.sample_rate, args.frame_rate,
                    shutter_angle_deg=args.shutter_angle,
                    shutter_time_s=args.shutter_time,
                    max_expected_frequency_hz=args.max_frequency,
                    sensor_readout_time_s=args.sensor_readout,
                )
            elif any(value is not None for value in (
                args.sample_rate, args.frame_rate, args.shutter_angle,
                args.shutter_time, args.max_frequency, args.sensor_readout,
            )):
                raise ValueError("camera timing options require --camera-samples")
            result = lighting.compare_pair(
                fixtures.load_json(args.key_fixture),
                fixtures.load_json(args.fill_fixture),
                target_cct_kelvin=args.target_cct,
                camera_assessment=camera_result,
                key_gel_profiles=[gel.load_csv(path) for path in args.key_gel],
                fill_gel_profiles=[gel.load_csv(path) for path in args.fill_gel],
            )

        elif args.cmd == "mix":
            pairs = [part.rsplit("=", 1) for part in args.parts]
            if any(len(pair) != 2 for pair in pairs):
                raise ValueError("use file.csv=weight")
            spectrum = data.mix(
                [sorted(data.load(path, 2)) for path, _ in pairs],
                [float(weight) for _, weight in pairs],
            )
            result = engine.analyze(spectrum)

        elif args.cmd == "compare":
            key_result, _ = measure(args.key, args)
            fill_result, _ = measure(args.fill, args)
            result = {"key": key_result, "fill": fill_result}
            if key_result.get("cct") and fill_result.get("cct"):
                result["difference"] = {
                    "mired": round(
                        1e6 / fill_result["cct"] - 1e6 / key_result["cct"], 1
                    ),
                    "duv": round(fill_result["duv"] - key_result["duv"], 4),
                }

        elif args.cmd in ("cct", "validate"):
            analysis, spectrum = measure(args.spectrum, args)
            if "bad_spectrum" in analysis["flags"]:
                raise ValueError(analysis["advice"][0][0])
            if args.cmd == "validate":
                result = {"valid": True, "points": len(spectrum)}
            else:
                result = {
                    "cct": analysis["cct"],
                    "duv": analysis["duv"],
                    **color.chromaticity(sorted(spectrum)),
                }

        else:
            temporal_samples = (
                [row[0] for row in data.load(args.flicker, 1)]
                if args.flicker else None
            )
            result, _ = measure(
                args.spectrum, args, args.lux, temporal_samples
            )
            if args.cmd == "report":
                result = {
                    "project": args.project,
                    "measurement": args.id,
                    "conditions": args.conditions,
                    "fixture": (
                        data.fixture(args.fixture) if args.fixture else None
                    ),
                    "software": "lux {}".format(__version__),
                    "method": "CIE 1931 2-deg analytic fit; CCT/Duv in CIE 1960 UCS",
                    "uncertainty": "not quantified",
                    "not_computed": ["CRI", "TLCI", "TM-30"],
                    "targets": {
                        "kelvin": args.target_k,
                        "lux": args.target_lux,
                    },
                    "result": result,
                }

    except (OSError, ValueError) as error:
        print("lux:", error, file=sys.stderr)
        return 2

    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
