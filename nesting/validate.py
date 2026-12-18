"""Conservative geometry checks. This is not the official checker."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from math import hypot, isfinite, pi
from typing import Any

from shapely.errors import GEOSException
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


def _matched(
    original: list[Any], placed: list[Any]
) -> list[tuple[float, float]] | None:
    """Reconstruct the exact rigid copy the checker would compare against.

    Follows the problem statement: best-fit rotation from corresponding
    vertices, then every submitted vertex must lie within EPS of the copy.
    """
    if len(original) != len(placed) or len(original) < 3:
        return None
    src = [_point(entry) for entry in original]
    dst = [_point(entry) for entry in placed]
    src_x = sum(point[0] for point in src) / len(src)
    src_y = sum(point[1] for point in src) / len(src)
    dst_x = sum(point[0] for point in dst) / len(dst)
    dst_y = sum(point[1] for point in dst) / len(dst)
    real = imaginary = 0.0
    for (x_coord, y_coord), (placed_x, placed_y) in zip(src, dst, strict=True):
        source_x, source_y = x_coord - src_x, y_coord - src_y
        target_x, target_y = placed_x - dst_x, placed_y - dst_y
        real += target_x * source_x + target_y * source_y
        imaginary += target_y * source_x - target_x * source_y
    if real == 0.0 and imaginary == 0.0:
        return None
    length = hypot(real, imaginary)
    cosine, sine = real / length, imaginary / length
    matched = [
        (
            dst_x + cosine * (x_coord - src_x) - sine * (y_coord - src_y),
            dst_y + sine * (x_coord - src_x) + cosine * (y_coord - src_y),
        )
        for x_coord, y_coord in src
    ]
    if any(
        hypot(matched_x - placed_x, matched_y - placed_y) > EPS
        for (matched_x, matched_y), (placed_x, placed_y) in zip(
            matched, dst, strict=True
        )
    ):
        return None
    return matched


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
                matched = _matched(piece["vertices"], placed["vertices"])
                if matched is None:
                    raise ValueError("invalid polygon transformation")
                shape = Polygon(matched)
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
    except (
        KeyError,
        TypeError,
        ValueError,
        IndexError,
        OverflowError,
        GEOSException,
    ) as error:
        return Result(False, 0, area, 0.0, (str(error),))
