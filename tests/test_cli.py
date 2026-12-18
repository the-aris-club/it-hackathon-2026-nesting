import json
import os
import signal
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


def test_optimize_finds_more_sets(tmp_path):
    problem = {"L": 5, "W": 2, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    path = tmp_path / "case.json"
    path.write_text(json.dumps(problem))
    binary = tmp_path / "fixture_solver"
    binary.write_text(
        "#!/usr/bin/env python3\nimport json, sys\n"
        'items = [{"id":0,"x":1,"y":1,"angle":0,"mirror":False},'
        '{"id":0,"x":4,"y":1,"angle":0,"mirror":False}]\n'
        'json.dump({"bins":[{"id":0,"copies":1,"items":items}]},'
        'open(sys.argv[sys.argv.index("--certificate")+1],"w"))\n'
    )
    binary.chmod(0o755)
    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "nesting",
            "optimize",
            str(path),
            "--binary",
            str(binary),
            "--seconds",
            "3",
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=5,
    )
    result = validate(problem, json.loads(run.stdout))
    assert result.valid
    assert result.sets == 2


def test_optimize_saves_before_timeout(tmp_path):
    problem = {"L": 5, "W": 2, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    path = tmp_path / "case.json"
    path.write_text(json.dumps(problem))
    binary = tmp_path / "slow_solver"
    binary.write_text("#!/usr/bin/env python3\nimport time\ntime.sleep(10)\n")
    binary.chmod(0o755)
    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "nesting",
            "optimize",
            str(path),
            "--binary",
            str(binary),
            "--seconds",
            "1.5",
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=3,
    )
    result = validate(problem, json.loads(run.stdout))
    assert result.valid
    assert result.sets == 1


def test_optimize_rejects_missing_binary(tmp_path):
    problem = {"L": 5, "W": 2, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    path = tmp_path / "case.json"
    path.write_text(json.dumps(problem))
    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "nesting",
            "optimize",
            str(path),
            "--binary",
            str(tmp_path / "missing"),
        ],
        capture_output=True,
        text=True,
    )
    assert run.returncode != 0


def test_evaluate_writes_each_record(tmp_path):
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    (tmp_path / "case.json").write_text(json.dumps(problem))
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"development": ["case.json"], "held_out": []}))
    output = tmp_path / "records.jsonl"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "nesting.evaluate",
            "--manifest",
            str(manifest),
            "--data",
            str(tmp_path),
            "--split",
            "development",
            "--output",
            str(output),
            "--limit",
            "2",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    records = [json.loads(line) for line in output.read_text().splitlines()]
    assert len(records) == 1
    assert records[0]["valid"] is True
    assert records[0]["split"] == "development"


def test_early_checkpoint_for_many_pieces(tmp_path):
    problem = {
        "L": 6000,
        "W": 1500,
        "pieces": [{"id": "a", "quantity": 1, "radius": 1}],
    }
    path = tmp_path / "case.json"
    path.write_text(json.dumps(problem))
    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "nesting",
            "optimize",
            str(path),
            "--binary",
            "/usr/bin/true",
            "--seconds",
            "2",
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=4,
    )
    result = validate(problem, json.loads(run.stdout))
    assert result.valid
    assert result.sets >= 1


def test_batch_timeout_kills_solver(tmp_path):
    problem = {"L": 5, "W": 2, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    path = tmp_path / "case.json"
    path.write_text(json.dumps(problem))
    marker = tmp_path / "pid.json"
    binary = tmp_path / "stopped_solver"
    binary.write_text(
        "#!/usr/bin/env python3\nimport os, signal, json\n"
        f"json.dump([os.getpid(),os.getpgrp()],open({str(marker)!r},'w'))\n"
        "os.killpg(os.getpgrp(),signal.SIGSTOP)\n"
    )
    binary.chmod(0o755)
    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "nesting.batch",
            "--limit",
            "2",
            "--engine",
            "adaptive",
            "--binary",
            str(binary),
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=5,
    )
    assert json.loads(run.stdout)[0]["timed_out"] is True
    assert marker.exists()
    pid, group = json.loads(marker.read_text())
    status = subprocess.run(
        ["ps", "-o", "stat=", "-p", str(pid)],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        assert not status.stdout.strip() or status.stdout.strip().startswith("Z")
    finally:
        if status.stdout.strip() and not status.stdout.strip().startswith("Z"):
            os.killpg(group, signal.SIGKILL)


def test_evaluate_scores_failed_case(tmp_path):
    problem = {"L": 10, "W": 10, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    (tmp_path / "case.json").write_text(json.dumps(problem))
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"development": ["case.json"], "held_out": []}))
    output = tmp_path / "records.jsonl"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "nesting.evaluate",
            "--manifest",
            str(manifest),
            "--data",
            str(tmp_path),
            "--split",
            "development",
            "--output",
            str(output),
            "--limit",
            "2",
            "--engine",
            "packing",
            "--binary",
            "/usr/bin/false",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    record = json.loads(output.read_text())
    assert not record["valid"]
    assert record["sets"] == 0
    assert record["waste"] == 100


def test_deadline_caps_single_run(tmp_path):
    problem = {"L": 5, "W": 2, "pieces": [{"id": "a", "quantity": 1, "radius": 1}]}
    path = tmp_path / "case.json"
    path.write_text(json.dumps(problem))
    binary = tmp_path / "slow_solver"
    binary.write_text("#!/usr/bin/env python3\nimport time\ntime.sleep(10)\n")
    binary.chmod(0o755)
    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "nesting",
            "optimize",
            str(path),
            "--binary",
            str(binary),
            "--seconds",
            "30",
            "--deadline",
            "2",
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=8,
    )
    result = validate(problem, json.loads(run.stdout))
    assert result.valid
    assert result.sets == 1
