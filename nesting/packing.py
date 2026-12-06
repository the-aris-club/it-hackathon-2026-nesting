"""Fixed-set PackingSolver adapter. Feasibility failure proves nothing."""

import json
import math
import subprocess
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from nesting.constants import GAP
from nesting.validate import validate


def pack(
    problem: dict[str, Any], binary: str, sets: int, seconds: float
) -> dict[str, Any]:
    if sets < 1 or seconds <= 0:
        raise ValueError("sets and seconds must be positive")
    item_types = []
    for piece in problem["pieces"]:
        item: dict[str, Any] = {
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
                        {"x": x_coord, "y": y_coord}
                        for x_coord, y_coord in piece["vertices"]
                    ],
                }
            )
        item_types.append(item)
    instance = {
        "objective": "feasibility",
        "parameters": {"item_item_minimum_spacing": GAP},
        "bin_types": [
            {
                "type": "rectangle",
                "width": problem["L"],
                "height": problem["W"],
                "copies": 1,
            }
        ],
        "item_types": item_types,
    }
    with TemporaryDirectory(prefix="nesting-") as tmp:
        input_path, cert_path = Path(tmp) / "input.json", Path(tmp) / "certificate.json"
        input_path.write_text(json.dumps(instance), encoding="utf-8")
        completed = subprocess.run(
            [
                binary,
                "--input",
                str(input_path),
                "--certificate",
                str(cert_path),
                "--time-limit",
                str(seconds),
                "--verbosity-level",
                "0",
            ],
            capture_output=True,
            text=True,
            timeout=seconds + 1,
            check=False,
        )
        if completed.returncode != 0 or not cert_path.is_file():
            raise RuntimeError(
                f"PackingSolver failed or produced no certificate: {completed.stderr}"
            )
        certificate = json.loads(cert_path.read_text(encoding="utf-8"))
    bins = certificate["bins"]
    if bins is None or bins == []:
        return {"placements": []}
    if len(bins) != 1 or bins[0]["id"] != 0 or bins[0].get("copies", 1) != 1:
        raise ValueError("certificate must contain one fabric sheet")
    counts: Counter[int] = Counter()
    placements = []
    for item in bins[0]["items"]:
        index = item["id"]
        if (
            type(index) is not int
            or not 0 <= index < len(problem["pieces"])
            or item.get("mirror", False)
        ):
            raise ValueError("invalid certificate item")
        piece = problem["pieces"][index]
        set_id = counts[index] // piece["quantity"]
        counts[index] += 1
        x_coord, y_coord = item["x"], item["y"]
        placed: dict[str, Any] = {"set_id": set_id, "piece_id": piece["id"]}
        if "radius" in piece:
            placed["center"] = [x_coord, y_coord]
        else:
            angle = math.radians(item["angle"])
            cosine, sine = math.cos(angle), math.sin(angle)
            placed["vertices"] = [
                [
                    x_coord + cosine * orig_x - sine * orig_y,
                    y_coord + sine * orig_x + cosine * orig_y,
                ]
                for orig_x, orig_y in piece["vertices"]
            ]
        placements.append(placed)
    solution = {"placements": placements}
    result = validate(problem, solution)
    if not result.valid or result.sets != sets:
        raise ValueError(f"invalid or incomplete certificate: {result.errors}")
    return solution
