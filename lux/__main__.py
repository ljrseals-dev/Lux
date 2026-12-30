import argparse, csv, json, math, sys
from . import color, engine

def load(path, column):
    """CSV rows. Header lines at the top are skipped; bad data rows are errors."""
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for n, row in enumerate(csv.reader(f), 1):
            if not row or row[0].startswith("#"):
                continue
            try:
                vals = [float(x) for x in row[:column]]
                if len(vals) < column or not all(map(math.isfinite, vals)):
                    raise ValueError
            except ValueError:
                if not rows:
                    continue
                raise ValueError(f"{path} line {n}: bad value")
            rows.append(vals)
    return rows

def main(argv=None):
    ap = argparse.ArgumentParser(prog="lux", description="Lux filmmaking toolkit")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analyze", help="check a spectrum CSV (nm,power)")
    a.add_argument("spectrum")
    a.add_argument("--lux", type=float)
    a.add_argument("--flicker", help="CSV of light samples, one per line")
    a.add_argument("--target-k", type=float, default=5600)
    a.add_argument("--target-lux", type=float, default=800)
    g = sub.add_parser("gel", help="gel to take a source to a target Kelvin")
    g.add_argument("source", type=float)
    g.add_argument("target", type=float)
    sub.add_parser("demo", help="run on a simulated 3200K lamp")
    x = ap.parse_args(argv)
    try:
        if x.cmd == "gel":
            shift, name = engine.gel(x.source, x.target)
            print(f"{name}  ({shift:+.0f} mired)")
            return 0
        if x.cmd == "demo":
            r = engine.analyze(color.planck(3200), lux=350)
        else:
            flick = [v[0] for v in load(x.flicker, 1)] if x.flicker else None
            r = engine.analyze(load(x.spectrum, 2), x.lux, flick, x.target_k, x.target_lux)
    except (OSError, ValueError) as e:
        print("lux:", e, file=sys.stderr)
        return 2
    print(json.dumps(r, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
