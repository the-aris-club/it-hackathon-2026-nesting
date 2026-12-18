"""Local research commands. --deadline adds a process-level wall-clock cap."""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path
from time import monotonic

from nesting.optimize import optimize
from nesting.packing import pack
from nesting.solver import solve
from nesting.validate import validate


def _search_budget(requested: float, deadline: float | None, start: float) -> float:
    """Clamp a search budget so validation and output still fit the deadline."""
    if deadline is None:
        return requested
    reserve = min(10.0, max(1.0, deadline * 0.1))
    remaining = deadline - (monotonic() - start) - reserve
    return max(0.0, min(requested, remaining))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "command", choices=("solve", "benchmark", "validate", "pack", "optimize")
    )
    parser.add_argument("input", help="problem JSON path, or - for stdin")
    parser.add_argument("--solution", help="placement JSON for validate")
    parser.add_argument("--binary", help="PackingSolver irregular executable")
    parser.add_argument(
        "--engine", choices=("baseline", "packing", "adaptive"), default="baseline"
    )
    parser.add_argument(
        "--sets", type=int, default=1, help="number of complete sets to attempt"
    )
    parser.add_argument(
        "--seconds",
        type=float,
        default=10.0,
        help="solver search budget, not a hard runtime limit",
    )
    parser.add_argument(
        "--deadline",
        type=float,
        default=None,
        help="optional hard wall-clock limit for the whole process (seconds)",
    )
    args = parser.parse_args()
    start = monotonic()
    if args.input == "-":
        problem = json.load(sys.stdin)
    else:
        problem = json.loads(Path(args.input).read_text(encoding="utf-8"))
    if args.command == "validate":
        if not args.solution:
            parser.error("validate requires --solution")
        solution = json.loads(Path(args.solution).read_text(encoding="utf-8"))
    else:
        budget = _search_budget(args.seconds, args.deadline, start)
        if args.command == "optimize" or (
            args.command == "benchmark" and args.engine == "adaptive"
        ):
            if not args.binary:
                parser.error("optimize requires --binary")
            solution = optimize(problem, args.binary, budget)
        elif args.command == "pack" or (
            args.command == "benchmark" and args.engine == "packing"
        ):
            if not args.binary:
                parser.error("pack requires --binary")
            solution = (
                pack(problem, args.binary, args.sets, budget)
                if budget > 0
                else {"placements": []}
            )
        else:
            solution = solve(problem, budget)
    result = validate(problem, solution)
    if args.command in ("solve", "pack", "optimize"):
        # A malformed placement must never be emitted as a competitive solution.
        print(
            json.dumps(
                solution if result.valid else {"placements": []}, allow_nan=False
            )
        )
    else:
        report = asdict(result)
        report["seconds"] = monotonic() - start
        print(json.dumps(report, allow_nan=False))
        if not result.valid:
            sys.exit(1)


if __name__ == "__main__":
    main()
