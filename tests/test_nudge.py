from nesting.nudge import MAX_ANGLE, nudge
from nesting.validate import validate

SQUARE = [[0, 0], [5, 0], [5, 5], [0, 5]]
PROBLEM = {
    "L": 30,
    "W": 10,
    "pieces": [{"id": "a", "quantity": 2, "vertices": SQUARE}],
}


def solution(offset):
    return {
        "placements": [
            {"piece_id": "a", "set_id": 0, "vertices": SQUARE},
            {
                "piece_id": "a",
                "set_id": 0,
                "vertices": [
                    [x_coord + offset, y_coord] for x_coord, y_coord in SQUARE
                ],
            },
        ]
    }


def test_nudge_keeps_validity_and_sets():
    original = solution(6.5)
    assert validate(PROBLEM, original).valid
    result = nudge(PROBLEM, original)
    checked = validate(PROBLEM, result)
    assert checked.valid
    assert checked.sets == validate(PROBLEM, original).sets
    assert result["placements"][0]["vertices"] != original["placements"][0]["vertices"]


def test_nudge_clamps_to_sheet():
    problem = {
        "L": 10,
        "W": 10,
        "pieces": [{"id": "a", "quantity": 1, "vertices": SQUARE}],
    }
    result = nudge(
        problem,
        {"placements": [{"piece_id": "a", "set_id": 0, "vertices": SQUARE}]},
    )
    vertices = result["placements"][0]["vertices"]
    assert all(0 <= x_coord <= 10 for x_coord, _ in vertices)
    assert all(0 <= y_coord <= 10 for _, y_coord in vertices)
    assert validate(problem, result).valid


def test_nudge_rejects_invalid_solution():
    try:
        nudge(PROBLEM, solution(4.5))
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_max_angle_is_sub_microradian():
    assert 0 < MAX_ANGLE <= 1e-6
