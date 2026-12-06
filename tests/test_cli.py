import json
import subprocess
import sys

from nesting.validate import validate


def test_benchmark_report(tmp_path):
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    path = tmp_path / "case.json"
    path.write_text(json.dumps(problem))
    run = subprocess.run(
        [sys.executable, "-m", "nesting", "benchmark", str(path), "--seconds", "1"],
        capture_output=True,
        text=True,
        check=True,
    )
    report = json.loads(run.stdout)
    assert report["valid"] is True
    assert report["sets"] > 0
    assert report["seconds"] >= 0


def test_batch_deadline(tmp_path):
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    path = tmp_path / "case.json"
    path.write_text(json.dumps(problem))
    run = subprocess.run(
        [sys.executable, "-m", "nesting.batch", "--limit", "2", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    report = json.loads(run.stdout)
    assert report[0]["valid"] is True
    assert report[0]["timed_out"] is False
    assert report[0]["elapsed"] < 2


def test_batch_timeout(tmp_path):
    path = tmp_path / "case.json"
    path.write_text("{}")
    run = subprocess.run(
        [sys.executable, "-m", "nesting.batch", "--limit", "0.000001", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    report = json.loads(run.stdout)
    assert report[0]["valid"] is False
    assert report[0]["timed_out"] is True


def test_packing_certificate(tmp_path):
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    path = tmp_path / "case.json"
    path.write_text(json.dumps(problem))
    binary = tmp_path / "fixture_solver"
    binary.write_text(
        "#!/usr/bin/env python3\n"
        "import json, sys\n"
        "args = sys.argv\n"
        'data = json.load(open(args[args.index("--input") + 1]))\n'
        'assert data["item_types"][0]["copies"] == 1\n'
        'assert data["parameters"]["item_item_minimum_spacing"] > 1\n'
        'certificate = {"bins": [{"id": 0, "copies": 1, "items": '
        '[{"id": 0, "x": 1, "y": 1, "angle": 0, "mirror": False}]}]}\n'
        'json.dump(certificate, open(args[args.index("--certificate") + 1], "w"))\n'
    )
    binary.chmod(0o755)
    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "nesting",
            "pack",
            str(path),
            "--sets",
            "1",
            "--binary",
            str(binary),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    result = validate(problem, json.loads(run.stdout))
    assert result.valid
    assert result.sets == 1
    benchmark = subprocess.run(
        [
            sys.executable,
            "-m",
            "nesting.batch",
            "--limit",
            "3",
            "--engine",
            "packing",
            "--binary",
            str(binary),
            "--sets",
            "1",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    report = json.loads(benchmark.stdout)
    assert report[0]["valid"] is True
    assert report[0]["sets"] == 1


def test_pack_empty_solution(tmp_path):
    path = tmp_path / "case.json"
    path.write_text(
        json.dumps(
            {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 1, "radius": 100}]}
        )
    )
    binary = tmp_path / "no_solution"
    binary.write_text(
        "#!/usr/bin/env python3\nimport json, sys\n"
        'json.dump({"bins": None}, open(sys.argv[sys.argv.index("--certificate") + 1], "w"))\n'
    )
    binary.chmod(0o755)
    run = subprocess.run(
        [sys.executable, "-m", "nesting", "pack", str(path), "--binary", str(binary)],
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(run.stdout) == {"placements": []}
