"""Run each benchmark in a separate process with a wall-clock limit."""

import argparse
import json
import subprocess
import sys
from time import monotonic
from typing import Any


def run_case(path: str, limit: float) -> dict[str, Any]:
    if limit <= 0:
        raise ValueError("limit must be positive")
    start = monotonic()
    report: dict[str, Any] = {"input": path, "timed_out": False, "valid": False}
    try:
        process = subprocess.run(
            [
                sys.executable,
                "-m",
                "nesting",
                "benchmark",
                path,
                "--seconds",
                str(limit * 0.8),
            ],
            capture_output=True,
            text=True,
            timeout=limit,
            check=False,
        )
        if process.returncode == 0:
            report.update(json.loads(process.stdout))
        else:
            report["error"] = process.stderr or process.stdout
    except subprocess.TimeoutExpired:
        report["timed_out"] = True
        report["error"] = "process exceeded deadline"
    report["elapsed"] = monotonic() - start
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=float, default=120.0)
    parser.add_argument("inputs", nargs="+")
    args = parser.parse_args()
    print(
        json.dumps(
            [run_case(path, args.limit) for path in args.inputs], allow_nan=False
        )
    )


if __name__ == "__main__":
    main()
