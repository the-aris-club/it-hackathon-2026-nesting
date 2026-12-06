from nesting.validate import validate


def test_empty_placement_is_valid_with_zero_sets():
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    result = validate(problem, {"placements": []})
    assert result.valid
    assert result.sets == 0
    assert result.waste == 100


def test_complete_circle_set_has_correct_waste():
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    result = validate(
        problem, {"placements": [{"piece_id": "a", "set_id": 0, "center": [1, 1]}]}
    )
    assert result.valid
    assert result.sets == 1
    assert abs(result.waste - (100 - 3.141592653589793)) < 1e-10


def test_circle_set_with_two_spaced_pieces_is_valid():
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 2, "radius": 1}]}
    placements = [{"piece_id": "a", "set_id": 0, "center": p} for p in [[1, 1], [4, 1]]]
    result = validate(problem, {"placements": placements})
    assert result.valid
    assert result.sets == 1


def test_rejects_non_integer_set_id():
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    result = validate(
        problem, {"placements": [{"piece_id": "a", "set_id": "one", "center": [1, 1]}]}
    )
    assert not result.valid


def test_rejects_incomplete_set():
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 2, "radius": 1}]}
    result = validate(
        problem, {"placements": [{"piece_id": "a", "set_id": 1, "center": [1, 1]}]}
    )
    assert not result.valid


def test_rejects_circle_gap_below_one_mm():
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 2, "radius": 1}]}
    placements = [
        {"piece_id": "a", "set_id": 1, "center": p} for p in [[1, 1], [3.999, 1]]
    ]
    assert not validate(problem, {"placements": placements}).valid


def test_accepts_rotation_and_rejects_reflection():
    vertices = [[0, 0], [2, 0], [0, 1]]
    problem = {
        "L": 10,
        "W": 10,
        "pieces": [{"id": "a", "quantity": 1, "vertices": vertices}],
    }
    rotated = {
        "placements": [
            {"piece_id": "a", "set_id": 1, "vertices": [[1, 1], [1, 3], [0, 1]]}
        ]
    }
    reflected = {
        "placements": [
            {"piece_id": "a", "set_id": 1, "vertices": [[2, 0], [0, 0], [2, 1]]}
        ]
    }
    assert validate(problem, rotated).valid
    assert not validate(problem, reflected).valid


def test_rejects_circle_inside_polygon():
    problem = {
        "L": 20,
        "W": 20,
        "pieces": [
            {
                "id": "p",
                "quantity": 1,
                "vertices": [[0, 0], [10, 0], [10, 10], [0, 10]],
            },
            {"id": "c", "quantity": 1, "radius": 1},
        ],
    }
    solution = {
        "placements": [
            {
                "piece_id": "p",
                "set_id": 1,
                "vertices": [[0, 0], [10, 0], [10, 10], [0, 10]],
            },
            {"piece_id": "c", "set_id": 1, "center": [5, 5]},
        ]
    }
    assert not validate(problem, solution).valid
