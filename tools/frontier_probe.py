"""Probe PackingSolver on the frontier (n+1) instance of development cases.

Experiment tool, not part of the nesting package. Builds the same instance as
nesting.packing.pack but lets the caller change the objective and pass extra
PackingSolver arguments, then validates any certificate with nesting.validate.

Usage example:
  python tools/frontier_probe.py --case set_000000.json --target 29 --seconds 20 \
      --objective feasibility --extra --use-tree-search-relative-positions true
"""

import argparse
import json
import math
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from nesting.constants import GAP  # noqa: E402
from nesting.validate import validate  # noqa: E402

DATA = Path("data/training/train")


def build_instance(problem, sets, objective, gap, bins):
    item_types = []
    for piece in problem["pieces"]:
        item = {
            "copies": piece["quantity"] * sets,
            "allowed_rotations": [{"start": 0, "end": 360}],
        }
        if "radius" in piece:
            item.update({"type": "circle", "radius": piece["radius"]})
        else:
            item.update(
                {
                    "type": "polygon",
                    "vertices": [
                        {"x": x, "y": y} for x, y in piece["vertices"]
                    ],
                }
            )
        item_types.append(item)
    instance = {
        "objective": objective,
        "parameters": {"item_item_minimum_spacing": gap},
        "bin_types": [
            {
                "type": "rectangle",
                "width": problem["L"],
                "height": problem["W"],
                "copies": bins,
            }
        ],
        "item_types": item_types,
    }
    return instance


def certificate_to_solution(problem, certificate, sets):
    if not certificate:
        return {"placements": []}
    bins = certificate.get("bins")
    if not bins:
        return {"placements": []}
    counts = Counter()
    placements = []
    for item in bins[0]["items"]:
        index = item["id"]
        piece = problem["pieces"][index]
        set_id = counts[index] // piece["quantity"]
        counts[index] += 1
        x, y = item["x"], item["y"]
        placed = {"set_id": set_id, "piece_id": piece["id"]}
        if "radius" in piece:
            placed["center"] = [x, y]
        else:
            angle = math.radians(item["angle"])
            cosine, sine = math.cos(angle), math.sin(angle)
            placed["vertices"] = [
                [
                    x + cosine * ox - sine * oy,
                    y + sine * ox + cosine * oy,
                ]
                for ox, oy in piece["vertices"]
            ]
        placements.append(placed)
    return {"placements": placements}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True)
    parser.add_argument("--data", default=str(DATA))
    parser.add_argument("--target", type=int, required=True)
    parser.add_argument("--seconds", type=float, default=20.0)
    parser.add_argument("--objective", default="feasibility")
    parser.add_argument("--gap", type=float, default=GAP)
    parser.add_argument("--bins", type=int, default=1)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--extra", nargs=argparse.REMAINDER, default=[])
    args = parser.parse_args()

    problem = json.loads((Path(args.data) / args.case).read_text(encoding="utf-8"))
    instance = build_instance(
        problem, args.target, args.objective, args.gap, args.bins
    )
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="frontier-") as tmp:
        input_path = Path(tmp) / "input.json"
        cert_path = Path(tmp) / "certificate.json"
        input_path.write_text(json.dumps(instance), encoding="utf-8")
        command = [
            args.binary,
            "--input",
            str(input_path),
            "--certificate",
            str(cert_path),
            "--time-limit",
            str(args.seconds),
            "--verbosity-level",
            "1",
        ]
        if args.seed is not None:
            command += ["--seed", str(args.seed)]
        command += args.extra
        completed = subprocess.run(
            command, capture_output=True, text=True, timeout=args.seconds + 30
        )
        elapsed = time.monotonic() - start
        stdout = completed.stdout
        report = {
            "case": args.case,
            "target": args.target,
            "objective": args.objective,
            "gap": args.gap,
            "seconds": args.seconds,
            "extra": args.extra,
            "seed": args.seed,
            "returncode": completed.returncode,
            "elapsed": round(elapsed, 2),
            "certificate": cert_path.is_file(),
            "bins": None,
            "proven_infeasible": "Is proven infeasible: true" in stdout,
            "valid": False,
            "sets": 0,
            "width": None,
        }
        if cert_path.is_file():
            certificate = json.loads(cert_path.read_text(encoding="utf-8"))
            if certificate and certificate.get("bins"):
                report["bins"] = len(certificate["bins"])
            solution = certificate_to_solution(problem, certificate, args.target)
            result = validate(problem, solution)
            report["valid"] = result.valid
            report["sets"] = result.sets
            report["errors"] = list(result.errors)
            if certificate and certificate.get("bins"):
                xs = [
                    vertex[0]
                    for placed in solution["placements"]
                    for vertex in (
                        [placed["center"]] if "center" in placed else placed["vertices"]
                    )
                ]
                report["x_max"] = max(xs) if xs else None
        tail = [line for line in stdout.splitlines() if line.strip()][-12:]
        report["stdout_tail"] = tail
        print(json.dumps(report), flush=True)


if __name__ == "__main__":
    main()
