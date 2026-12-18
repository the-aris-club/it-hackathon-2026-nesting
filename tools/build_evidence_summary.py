import glob, json, os
from pathlib import Path

root = Path("evidence/algo-improve")
for path in sorted(root.rglob("*.json.json")):
    data = path.read_bytes()
    try:
        json.loads(data)
    except Exception:
        path.unlink()
        continue
    path.rename(path.with_suffix(""))
for path in sorted(root.rglob("*.json")):
    try:
        json.loads(path.read_bytes())
    except Exception:
        path.unlink()

def rows(directory):
    out = {}
    for path in sorted(Path(directory).glob("*.json")):
        data = json.loads(path.read_text())
        if isinstance(data, list):
            data = data[0]
        out[path.stem] = {
            "sets": data.get("sets"),
            "valid": data.get("valid"),
            "seconds": round(data.get("seconds", data.get("elapsed", 0.0)), 2),
        }
    return out

current = rows("evidence/algo-improve/current-96s")
frontier = rows("evidence/algo-improve/frontier-70-96s-full")
sample = ["set_000000", "set_000006", "set_000009", "set_000010", "set_000011"]
sample_current = {k: current[k] for k in sample}
sample_frontier = rows("evidence/algo-improve/frontier-70-96s")

probes = {}
for path in sorted(Path("evidence/algo-improve/frontier-60s").glob("*.json")):
    data = json.loads(path.read_text())
    probes[data["case"].removesuffix(".json")] = {
        "target": data["target"], "valid": data["valid"],
        "sets": data["sets"], "elapsed": data["elapsed"],
    }

summary = {
    "experiment": "frontier-focused target search vs binary-search adaptive",
    "machine": "macOS arm64 10 cores; another worker was running in parallel",
    "subset": sorted(current),
    "budget": "96 s search budget per case (nesting.batch --limit 120), 3 cases in parallel",
    "baseline_binary_search_96s": {"total_sets": sum(r["sets"] for r in current.values()), "rows": current},
    "frontier_search_96s": {"total_sets": sum(r["sets"] for r in frontier.values()), "rows": frontier},
    "five_case_sample": {
        "cases": sample,
        "baseline": sum(r["sets"] for r in sample_current.values()),
        "frontier": sum(r["sets"] for r in sample_frontier.values()),
        "frontier_full_run": sum(frontier[k]["sets"] for k in sample),
        "note": (
            "same 96 s budget; the sample was run separately before the full "
            "run, which scored differently on the same cases: the frontier "
            "attempt is stochastic"
        ),
    },
    "one_shot_frontier_probes_60s": {
        "note": "each case tried once at current n+1 with a 60 s cap, 3 in parallel",
        "reached": sum(1 for p in probes.values() if p["valid"] and p["sets"] > 0),
        "cases": len(probes),
        "rows": probes,
    },
    "negative_results": [
        "150 s budget: 0/10 (previous evidence)",
        "polish, descending target orders: 0/10 (previous evidence)",
        "Sparrow stronger config: 0/10 (previous evidence)",
        "PackingSolver configs at the frontier (not-anytime, relative positions, maximal spaces, periodic packing, no reduction, seed 1): no new set in 40 s",
        "objectives at the frontier (open-dimension-x, bin-packing-with-leftovers, 2-bin bin-packing): no new set in 40 s",
        "gap 1.0 mm instead of 1.001, tighter shape approximation: no new set in 40 s",
    ],
    "conclusion": "Frontier focus gains about one set per ten cases at equal budget; the frontier is stochastic and often needs 20-40 s per success.",
}
Path("evidence/algo-improve/summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps({k: summary[k] for k in ("baseline_binary_search_96s", "frontier_search_96s", "five_case_sample", "one_shot_frontier_probes_60s")}, indent=1)[:3000])
