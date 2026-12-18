"""Edge cases from the published problem statement for the internal checker."""

import math

import pytest

from nesting.validate import validate

SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10]]
TRIANGLE = [[0, 0], [2, 0], [0, 1]]


def problem(vertices, quantity=1, length=50, width=50):
    return {
        "L": length,
        "W": width,
        "pieces": [{"id": "a", "quantity": quantity, "vertices": vertices}],
    }


def placed(vertices, set_id=0, piece_id="a"):
    return {"piece_id": piece_id, "set_id": set_id, "vertices": vertices}


def test_mirrored_polygon_is_rejected():
    mirrored = [[0, 0], [0, 2], [1, 0]]
    assert not validate(problem(TRIANGLE), {"placements": [placed(mirrored)]}).valid


def test_rotated_polygon_is_accepted():
    angle = math.radians(37.5)
    cosine, sine = math.cos(angle), math.sin(angle)
    rotated = [
        [10 + cosine * x_coord - sine * y_coord, 10 + sine * x_coord + cosine * y_coord]
        for x_coord, y_coord in TRIANGLE
    ]
    assert validate(problem(TRIANGLE), {"placements": [placed(rotated)]}).valid


def test_missing_extra_or_reordered_vertices_are_rejected():
    exact = {"placements": [placed(TRIANGLE)]}
    assert validate(problem(TRIANGLE), exact).valid
    missing = {"placements": [placed([[0, 0], [2, 0]])]}
    extra = {"placements": [placed([*TRIANGLE, [1, 1]])]}
    reordered = {"placements": [placed([[0, 0], [0, 1], [2, 0]])]}
    reversed_winding = {"placements": [placed(list(reversed(TRIANGLE)))]}
    for candidate in (missing, extra, reordered, reversed_winding):
        assert not validate(problem(TRIANGLE), candidate).valid


def test_scaled_copy_is_rejected():
    scaled = [[0, 0], [4, 0], [0, 2]]
    assert not validate(problem(TRIANGLE), {"placements": [placed(scaled)]}).valid


def test_incomplete_set_and_extra_copy_are_rejected():
    two = problem(TRIANGLE, quantity=2)
    one = {"placements": [placed(TRIANGLE)]}
    complete = {
        "placements": [placed(TRIANGLE), placed([[10, 10], [12, 10], [10, 11]])]
    }
    extra = {
        "placements": [
            placed(TRIANGLE),
            placed([[10, 10], [12, 10], [10, 11]]),
            placed([[20, 20], [22, 20], [20, 21]]),
        ]
    }
    assert not validate(two, one).valid
    assert validate(two, complete).valid
    assert not validate(two, extra).valid


def test_overlap_and_touch_are_rejected():
    two = problem(SQUARE, quantity=2)
    overlap = {
        "placements": [placed(SQUARE), placed([[5, 5], [15, 5], [15, 15], [5, 15]])]
    }
    touch = {
        "placements": [placed(SQUARE), placed([[10, 0], [20, 0], [20, 10], [10, 10]])]
    }
    for candidate in (overlap, touch):
        assert not validate(two, candidate).valid


def test_exactly_one_millimetre_gap_is_accepted():
    two = problem(SQUARE, quantity=2)
    exact = {
        "placements": [placed(SQUARE), placed([[11, 0], [21, 0], [21, 10], [11, 10]])]
    }
    just_under = {
        "placements": [
            placed(SQUARE),
            placed([[10.999999, 0], [20.999999, 0], [20.999999, 10], [10.999999, 10]]),
        ]
    }
    assert validate(two, exact).valid
    assert not validate(two, just_under).valid


def test_outside_fabric_rejected_and_edge_touching_accepted():
    sheet = problem(SQUARE, length=20, width=20)
    outside = {"placements": [placed([[11, 0], [21, 0], [21, 10], [11, 10]])]}
    touching = {"placements": [placed([[10, 0], [20, 0], [20, 10], [10, 10]])]}
    corner = {"placements": [placed([[0, 0], [10, 0], [10, 10], [0, 10]])]}
    assert not validate(sheet, outside).valid
    assert validate(sheet, touching).valid
    assert validate(sheet, corner).valid


def test_circle_uses_center_only():
    circle = {"L": 20, "W": 20, "pieces": [{"id": "c", "quantity": 1, "radius": 2}]}
    center = {"placements": [{"piece_id": "c", "set_id": 0, "center": [5, 5]}]}
    vertices_instead = {
        "placements": [
            {"piece_id": "c", "set_id": 0, "vertices": [[3, 3], [7, 3], [7, 7], [3, 7]]}
        ]
    }
    assert validate(circle, center).valid
    assert not validate(circle, vertices_instead).valid
    assert not validate(
        circle, {"placements": [{"piece_id": "c", "set_id": 0, "center": [19, 19]}]}
    ).valid
    touching = {"placements": [{"piece_id": "c", "set_id": 0, "center": [2, 2]}]}
    assert validate(circle, touching).valid


def test_polygon_requires_vertices():
    polygon = problem(SQUARE)
    center_only = {"placements": [{"piece_id": "a", "set_id": 0, "center": [5, 5]}]}
    assert not validate(polygon, center_only).valid


def test_concave_piece_can_nest_in_concavity():
    outer = [[0, 0], [10, 0], [10, 4], [4, 4], [4, 10], [0, 10]]
    inner = [[0, 0], [2, 0], [2, 2], [0, 2]]
    board = {
        "L": 80,
        "W": 80,
        "pieces": [
            {"id": "outer", "quantity": 1, "vertices": outer},
            {"id": "inner", "quantity": 1, "vertices": inner},
        ],
    }
    inside = {
        "placements": [
            placed(outer, piece_id="outer"),
            placed([[5, 5], [7, 5], [7, 7], [5, 7]], piece_id="inner"),
        ]
    }
    too_close = {
        "placements": [
            placed(outer, piece_id="outer"),
            placed([[3.5, 5], [5.5, 5], [5.5, 7], [3.5, 7]], piece_id="inner"),
        ]
    }
    assert validate(board, inside).valid
    assert not validate(board, too_close).valid


def test_set_ids_may_repeat_or_skip_but_must_form_complete_sets():
    one = {
        "L": 100,
        "W": 100,
        "pieces": [{"id": "a", "quantity": 1, "vertices": TRIANGLE}],
    }
    same_set = {
        "placements": [
            placed(TRIANGLE, set_id=3),
            placed([[10, 10], [12, 10], [10, 11]], set_id=3),
        ]
    }
    skipped = {
        "placements": [
            placed(TRIANGLE, set_id=5),
            placed([[10, 10], [12, 10], [10, 11]], set_id=9),
        ]
    }
    assert not validate(one, same_set).valid
    assert validate(one, skipped).sets == 2


def test_set_id_must_be_a_real_integer():
    one = {
        "L": 100,
        "W": 100,
        "pieces": [{"id": "a", "quantity": 1, "vertices": TRIANGLE}],
    }
    for bad in (True, 1.0, "1", None):
        assert not validate(one, {"placements": [placed(TRIANGLE, set_id=bad)]}).valid


def test_nan_inf_and_bool_coordinates_are_rejected():
    polygon = problem(SQUARE)
    bad_values = (float("nan"), float("inf"), float("-inf"), True)
    for bad in bad_values:
        vertices = [[0, 0], [bad, 0], [10, 10], [0, 10]]
        assert not validate(polygon, {"placements": [placed(vertices)]}).valid
    circle = {"L": 20, "W": 20, "pieces": [{"id": "c", "quantity": 1, "radius": 2}]}
    assert not validate(
        circle,
        {"placements": [{"piece_id": "c", "set_id": 0, "center": [float("nan"), 5]}]},
    ).valid


def test_degenerate_and_duplicate_vertex_submissions_are_rejected():
    polygon = problem(SQUARE)
    collinear = {"placements": [placed([[0, 0], [5, 0], [10, 0], [0, 0]])]}
    duplicated = {"placements": [placed([[0, 0], [10, 0], [10, 0], [0, 10]])]}
    assert not validate(polygon, collinear).valid
    assert not validate(polygon, duplicated).valid


@pytest.mark.xfail(
    reason="extreme finite coordinates overflow the best-fit rotation; GEOS then raises",
    strict=True,
)
def test_extreme_finite_coordinates_are_rejected_without_crashing():
    polygon = problem(SQUARE)
    huge = [[0, 0], [1e308, 0], [0, 1e308], [0, 0]]
    assert not validate(polygon, {"placements": [placed(huge)]}).valid


def test_empty_solution_is_valid():
    polygon = problem(SQUARE)
    result = validate(polygon, {"placements": []})
    assert result.valid
    assert result.sets == 0
    assert result.waste == 2500
