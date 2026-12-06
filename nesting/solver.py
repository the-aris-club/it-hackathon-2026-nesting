"""Conservative baseline. It packs bounding boxes, not exact shapes."""

from copy import deepcopy
from time import monotonic
from typing import Any

from nesting.constants import GAP


def _size(piece: dict[str, Any]) -> tuple[float, float, float, float]:
    if "radius" in piece:
        radius = float(piece["radius"])
        return 2 * radius, 2 * radius, -radius, -radius
    x_values = [float(entry[0]) for entry in piece["vertices"]]
    y_values = [float(entry[1]) for entry in piece["vertices"]]
    return (
        max(x_values) - min(x_values),
        max(y_values) - min(y_values),
        min(x_values),
        min(y_values),
    )


def solve(
    problem: dict[str, Any], seconds: float = 10.0, max_sets: int | None = None
) -> dict[str, Any]:
    end = monotonic() + max(0.0, seconds)
    # Each shelf stores y, height and the next available x coordinate.
    shelves: list[list[float]] = []
    output: list[dict[str, Any]] = []
    pieces = [entry for entry in problem["pieces"] for _ in range(entry["quantity"])]
    pieces.sort(key=lambda entry: _size(entry)[1], reverse=True)
    if not pieces:
        return {"placements": []}
    set_id = 0
    while monotonic() < end:
        trial = deepcopy(shelves)
        group = []
        for piece in pieces:
            if monotonic() >= end:
                return {"placements": output}
            width, height, minx, miny = _size(piece)
            if (
                width <= 0
                or height <= 0
                or width > problem["L"]
                or height > problem["W"]
            ):
                return {"placements": output}
            selected = next(
                (
                    row
                    for row in trial
                    if height <= row[1] and row[2] + width <= problem["L"]
                ),
                None,
            )
            if selected is None:
                y_coord = trial[-1][0] + trial[-1][1] + GAP if trial else 0.0
                if y_coord + height > problem["W"]:
                    return {"placements": output}
                selected = [y_coord, height, 0.0]
                trial.append(selected)
            y_coord, _, x_coord = selected
            placed: dict[str, Any] = {"piece_id": piece["id"], "set_id": set_id}
            if "radius" in piece:
                placed["center"] = [x_coord - minx, y_coord - miny]
            else:
                placed["vertices"] = [
                    [float(orig_x) - minx + x_coord, float(orig_y) - miny + y_coord]
                    for orig_x, orig_y in piece["vertices"]
                ]
            group.append(placed)
            selected[2] += width + GAP
        output.extend(group)
        shelves = trial
        set_id += 1
        if max_sets is not None and set_id >= max_sets:
            break
    return {"placements": output}
