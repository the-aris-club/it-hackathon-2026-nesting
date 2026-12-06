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
    errors: tuple[str, ...]


def _point(value: Any) -> tuple[float, float]:
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError("invalid point")
    if any(
        isinstance(v, bool) or not isinstance(v, (float, int)) or not isfinite(v)
        for v in value
    ):
        raise ValueError("invalid coordinate")
    return float(value[0]), float(value[1])


def _rigid(original: list[Any], placed: list[Any]) -> bool:
    if len(original) != len(placed) or len(original) < 3:
        return False
    src = [_point(p) for p in original]
    dst = [_point(p) for p in placed]
    anchor = next(
        (
            i
            for i in range(1, len(src))
            if hypot(src[i][0] - src[0][0], src[i][1] - src[0][1]) > EPS
        ),
        None,
    )
    if anchor is None:
        return False
    ax, ay = src[anchor][0] - src[0][0], src[anchor][1] - src[0][1]
    bx, by = dst[anchor][0] - dst[0][0], dst[anchor][1] - dst[0][1]
    length = hypot(ax, ay)
    if abs(hypot(bx, by) - length) > EPS:
        return False
    c, s = (
        (ax * bx + ay * by) / (length * length),
        (ax * by - ay * bx) / (length * length),
    )
    return all(
        hypot(
            dst[i][0] - (dst[0][0] + c * (x - src[0][0]) - s * (y - src[0][1])),
            dst[i][1] - (dst[0][1] + s * (x - src[0][0]) + c * (y - src[0][1])),
        )
        <= EPS
        for i, (x, y) in enumerate(src)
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
                x, y = _point(placed["center"])
                r = float(piece["radius"])
                if (
                    x - r < -EPS
                    or y - r < -EPS
                    or x + r > problem["L"] + EPS
                    or y + r > problem["W"] + EPS
                ):
                    raise ValueError("circle outside fabric")
                shape: Any = Point(x, y)
            else:
                if not _rigid(piece["vertices"], placed["vertices"]):
                    raise ValueError("invalid polygon transformation")
                shape = Polygon([_point(p) for p in placed["vertices"]])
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
                r = 0.0
            for other, other_r in shapes:
                if shape.distance(other) - r - other_r < 1.0 - EPS:
                    raise ValueError("pieces too close")
            shapes.append((shape, r))
        expected = Counter({p["id"]: p["quantity"] for p in problem["pieces"]})
        if any(count != expected for count in counts.values()):
            raise ValueError("incomplete set")
        set_area = sum(
            p["quantity"]
            * (pi * p["radius"] ** 2 if "radius" in p else Polygon(p["vertices"]).area)
            for p in problem["pieces"]
        )
        return Result(True, len(counts), area - len(counts) * set_area, ())
    except (KeyError, TypeError, ValueError, IndexError, OverflowError) as error:
        return Result(False, 0, area, (str(error),))
