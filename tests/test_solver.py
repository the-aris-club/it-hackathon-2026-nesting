from nesting.solver import solve
from nesting.validate import validate


def test_solver_produces_complete_circle_sets():
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 2, "radius": 1}]}
    solution = solve(problem, seconds=1)
    result = validate(problem, solution)
    assert result.valid
    assert result.sets >= 1
