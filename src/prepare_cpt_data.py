from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from text_cleaning import chunk_text, deduplicate


def read_jsonl(path: str) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path: str, records: list[dict]) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare cleaned and chunked CPT corpus.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    raw_records = deduplicate(read_jsonl(args.input))
    output_records: list[dict] = []

    for record in raw_records:
        source = record.get("source", "unknown")
        weight = config.get("source_weights", {}).get(source, 1.0)
        for idx, chunk in enumerate(chunk_text(record["text"], config["max_chars"], config["min_chars"])):
            output_records.append(
                {
                    "text": chunk,
                    "source": source,
                    "source_weight": weight,
                    "chunk_id": f"{source}_{idx}",
                    "char_count": len(chunk),
                }
            )

    write_jsonl(args.output, output_records)
    counts = Counter(record["source"] for record in output_records)
    print(f"Saved {len(output_records)} CPT chunks to {args.output}")
    print("Source distribution:", dict(counts))


if __name__ == "__main__":
    main()
