from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def read_jsonl(path: str) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def score_trajectory(record: dict, weights: dict) -> dict:
    steps = record.get("steps", [])
    max_steps = max(1, int(record.get("max_steps", len(steps) or 1)))
    success = 1.0 if record.get("success") else 0.0
    efficiency = max(0.0, 1.0 - max(0, len(steps) - max_steps) / max_steps)
    recovery = 1.0 if record.get("recovered_from_error") or record.get("success") else 0.2
    final_answer = record.get("final_answer", "")
    final_quality = 1.0 if len(final_answer) >= 20 and ("选择" in final_answer or "保留" in final_answer or "轨迹" in final_answer) else 0.4
    total = (
        success * weights.get("trajectory_success", 0.0)
        + efficiency * weights.get("trajectory_efficiency", 0.0)
        + recovery * weights.get("trajectory_recovery", 0.0)
        + final_quality * weights.get("trajectory_final_answer", 0.0)
    )
    return {
        "task_id": record.get("task_id", ""),
        "success": success,
        "step_count": len(steps),
        "efficiency": round(efficiency, 4),
        "recovery": recovery,
        "final_quality": final_quality,
        "trajectory_score": round(total, 4),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate agent trajectories with rule rewards.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--weights", required=True)
    parser.add_argument("--output", required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    weights = json.loads(Path(args.weights).read_text(encoding="utf-8"))
    rows = [score_trajectory(record, weights) for record in read_jsonl(args.input)]
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved trajectory evaluation to {output}")


if __name__ == "__main__":
    main()
