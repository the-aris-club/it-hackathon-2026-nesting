"""Run each benchmark in its own POSIX process group with a deadline."""

import argparse
import json
import os
import signal
import subprocess
import sys
from time import monotonic
from typing import Any


def run_case(
    path: str, limit: float, engine: str, binary: str | None, sets: int
) -> dict[str, Any]:
    if limit <= 0:
        raise ValueError("limit must be positive")
    start = monotonic()
    report: dict[str, Any] = {"input": path, "timed_out": False, "valid": False}
    command = [
        sys.executable,
        "-m",
        "nesting",
        "benchmark",
        path,
        "--seconds",
        str(limit * 0.8),
        "--engine",
        engine,
        "--sets",
        str(sets),
    ]
    if binary:
        command.extend(["--binary", binary])
    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    try:
        stdout, stderr = process.communicate(timeout=limit)
        if process.returncode == 0:
            report.update(json.loads(stdout))
        else:
            report["error"] = stderr or stdout
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            report["process_exited"] = True
        process.communicate()
        report["timed_out"] = True
        report["error"] = "process exceeded deadline"
    report["elapsed"] = monotonic() - start
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=float, default=120.0)
    parser.add_argument(
        "--engine", choices=("baseline", "packing", "adaptive"), default="baseline"
    )
    parser.add_argument("--binary")
    parser.add_argument("--sets", type=int, default=1)
    parser.add_argument("inputs", nargs="+")
    args = parser.parse_args()
    if args.engine in ("packing", "adaptive") and not args.binary:
        parser.error("packing and adaptive require --binary")
    print(
        json.dumps(
            [
                run_case(path, args.limit, args.engine, args.binary, args.sets)
                for path in args.inputs
            ],
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
