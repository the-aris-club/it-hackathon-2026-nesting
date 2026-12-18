"""Properties of the nudge: a rigid, tiny rotation that never mirrors."""

import math
import random

from shapely.geometry import Polygon

from nesting.nudge import MAX_ANGLE, nudge
from nesting.validate import validate


def star_polygon(rng, count):
    while True:
        angles = sorted(rng.uniform(0, 2 * math.pi) for _ in range(count))
        vertices = [
            [
                50 + rng.uniform(3, 20) * math.cos(angle),
                50 + rng.uniform(3, 20) * math.sin(angle),
            ]
            for angle in angles
        ]
        if Polygon(vertices).is_valid and Polygon(vertices).area > 0:
            return vertices


def rigid_fit(source, target):
    """Best-fit rotation/translation from source to target; returns angle and residual."""
    src_x = sum(point[0] for point in source) / len(source)
    src_y = sum(point[1] for point in source) / len(source)
    dst_x = sum(point[0] for point in target) / len(target)
    dst_y = sum(point[1] for point in target) / len(target)
    real = imaginary = 0.0
    for (x_coord, y_coord), (placed_x, placed_y) in zip(source, target, strict=True):
        source_x, source_y = x_coord - src_x, y_coord - src_y
        target_x, target_y = placed_x - dst_x, placed_y - dst_y
        real += target_x * source_x + target_y * source_y
        imaginary += target_y * source_x - target_x * source_y
    angle = math.atan2(imaginary, real)
    cosine, sine = math.cos(angle), math.sin(angle)
    residual = max(
        math.hypot(
            dst_x + cosine * (x_coord - src_x) - sine * (y_coord - src_y) - placed_x,
            dst_y + sine * (x_coord - src_x) + cosine * (y_coord - src_y) - placed_y,
        )
        for (x_coord, y_coord), (placed_x, placed_y) in zip(source, target, strict=True)
    )
    return angle, residual


def signed_area(vertices):
    return 0.5 * sum(
        x1 * y2 - x2 * y1
        for (x1, y1), (x2, y2) in zip(
            vertices, vertices[1:] + vertices[:1], strict=True
        )
    )


def test_nudge_is_a_tiny_rigid_rotation_without_mirroring():
    rng = random.Random(20261218)
    for _ in range(40):
        vertices = star_polygon(rng, rng.randint(3, 12))
        problem = {
            "L": 100,
            "W": 100,
            "pieces": [{"id": "a", "quantity": 1, "vertices": vertices}],
        }
        solution = {
            "placements": [{"piece_id": "a", "set_id": 0, "vertices": vertices}]
        }
        assert validate(problem, solution).valid
        result = nudge(problem, solution)
        moved = result["placements"][0]["vertices"]
        angle, residual = rigid_fit(vertices, moved)
        assert abs(angle) <= MAX_ANGLE + 1e-12
        assert residual <= 1e-9
        assert math.copysign(1, signed_area(moved)) == math.copysign(
            1, signed_area(vertices)
        )
        for index, (x_coord, y_coord) in enumerate(vertices):
            for other_index in range(index):
                before = math.hypot(
                    x_coord - vertices[other_index][0],
                    y_coord - vertices[other_index][1],
                )
                after = math.hypot(
                    moved[index][0] - moved[other_index][0],
                    moved[index][1] - moved[other_index][1],
                )
                assert abs(before - after) <= 1e-9
        checked = validate(problem, result)
        assert checked.valid
        assert checked.sets == 1
        assert all(0 <= x_coord <= 100 for x_coord, _ in moved)
        assert all(0 <= y_coord <= 100 for _, y_coord in moved)


def test_nudge_keeps_circles_and_identity_fields():
    problem = {
        "L": 50,
        "W": 50,
        "pieces": [{"id": "c", "quantity": 1, "radius": 2}],
    }
    solution = {"placements": [{"piece_id": "c", "set_id": 7, "center": [10, 10]}]}
    result = nudge(problem, solution)
    assert result == solution


def test_nudge_is_deterministic():
    rng = random.Random(7)
    vertices = star_polygon(rng, 6)
    problem = {
        "L": 100,
        "W": 100,
        "pieces": [{"id": "a", "quantity": 1, "vertices": vertices}],
    }
    solution = {"placements": [{"piece_id": "a", "set_id": 0, "vertices": vertices}]}
    assert nudge(problem, solution) == nudge(problem, solution)
