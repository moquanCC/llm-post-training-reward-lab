from __future__ import annotations

import argparse
import json
from pathlib import Path


SYSTEM_PROMPT = "你是一个严谨的大语言模型后训练助手，回答需要准确、结构清晰、不过度承诺。"


def read_jsonl(path: str) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path: str, records: list[dict]) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def to_sft(record: dict) -> dict:
    return {
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": record["prompt"]},
            {"role": "assistant", "content": record["ideal_answer"]},
        ],
        "task_type": record.get("task_type", "unknown"),
    }


def to_dpo(record: dict) -> dict:
    return {
        "prompt": record["prompt"],
        "chosen": record["ideal_answer"],
        "rejected": record["bad_answer"],
        "task_type": record.get("task_type", "unknown"),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build SFT messages and DPO preference pairs.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--sft-output", required=True)
    parser.add_argument("--dpo-output", required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    records = read_jsonl(args.input)
    write_jsonl(args.sft_output, [to_sft(record) for record in records])
    write_jsonl(args.dpo_output, [to_dpo(record) for record in records])
    print(f"Saved {len(records)} SFT records to {args.sft_output}")
    print(f"Saved {len(records)} DPO records to {args.dpo_output}")


if __name__ == "__main__":
    main()
