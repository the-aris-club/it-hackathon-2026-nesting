import json

from nesting.optimize_worker import search
from nesting.validate import validate


def _circle(set_id: int, x_coord: float) -> dict:
    return {"set_id": set_id, "piece_id": "a", "center": [x_coord, 1.0]}


def test_search_retries_the_frontier(tmp_path, monkeypatch):
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    calls = []

    def fake_solve(problem, seconds=10.0, max_sets=None):
        return {"placements": [_circle(0, 1.0)]}

    def fake_pack(problem, binary, sets, seconds):
        calls.append(sets)
        if sets != 2 or calls.count(2) < 2:
            raise RuntimeError("no certificate")
        return {"placements": [_circle(0, 1.0), _circle(1, 4.0)]}

    monkeypatch.setattr("nesting.optimize_worker.solve", fake_solve)
    monkeypatch.setattr("nesting.optimize_worker.pack", fake_pack)
    path = tmp_path / "best.json"
    search(problem, "binary", 1.0, path)
    # The first attempt at the frontier failed, so it must be tried again.
    assert calls.count(2) >= 2
    result = validate(problem, json.loads(path.read_text(encoding="utf-8")))
    assert result.valid
    assert result.sets == 2
