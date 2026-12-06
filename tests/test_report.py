import json
import math
import subprocess
import sys


def test_report_checks_and_compares(tmp_path):
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    (tmp_path / "case.json").write_text(json.dumps(problem))
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps({"held_out": ["case.json"], "source_commit": "dataset"})
    )
    common = {
        "input": "case.json",
        "split": "held_out",
        "limit": 120,
        "revision": "version",
        "dataset_commit": "dataset",
        "timed_out": False,
        "valid": True,
        "elapsed": 1,
    }
    baseline = tmp_path / "baseline.jsonl"
    adaptive = tmp_path / "adaptive.jsonl"
    baseline.write_text(
        json.dumps(
            {**common, "engine": "baseline", "sets": 0, "waste": 100, "utilization": 0}
        )
        + "\n"
    )
    adaptive.write_text(
        json.dumps(
            {
                **common,
                "engine": "adaptive",
                "sets": 1,
                "waste": 100 - math.pi,
                "utilization": math.pi / 100,
            }
        )
        + "\n"
    )
    command = [
        sys.executable,
        "-m",
        "nesting.report",
        "--manifest",
        str(manifest),
        "--data",
        str(tmp_path),
        "--baseline",
        str(baseline),
        "--adaptive",
        str(adaptive),
    ]
    run = subprocess.run(command, capture_output=True, text=True, check=True)
    summary = json.loads(run.stdout)
    assert summary["cases"] == 1
    assert summary["comparison"] == {"wins": 1, "ties": 0, "losses": 0}
    assert abs(summary["waste_reduction_fraction"] - math.pi / 100) < 1e-12
    adaptive.write_text(
        json.dumps(
            {**common, "engine": "adaptive", "sets": 1, "waste": 0, "utilization": 1}
        )
        + "\n"
    )
    assert subprocess.run(command, capture_output=True, text=True).returncode != 0
    adaptive.write_text(
        json.dumps(
            {
                **common,
                "engine": "adaptive",
                "sets": 1,
                "waste": 100 - math.pi,
                "utilization": math.pi / 100,
                "elapsed": True,
            }
        )
        + "\n"
    )
    assert subprocess.run(command, capture_output=True, text=True).returncode != 0


def test_report_rejects_incomplete_manifest(tmp_path):
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    (tmp_path / "case.json").write_text(json.dumps(problem))
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps({"held_out": ["case.json"], "source_commit": "dataset"})
    )
    baseline = tmp_path / "baseline.jsonl"
    adaptive = tmp_path / "adaptive.jsonl"
    baseline.write_text("")
    adaptive.write_text("")
    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "nesting.report",
            "--manifest",
            str(manifest),
            "--data",
            str(tmp_path),
            "--baseline",
            str(baseline),
            "--adaptive",
            str(adaptive),
        ],
        capture_output=True,
        text=True,
    )
    assert run.returncode != 0
