"""Search several fixed set targets and checkpoint verified solutions."""

import json
import math
import signal
import subprocess
import sys
from pathlib import Path
from time import monotonic
from typing import Any

from shapely.geometry import Polygon

from nesting.packing import pack
from nesting.solver import solve
from nesting.validate import validate


def checkpoint(path: Path, solution: dict[str, Any]) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(solution, allow_nan=False), encoding="utf-8")
    temporary.replace(path)


def search(problem: dict[str, Any], binary: str, seconds: float, path: Path) -> None:
    deadline = monotonic() + seconds
    first = solve(problem, min(1.0, seconds / 5), max_sets=1)
    first_result = validate(problem, first)
    lower = first_result.sets if first_result.valid else 0
    checkpoint(path, first if first_result.valid else {"placements": []})
    baseline = solve(problem, min(1.0, seconds / 5))
    result = validate(problem, baseline)
    if result.valid and result.sets > lower:
        lower = result.sets
        checkpoint(path, baseline)
    set_area = sum(
        piece["quantity"]
        * (
            math.pi * piece["radius"] ** 2
            if "radius" in piece
            else Polygon(piece["vertices"]).area
        )
        for piece in problem["pieces"]
    )
    if set_area <= 0:
        return
    piece_count = sum(piece["quantity"] for piece in problem["pieces"])
    # ponytail: cap candidates at 2,000 pieces until validation has bounded memory and runtime.
    upper = min(math.floor(problem["L"] * problem["W"] / set_area), 2000 // piece_count)
    while lower < upper and deadline - monotonic() > 0.2:
        target = (lower + upper + 1) // 2
        remaining = deadline - monotonic()
        try:
            candidate = pack(
                problem, binary, target, min(20.0, max(0.1, remaining - 0.2))
            )
            checked = validate(problem, candidate)
            if checked.valid and checked.sets == target:
                checkpoint(path, candidate)
                lower = target
            else:
                upper = target - 1
        except (
            OSError,
            ValueError,
            RuntimeError,
            subprocess.TimeoutExpired,
            KeyError,
            TypeError,
        ):
            # A failed heuristic attempt is not a proof of infeasibility.
            upper = target - 1


def stop_search(signum: int, frame: Any) -> None:
    raise SystemExit(1)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, stop_search)
    input_path, output_path, binary, seconds = sys.argv[1:]
    search(
        json.loads(Path(input_path).read_text(encoding="utf-8")),
        binary,
        float(seconds),
        Path(output_path),
    )
