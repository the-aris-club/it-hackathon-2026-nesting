"""Local research commands. Runtime limits are not yet hard deadlines."""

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
    elif args.command == "optimize" or (
        args.command == "benchmark" and args.engine == "adaptive"
    ):
        if not args.binary:
            parser.error("optimize requires --binary")
        solution = optimize(
            problem, args.binary, max(0.0, args.seconds - (monotonic() - start))
        )
    elif args.command == "pack" or (
        args.command == "benchmark" and args.engine == "packing"
    ):
        if not args.binary:
            parser.error("pack requires --binary")
        solution = pack(problem, args.binary, args.sets, args.seconds)
    else:
        solution = solve(problem, args.seconds)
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
