"""Tiny rigid rotation that avoids a published checker's parallel-edge bug.

The website checker treats two edges as collinear when the absolute cross
product is at most 1e-12, then compares bounding boxes.  Two parallel edges a
few millimetres apart can therefore be reported as intersecting.  Rotating each
placement by a deterministic sub-microradian angle keeps the layout a valid
rigid placement while moving those edges away from the threshold.

This does not change set counts, piece shapes or the 1 mm gap guarantee.  Every
nudged placement is revalidated and must stay inside the sheet.
"""

import argparse
import json
from math import cos, sin
from pathlib import Path
from typing import Any

from nesting.validate import validate

GOLDEN_RATIO_FRACTION = 0.6180339887498949
MAX_ANGLE = 1e-6


def _delta(index: int) -> float:
    return MAX_ANGLE * (2 * ((index * GOLDEN_RATIO_FRACTION) % 1) - 1)


def _nudged_vertices(
    vertices: list[list[float]], delta: float, length: float, width: float
) -> list[list[float]]:
    count = len(vertices)
    center_x = sum(vertex[0] for vertex in vertices) / count
    center_y = sum(vertex[1] for vertex in vertices) / count
    cosine, sine = cos(delta), sin(delta)
    moved = [
        [
            center_x + cosine * (x_coord - center_x) - sine * (y_coord - center_y),
            center_y + sine * (x_coord - center_x) + cosine * (y_coord - center_y),
        ]
        for x_coord, y_coord in vertices
    ]
    min_x = min(vertex[0] for vertex in moved)
    max_x = max(vertex[0] for vertex in moved)
    min_y = min(vertex[1] for vertex in moved)
    max_y = max(vertex[1] for vertex in moved)
    shift_x = max(0.0, -min_x) - max(0.0, max_x - length)
    shift_y = max(0.0, -min_y) - max(0.0, max_y - width)
    return [[x_coord + shift_x, y_coord + shift_y] for x_coord, y_coord in moved]


def nudge(problem: dict[str, Any], solution: dict[str, Any]) -> dict[str, Any]:
    original = validate(problem, solution)
    if not original.valid:
        raise ValueError(f"cannot nudge an invalid solution: {original.errors}")
    placements = []
    for index, placed in enumerate(solution["placements"]):
        if "vertices" in placed:
            placed = {
                **placed,
                "vertices": _nudged_vertices(
                    placed["vertices"],
                    _delta(index),
                    float(problem["L"]),
                    float(problem["W"]),
                ),
            }
        placements.append(placed)
    nudged = {"placements": placements}
    result = validate(problem, nudged)
    if not result.valid or result.sets != original.sets:
        raise ValueError(f"nudge changed the solution: {result.errors}")
    return nudged


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("solution")
    parser.add_argument("output")
    args = parser.parse_args()
    problem = json.loads(Path(args.input).read_text(encoding="utf-8"))
    solution = json.loads(Path(args.solution).read_text(encoding="utf-8"))
    nudged = nudge(problem, solution)
    Path(args.output).write_text(json.dumps(nudged, allow_nan=False), encoding="utf-8")


if __name__ == "__main__":
    main()
