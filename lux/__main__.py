import argparse, json, sys
from . import __version__, color, data, engine, flicker

def measure(path, a, lux=None, samples=None):
    spec = data.load(path, 2)
    return engine.analyze(spec, lux, samples, a.target_k, a.target_lux), spec

def main(argv=None):
    ap = argparse.ArgumentParser(prog="lux", description="Lux filmmaking toolkit")
    sub = ap.add_subparsers(dest="cmd", required=True)
    def cmd(name, *files):
        p = sub.add_parser(name)
        for f in files:
            p.add_argument(f)
        p.add_argument("--target-k", type=float, default=5600)
        p.add_argument("--target-lux", type=float, default=800)
        return p
    for name in ("analyze", "report"):
        p = cmd(name, "spectrum")
        p.add_argument("--lux", type=float)
        p.add_argument("--flicker")
        if name == "report":
            p.add_argument("--project", required=True)
            p.add_argument("--id", required=True)
            p.add_argument("--fixture")
            p.add_argument("--conditions", default="not recorded")
    cmd("cct", "spectrum"); cmd("validate", "spectrum"); cmd("compare", "key", "fill")
    p = sub.add_parser("mix")
    p.add_argument("parts", nargs="+", help="file.csv=weight")
    p = sub.add_parser("flicker")
    p.add_argument("samples"); p.add_argument("--rate", type=float); p.add_argument("--shutter", type=float)
    for name in ("gel", "gels"):
        p = sub.add_parser(name)
        p.add_argument("values", type=float, nargs="*")
        p.add_argument("--source", type=float); p.add_argument("--target", type=float)
    sub.add_parser("demo")
    a = ap.parse_args(argv)
    try:
        if a.cmd in ("gel", "gels"):
            v = a.values or [a.source, a.target]
            if len(v) != 2 or None in v:
                raise ValueError("give source and target Kelvin")
            shift, name = engine.gel(*v)
            print(f"{name}  ({shift:+.0f} mired)")
            return 0
        if a.cmd == "demo":
            r = engine.analyze(color.planck(3200), lux=350)
        elif a.cmd == "flicker":
            r = flicker.metrics([x[0] for x in data.load(a.samples, 1)], a.rate, a.shutter)
        elif a.cmd == "mix":
            pairs = [x.rsplit("=", 1) for x in a.parts]
            if any(len(x) != 2 for x in pairs):
                raise ValueError("use file.csv=weight")
            spec = data.mix([sorted(data.load(f, 2)) for f, _ in pairs], [float(w) for _, w in pairs])
            r = engine.analyze(spec)
        elif a.cmd == "compare":
            k, f = measure(a.key, a)[0], measure(a.fill, a)[0]
            r = {"key": k, "fill": f}
            if k.get("cct") and f.get("cct"):
                r["difference"] = {"mired": round(1e6/f["cct"] - 1e6/k["cct"], 1),
                                   "duv": round(f["duv"] - k["duv"], 4)}
        elif a.cmd in ("cct", "validate"):
            res, spec = measure(a.spectrum, a)
            if "bad_spectrum" in res["flags"]:
                raise ValueError(res["advice"][0][0])
            r = ({"valid": True, "points": len(spec)} if a.cmd == "validate" else
                 {"cct": res["cct"], "duv": res["duv"], **color.chromaticity(sorted(spec))})
        else:
            samples = [x[0] for x in data.load(a.flicker, 1)] if a.flicker else None
            r, _ = measure(a.spectrum, a, a.lux, samples)
            if a.cmd == "report":
                r = {"project": a.project, "measurement": a.id, "conditions": a.conditions,
                     "fixture": data.fixture(a.fixture) if a.fixture else None,
                     "software": f"lux {__version__}",
                     "method": "CIE 1931 2-deg analytic fit; CCT/Duv in CIE 1960 UCS",
                     "uncertainty": "not quantified", "not_computed": ["CRI", "TLCI", "TM-30"],
                     "targets": {"kelvin": a.target_k, "lux": a.target_lux}, "result": r}
    except (OSError, ValueError) as e:
        print("lux:", e, file=sys.stderr)
        return 2
    print(json.dumps(r, indent=2, allow_nan=False))
    return 0

if __name__ == "__main__":
    sys.exit(main())
