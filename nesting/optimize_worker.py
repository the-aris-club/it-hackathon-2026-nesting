"""Search fixed set targets and checkpoint verified solutions.

The area bound is loose for irregular nesting, so a failed feasibility attempt
above the best known solution says little: the same target often succeeds on a
later, longer attempt. The search therefore brackets cheaply with short
attempts, then spends most of the budget on the frontier, growing the attempt
cap after each failure and climbing again after each success.

Set NESTING_TRACE to a file path to append one JSON line per attempt.
"""

import json
import math
import os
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

# Share of the remaining time kept for frontier retries after bracketing.
FRONTIER_SHARE = 0.7
# Per-attempt caps (seconds) of the bracketing and frontier phases.
BRACKET_CAP = 8.0
FRONTIER_CAP = 50.0
MAX_FRONTIER_CAP = 60.0
FRONTIER_CAP_GROWTH = 1.5

SOLVER_ERRORS = (
    OSError,
    ValueError,
    RuntimeError,
    subprocess.TimeoutExpired,
    KeyError,
    TypeError,
)


def trace(event: dict[str, Any]) -> None:
    path = os.environ.get("NESTING_TRACE")
    if not path:
        return
    event["time"] = monotonic()
    with Path(path).open("a", encoding="utf-8") as output:
        output.write(json.dumps(event, allow_nan=False) + "\n")


def checkpoint(path: Path, solution: dict[str, Any]) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(solution, allow_nan=False), encoding="utf-8")
    temporary.replace(path)


def attempt(
    problem: dict[str, Any],
    binary: str,
    target: int,
    cap: float,
    path: Path,
) -> bool:
    """Try one target and checkpoint it when the checker accepts it."""
    start = monotonic()
    try:
        candidate = pack(problem, binary, target, cap)
        checked = validate(problem, candidate)
    except SOLVER_ERRORS:
        # A failed heuristic attempt is not a proof of infeasibility.
        trace(
            {
                "target": target,
                "cap": cap,
                "result": "error",
                "elapsed": monotonic() - start,
            }
        )
        return False
    success = checked.valid and checked.sets == target
    if success:
        checkpoint(path, candidate)
    trace(
        {
            "target": target,
            "cap": cap,
            "result": "ok" if success else "miss",
            "sets": checked.sets,
            "elapsed": monotonic() - start,
        }
    )
    return success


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
    area_upper = min(
        math.floor(problem["L"] * problem["W"] / set_area), 2000 // piece_count
    )
    # The bracket upper bound is only a search hint: a failed attempt lowers it,
    # but the frontier retries below may still push past it.
    upper = area_upper
    bracket_deadline = deadline - (deadline - monotonic()) * FRONTIER_SHARE
    while lower < upper:
        remaining = bracket_deadline - monotonic()
        if remaining <= 0.5:
            break
        target = (lower + upper + 1) // 2
        if attempt(problem, binary, target, min(BRACKET_CAP, remaining - 0.2), path):
            lower = target
        else:
            upper = target - 1
    trace(
        {
            "phase": "frontier",
            "lower": lower,
            "area_upper": area_upper,
            "remaining": deadline - monotonic(),
        }
    )
    cap = FRONTIER_CAP
    while lower < area_upper:
        remaining = deadline - monotonic()
        if remaining <= 0.5:
            break
        target = lower + 1
        if attempt(problem, binary, target, min(cap, remaining - 0.2), path):
            lower = target
            cap = FRONTIER_CAP
        else:
            cap = min(cap * FRONTIER_CAP_GROWTH, MAX_FRONTIER_CAP)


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
