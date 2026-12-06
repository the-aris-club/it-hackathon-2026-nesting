"""Verify benchmark records and summarize their paired results.

The records do not include placements; this cannot independently validate geometry.
"""

import argparse
import hashlib
import json
import math
import statistics
from pathlib import Path
from typing import Any

from shapely.geometry import Polygon


def read_records(
    path: Path, engine: str, manifest: dict[str, Any], data: Path
) -> dict[str, dict[str, Any]]:
    names = manifest["held_out"]
    if not isinstance(names, list) or len(names) != len(set(names)):
        raise ValueError("invalid manifest")
    if any(not isinstance(name, str) or Path(name).name != name for name in names):
        raise ValueError("invalid manifest filename")
    rows: dict[str, dict[str, Any]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        name = Path(row["input"]).name
        if name in rows or name not in names:
            raise ValueError(f"duplicate or foreign case: {name}")
        if (
            row["engine"] != engine
            or row["split"] != "held_out"
            or row["dataset_commit"] != manifest["source_commit"]
        ):
            raise ValueError(f"wrong provenance: {name}")
        if (
            type(row["valid"]) is not bool
            or type(row["timed_out"]) is not bool
            or type(row["sets"]) is not int
            or row["sets"] < 0
        ):
            raise ValueError(f"invalid result type: {name}")
        if row["timed_out"] and row["valid"]:
            raise ValueError(f"timeout marked valid: {name}")
        if not row["valid"] and row["sets"] != 0:
            raise ValueError(f"failure has sets: {name}")
        if any(
            isinstance(row[key], bool)
            or not isinstance(row[key], (int, float))
            or not math.isfinite(row[key])
            for key in ("elapsed", "limit", "waste", "utilization")
        ):
            raise ValueError(f"nonfinite metric: {name}")
        if (
            row["limit"] <= 0
            or row["elapsed"] < 0
            or (row["valid"] and row["elapsed"] > row["limit"])
        ):
            raise ValueError(f"invalid runtime: {name}")
        problem = json.loads((data / name).read_text(encoding="utf-8"))
        fabric = problem["L"] * problem["W"]
        set_area = math.fsum(
            piece["quantity"]
            * (
                math.pi * piece["radius"] ** 2
                if "radius" in piece
                else Polygon(piece["vertices"]).area
            )
            for piece in problem["pieces"]
        )
        used = row["sets"] * set_area
        if (
            fabric <= 0
            or used > fabric + 0.01
            or abs(row["waste"] - (fabric - used)) > 0.01
            or abs(row["utilization"] - used / fabric) > 1e-8
        ):
            raise ValueError(f"inconsistent area metrics: {name}")
        rows[name] = row
    if set(rows) != set(names):
        raise ValueError("benchmark does not cover the complete manifest")
    return rows


def summarize(rows: dict[str, dict[str, Any]]) -> dict[str, Any]:
    values = list(rows.values())
    times = [row["elapsed"] for row in values]
    return {
        "valid": sum(row["valid"] for row in values),
        "timeouts": sum(row["timed_out"] for row in values),
        "sets_sum": sum(row["sets"] for row in values),
        "waste_sum": math.fsum(row["waste"] for row in values),
        "utilization_mean": statistics.mean(row["utilization"] for row in values),
        "elapsed_mean": statistics.mean(times),
        "elapsed_median": statistics.median(times),
        "elapsed_max": max(times),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    for option in ("manifest", "data", "baseline", "adaptive"):
        parser.add_argument(f"--{option}", required=True)
    args = parser.parse_args()
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    baseline = read_records(Path(args.baseline), "baseline", manifest, Path(args.data))
    adaptive = read_records(Path(args.adaptive), "adaptive", manifest, Path(args.data))
    revisions = {row["revision"] for row in [*baseline.values(), *adaptive.values()]}
    limits = {row["limit"] for row in [*baseline.values(), *adaptive.values()]}
    if len(revisions) != 1 or len(limits) != 1:
        raise ValueError("benchmark revisions or deadlines differ")
    comparison = {"wins": 0, "ties": 0, "losses": 0}
    for name, row in adaptive.items():
        delta = row["sets"] - baseline[name]["sets"]
        comparison["wins" if delta > 0 else "losses" if delta < 0 else "ties"] += 1
    baseline_metrics, adaptive_metrics = summarize(baseline), summarize(adaptive)
    base_waste = baseline_metrics["waste_sum"]
    report = {
        "cases": len(adaptive),
        "revision": revisions.pop(),
        "dataset_commit": manifest["source_commit"],
        "limit": limits.pop(),
        "baseline": baseline_metrics,
        "adaptive": adaptive_metrics,
        "comparison": comparison,
        "waste_reduction_fraction": (base_waste - adaptive_metrics["waste_sum"])
        / base_waste
        if base_waste
        else None,
        "hashes": {
            "baseline_sha256": hashlib.sha256(
                Path(args.baseline).read_bytes()
            ).hexdigest(),
            "adaptive_sha256": hashlib.sha256(
                Path(args.adaptive).read_bytes()
            ).hexdigest(),
        },
        "geometry_independently_verified": False,
    }
    print(json.dumps(report, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
