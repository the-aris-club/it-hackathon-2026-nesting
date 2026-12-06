"""Conservative baseline. It packs bounding boxes, not exact shapes."""

from copy import deepcopy
from time import monotonic
from typing import Any

GAP = 1.001


def _size(piece: dict[str, Any]) -> tuple[float, float, float, float]:
    if "radius" in piece:
        r = float(piece["radius"])
        return 2 * r, 2 * r, -r, -r
    xs = [float(p[0]) for p in piece["vertices"]]
    ys = [float(p[1]) for p in piece["vertices"]]
    return max(xs) - min(xs), max(ys) - min(ys), min(xs), min(ys)


def solve(problem: dict[str, Any], seconds: float = 10.0) -> dict[str, Any]:
    end = monotonic() + max(0.0, seconds)
    # Each shelf stores y, height and the next available x coordinate.
    shelves: list[list[float]] = []
    output: list[dict[str, Any]] = []
    pieces = [p for p in problem["pieces"] for _ in range(p["quantity"])]
    pieces.sort(key=lambda p: _size(p)[1], reverse=True)
    if not pieces:
        return {"placements": []}
    set_id = 0
    while monotonic() < end:
        trial = deepcopy(shelves)
        group = []
        for piece in pieces:
            if monotonic() >= end:
                return {"placements": output}
            w, h, minx, miny = _size(piece)
            if w <= 0 or h <= 0 or w > problem["L"] or h > problem["W"]:
                return {"placements": output}
            selected = next(
                (row for row in trial if h <= row[1] and row[2] + w <= problem["L"]),
                None,
            )
            if selected is None:
                y = trial[-1][0] + trial[-1][1] + GAP if trial else 0.0
                if y + h > problem["W"]:
                    return {"placements": output}
                selected = [y, h, 0.0]
                trial.append(selected)
            y, _, x = selected
            placed: dict[str, Any] = {"piece_id": piece["id"], "set_id": set_id}
            if "radius" in piece:
                placed["center"] = [x - minx, y - miny]
            else:
                placed["vertices"] = [
                    [float(px) - minx + x, float(py) - miny + y]
                    for px, py in piece["vertices"]
                ]
            group.append(placed)
            selected[2] += w + GAP
        output.extend(group)
        shelves = trial
        set_id += 1
    return {"placements": output}
