from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from reward_rules import score_answer


def read_jsonl(path: str) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate SFT/DPO outputs with rule-based reward shaping.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--weights", required=True)
    parser.add_argument("--output", required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    weights = json.loads(Path(args.weights).read_text(encoding="utf-8"))
    records = read_jsonl(args.input)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    for record in records:
        keywords = record.get("reference_keywords", [])
        sft = score_answer(record["sft_answer"], keywords, weights)
        dpo = score_answer(record["dpo_answer"], keywords, weights)
        rows.append(
            {
                "prompt": record["prompt"],
                "sft_score": sft["score"],
                "dpo_score": dpo["score"],
                "winner": "dpo" if dpo["score"] >= sft["score"] else "sft",
                "score_delta": round(dpo["score"] - sft["score"], 4),
                "sft_answer": record["sft_answer"],
                "dpo_answer": record["dpo_answer"],
            }
        )

    with output.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    dpo_wins = sum(1 for row in rows if row["winner"] == "dpo")
    print(f"Saved preference evaluation to {output}")
    print(f"DPO win rate: {dpo_wins}/{len(rows)}")


if __name__ == "__main__":
    main()
