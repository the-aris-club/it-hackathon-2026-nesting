"""Supervise a search worker and return its last verified checkpoint."""

import json
import os
import subprocess
import sys
from contextlib import suppress
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from typing import Any


def optimize(problem: dict[str, Any], binary: str, seconds: float) -> dict[str, Any]:
    if not Path(binary).is_file() or not os.access(binary, os.X_OK):
        raise ValueError(
            f"PackingSolver executable not found or not executable: {binary}"
        )
    if seconds <= 0:
        return {"placements": []}
    start = monotonic()
    with TemporaryDirectory(prefix="nesting-search-") as directory:
        input_path, output_path = (
            Path(directory) / "input.json",
            Path(directory) / "best.json",
        )
        input_path.write_text(json.dumps(problem, allow_nan=False), encoding="utf-8")
        remaining = seconds - (monotonic() - start)
        budget = remaining * 0.8
        if budget <= 0:
            return {"placements": []}
        process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "nesting.optimize_worker",
                str(input_path),
                str(output_path),
                binary,
                str(budget),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            process.wait(timeout=budget)
        except subprocess.TimeoutExpired:
            with suppress(ProcessLookupError):
                process.terminate()
            try:
                process.wait(timeout=min(0.5, seconds * 0.1))
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        if output_path.is_file():
            return json.loads(output_path.read_text(encoding="utf-8"))
        return {"placements": []}
