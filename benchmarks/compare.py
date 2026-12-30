"""Compare two Lux benchmark JSON documents."""
import argparse
import json
import statistics


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    with open(args.baseline, encoding="utf-8") as source:
        baseline = json.load(source)
    with open(args.candidate, encoding="utf-8") as source:
        candidate = json.load(source)

    comparison = {}
    for name, base_result in baseline["benchmarks"].items():
        candidate_result = candidate["benchmarks"].get(name, {})
        if (base_result.get("status") != "VERIFIED"
                or candidate_result.get("status") != "VERIFIED"):
            comparison[name] = {
                "status": "NOT COMPARABLE",
                "baseline_status": base_result.get("status"),
                "candidate_status": candidate_result.get("status"),
            }
            continue
        base_ms = base_result.get("median_ms_per_call",
                                  base_result.get("median_ms_per_import"))
        candidate_ms = candidate_result.get("median_ms_per_call",
                                             candidate_result.get("median_ms_per_import"))
        comparison[name] = {
            "status": "VERIFIED",
            "baseline_median_ms": base_ms,
            "candidate_median_ms": candidate_ms,
            "speedup_ratio": base_ms / candidate_ms if candidate_ms else None,
            "change_percent": (
                (candidate_ms / base_ms - 1.0) * 100.0 if base_ms else None
            ),
        }

    output = {
        "schema_version": 1,
        "baseline_version": baseline.get("lux_version"),
        "candidate_version": candidate.get("lux_version"),
        "same_environment": baseline.get("environment") == candidate.get("environment"),
        "baseline_environment": baseline.get("environment"),
        "candidate_environment": candidate.get("environment"),
        "comparison": comparison,
        "warning": "Measurements are comparable only when both source revisions run on the same runner and Python version. One workflow run satisfies that constraint; results are not a universal performance claim.",
    }
    with open(args.output, "w", encoding="utf-8") as target:
        json.dump(output, target, sort_keys=True, indent=2, allow_nan=False)
        target.write("\n")


if __name__ == "__main__":
    main()
