from nesting.validate import validate


def test_empty_is_valid():
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    result = validate(problem, {"placements": []})
    assert result.valid
    assert result.sets == 0
    assert result.waste == 100


def test_circle_waste():
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    result = validate(
        problem, {"placements": [{"piece_id": "a", "set_id": 0, "center": [1, 1]}]}
    )
    assert result.valid
    assert result.sets == 1
    assert abs(result.waste - (100 - 3.141592653589793)) < 1e-10


def test_spaced_circles():
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 2, "radius": 1}]}
    placements = [
        {"piece_id": "a", "set_id": 0, "center": center} for center in [[1, 1], [4, 1]]
    ]
    result = validate(problem, {"placements": placements})
    assert result.valid
    assert result.sets == 1


def test_non_integer_set_id():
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


def test_rejects_small_gap():
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 2, "radius": 1}]}
    placements = [
        {"piece_id": "a", "set_id": 1, "center": center}
        for center in [[1, 1], [3.999, 1]]
    ]
    assert not validate(problem, {"placements": placements}).valid


def test_rotation_not_reflection():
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


def test_rejects_inside_circle():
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


def test_short_edge_scaling():
    vertices = [[0, 0], [0.000001, 0], [100, 1]]
    problem = {
        "L": 110,
        "W": 10,
        "pieces": [{"id": "a", "quantity": 1, "vertices": vertices}],
    }
    scaled = [[0, 0], [0.000001005, 0], [100.5, 1.005]]
    solution = {"placements": [{"piece_id": "a", "set_id": 1, "vertices": scaled}]}
    assert not validate(problem, solution).valid


def test_fabric_utilization():
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    solution = {"placements": [{"piece_id": "a", "set_id": 1, "center": [1, 1]}]}
    assert (
        abs(validate(problem, solution).utilization - 3.141592653589793 / 100) < 1e-12
    )


def test_requires_micrometre_precision():
    import math

    vertices = [[0, 0], [2, 0], [0, 1]]
    problem = {
        "L": 10,
        "W": 10,
        "pieces": [{"id": "a", "quantity": 1, "vertices": vertices}],
    }
    angle = math.radians(30)
    cosine, sine = math.cos(angle), math.sin(angle)
    exact = [
        [1 + cosine * x_coord - sine * y_coord, 1 + sine * x_coord + cosine * y_coord]
        for x_coord, y_coord in vertices
    ]
    exact_solution = {"placements": [{"piece_id": "a", "set_id": 0, "vertices": exact}]}
    assert validate(problem, exact_solution).valid
    rounded = [[round(x_coord, 3), round(y_coord, 3)] for x_coord, y_coord in exact]
    rounded_solution = {
        "placements": [{"piece_id": "a", "set_id": 0, "vertices": rounded}]
    }
    assert not validate(problem, rounded_solution).valid


def test_gap_tolerance_is_one_micrometre():
    square = [[0, 0], [10, 0], [10, 10], [0, 10]]
    problem = {
        "L": 30,
        "W": 10,
        "pieces": [{"id": "a", "quantity": 2, "vertices": square}],
    }

    def solution(offset):
        return {
            "placements": [
                {"piece_id": "a", "set_id": 0, "vertices": square},
                {
                    "piece_id": "a",
                    "set_id": 0,
                    "vertices": [
                        [x_coord + offset, y_coord] for x_coord, y_coord in square
                    ],
                },
            ]
        }

    assert not validate(problem, solution(10.999998)).valid
    assert validate(problem, solution(11.0000005)).valid
