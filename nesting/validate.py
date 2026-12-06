"""Conservative geometry checks. This is not the official checker."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from math import hypot, isfinite, pi
from typing import Any

from shapely.geometry import Point, Polygon

EPS = 1e-8


@dataclass(frozen=True)
class Result:
    valid: bool
    sets: int
    waste: float
    utilization: float
    errors: tuple[str, ...]


def _point(value: Any) -> tuple[float, float]:
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError("invalid point")
    if any(
        isinstance(coord, bool)
        or not isinstance(coord, (float, int))
        or not isfinite(coord)
        for coord in value
    ):
        raise ValueError("invalid coordinate")
    return float(value[0]), float(value[1])


def _rigid(original: list[Any], placed: list[Any]) -> bool:
    if len(original) != len(placed) or len(original) < 3:
        return False
    src = [_point(entry) for entry in original]
    dst = [_point(entry) for entry in placed]
    anchor = max(
        range(1, len(src)),
        key=lambda index: hypot(src[index][0] - src[0][0], src[index][1] - src[0][1]),
    )
    src_dx, src_dy = src[anchor][0] - src[0][0], src[anchor][1] - src[0][1]
    dst_dx, dst_dy = dst[anchor][0] - dst[0][0], dst[anchor][1] - dst[0][1]
    length = hypot(src_dx, src_dy)
    placed_length = hypot(dst_dx, dst_dy)
    if length <= EPS or placed_length <= EPS or abs(placed_length - length) > EPS:
        return False
    cosine, sine = (
        (src_dx * dst_dx + src_dy * dst_dy) / (length * placed_length),
        (src_dx * dst_dy - src_dy * dst_dx) / (length * placed_length),
    )
    return all(
        hypot(
            dst[index][0]
            - (
                dst[0][0]
                + cosine * (x_coord - src[0][0])
                - sine * (y_coord - src[0][1])
            ),
            dst[index][1]
            - (
                dst[0][1]
                + sine * (x_coord - src[0][0])
                + cosine * (y_coord - src[0][1])
            ),
        )
        <= EPS
        for index, (x_coord, y_coord) in enumerate(src)
    )


def validate(problem: dict[str, Any], solution: dict[str, Any]) -> Result:
    area = float(problem["L"]) * float(problem["W"])
    try:
        placements = solution["placements"]
        if not isinstance(placements, list):
            raise ValueError("placements must be a list")
        pieces = {piece["id"]: piece for piece in problem["pieces"]}
        counts: dict[Any, Counter[Any]] = defaultdict(Counter)
        shapes: list[tuple[Any, float]] = []
        for placed in placements:
            piece = pieces[placed["piece_id"]]
            if type(placed["set_id"]) is not int:
                raise ValueError("set_id must be an integer")
            counts[placed["set_id"]][piece["id"]] += 1
            if "radius" in piece:
                x_coord, y_coord = _point(placed["center"])
                radius = float(piece["radius"])
                if (
                    x_coord - radius < -EPS
                    or y_coord - radius < -EPS
                    or x_coord + radius > problem["L"] + EPS
                    or y_coord + radius > problem["W"] + EPS
                ):
                    raise ValueError("circle outside fabric")
                shape: Any = Point(x_coord, y_coord)
            else:
                if not _rigid(piece["vertices"], placed["vertices"]):
                    raise ValueError("invalid polygon transformation")
                shape = Polygon([_point(entry) for entry in placed["vertices"]])
                if not shape.is_valid:
                    raise ValueError("invalid polygon")
                minx, miny, maxx, maxy = shape.bounds
                if (
                    minx < -EPS
                    or miny < -EPS
                    or maxx > problem["L"] + EPS
                    or maxy > problem["W"] + EPS
                ):
                    raise ValueError("polygon outside fabric")
                radius = 0.0
            for other, other_r in shapes:
                if shape.distance(other) - radius - other_r < 1.0 - EPS:
                    raise ValueError("pieces too close")
            shapes.append((shape, radius))
        expected = Counter(
            {entry["id"]: entry["quantity"] for entry in problem["pieces"]}
        )
        if any(count != expected for count in counts.values()):
            raise ValueError("incomplete set")
        set_area = sum(
            entry["quantity"]
            * (
                pi * entry["radius"] ** 2
                if "radius" in entry
                else Polygon(entry["vertices"]).area
            )
            for entry in problem["pieces"]
        )
        used = len(counts) * set_area
        return Result(True, len(counts), area - used, used / area, ())
    except (KeyError, TypeError, ValueError, IndexError, OverflowError) as error:
        return Result(False, 0, area, 0.0, (str(error),))
