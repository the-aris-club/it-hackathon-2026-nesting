"""Assemble the numeric evidence of the target-search experiments."""

import glob
import json
from pathlib import Path

ROOT = Path("evidence/algo-improve")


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


def total(table):
    return sum(row["sets"] for row in table.values())


# Previous 10-case round on the first subset.
current = rows(ROOT / "current-96s")
frontier = rows(ROOT / "frontier-70-96s-full")
sample = ["set_000000", "set_000006", "set_000009", "set_000010", "set_000011"]
probes = {}
for path in sorted((ROOT / "frontier-60s").glob("*.json")):
    data = json.loads(path.read_text())
    probes[data["case"].removesuffix(".json")] = {
        "target": data["target"],
        "valid": data["valid"],
        "sets": data["sets"],
        "elapsed": data["elapsed"],
    }

# 20-case evaluation of commit c7d7723 against its parent.
cases = (ROOT / "rounds" / "cases-20.txt").read_text().split()
r1_old = rows(ROOT / "rounds" / "r1-old")
r1_new = rows(ROOT / "rounds" / "r1-new")
r2_new = rows(ROOT / "rounds" / "r2-new")
r2_old = rows(ROOT / "rounds" / "r2-old")
wins, losses, ties = [], [], []
for case in cases:
    key = case.removesuffix(".json")
    delta = (r1_new[key]["sets"] + r2_new[key]["sets"]) - (
        r1_old[key]["sets"] + r2_old[key]["sets"]
    )
    if delta > 0:
        wins.append(key)
    elif delta < 0:
        losses.append(key)
    else:
        ties.append(key)

r3_new = rows(ROOT / "rounds" / "r3-110s-new")
r3_old = rows(ROOT / "rounds" / "r3-110s-old")

summary = {
    "experiment": "frontier-focused target search vs binary-search adaptive",
    "machine": "macOS arm64 10 cores; another worker was running in parallel",
    "budget": "96 s search budget per case (nesting.batch --limit 120), 3 cases in parallel",
    "evaluation_20_cases": {
        "cases": cases,
        "selection": "sorted(development split)[::40]",
        "rounds": [
            {
                "round": 1,
                "order": ["old", "new"],
                "old_total": total(r1_old),
                "new_total": total(r1_new),
                "old_rows": r1_old,
                "new_rows": r1_new,
            },
            {
                "round": 2,
                "order": ["new", "old"],
                "old_total": total(r2_old),
                "new_total": total(r2_new),
                "old_rows": r2_old,
                "new_rows": r2_new,
            },
        ],
        "average_old": (total(r1_old) + total(r2_old)) / 2,
        "average_new": (total(r1_new) + total(r2_new)) / 2,
        "new_wins": wins,
        "new_losses": losses,
        "ties": len(ties),
        "verdict": "not enough evidence: average delta 0 sets; the change was reverted",
    },
    "check_110s_six_cases": {
        "cases": sorted(r3_new),
        "at_96s": {
            "old": sum(r1_old[k]["sets"] for k in r3_old),
            "new": sum(r1_new[k]["sets"] for k in r3_new),
        },
        "at_110s": {"old": total(r3_old), "new": total(r3_new)},
        "note": (
            "both strategies gain from the extra time; the +3 of the frontier "
            "strategy is within run-to-run noise on 6 cases"
        ),
    },
    "previous_10_case_round": {
        "baseline_binary_search_96s": total(current),
        "frontier_search_96s": total(frontier),
        "five_case_sample": {
            "cases": sample,
            "baseline": sum(current[k]["sets"] for k in sample),
            "frontier": sum(rows(ROOT / "frontier-70-96s")[k]["sets"] for k in sample),
            "frontier_full_run": sum(frontier[k]["sets"] for k in sample),
        },
        "one_shot_frontier_probes_60s": {
            "reached": sum(1 for p in probes.values() if p["valid"] and p["sets"] > 0),
            "cases": len(probes),
            "rows": probes,
        },
    },
    "negative_results": [
        "150 s budget: 0/10 (previous evidence)",
        "polish, descending target orders: 0/10 (previous evidence)",
        "Sparrow stronger config: 0/10 (previous evidence)",
        "PackingSolver configs at the frontier (not-anytime, relative positions, maximal spaces, periodic packing, no reduction, seed 1): no new set in 40 s",
        "objectives at the frontier (open-dimension-x, bin-packing-with-leftovers, 2-bin bin-packing): no new set in 40 s",
        "gap 1.0 mm instead of 1.001, tighter shape approximation: no new set in 40 s",
    ],
}
(ROOT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps({
    "rounds": [[r["old_total"], r["new_total"]] for r in summary["evaluation_20_cases"]["rounds"]],
    "average": [summary["evaluation_20_cases"]["average_old"], summary["evaluation_20_cases"]["average_new"]],
    "wins": wins,
    "losses": losses,
    "check_110s": summary["check_110s_six_cases"]["at_96s"],
    "check_110s_total": summary["check_110s_six_cases"]["at_110s"],
}, indent=1))
