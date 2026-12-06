"""Evaluate a frozen manifest and save each result immediately as JSONL."""

import argparse
import json
from pathlib import Path

from nesting.batch import run_case


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--data", required=True)
    parser.add_argument("--split", choices=("development", "held_out"), required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument(
        "--engine", choices=("baseline", "packing", "adaptive"), default="baseline"
    )
    parser.add_argument("--binary")
    parser.add_argument("--sets", type=int, default=1)
    parser.add_argument("--limit", type=float, default=120.0)
    parser.add_argument("--revision", default="unrecorded")
    args = parser.parse_args()
    if args.engine in ("packing", "adaptive") and not args.binary:
        parser.error("packing and adaptive require --binary")
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    names = manifest[args.split]
    if not isinstance(names, list) or len(set(names)) != len(names):
        raise ValueError("manifest names must be a unique list")
    if any(not isinstance(name, str) or Path(name).name != name for name in names):
        raise ValueError("invalid case name in manifest")
    data_dir = Path(args.data)
    if any(not (data_dir / name).is_file() for name in names):
        raise ValueError("a manifest input is missing")
    with Path(args.output).open("x", encoding="utf-8") as output:
        for name in names:
            input_path = data_dir / name
            result = run_case(
                str(input_path), args.limit, args.engine, args.binary, args.sets
            )
            if not result["valid"]:
                problem = json.loads(input_path.read_text(encoding="utf-8"))
                result.update(
                    {
                        "sets": 0,
                        "waste": problem["L"] * problem["W"],
                        "utilization": 0.0,
                    }
                )
            result.update(
                {
                    "split": args.split,
                    "engine": args.engine,
                    "limit": args.limit,
                    "revision": args.revision,
                    "dataset_commit": manifest.get("source_commit"),
                }
            )
            output.write(json.dumps(result, allow_nan=False) + "\n")
            output.flush()


if __name__ == "__main__":
    main()
