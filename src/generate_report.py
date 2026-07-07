from __future__ import annotations

import argparse
import csv
from pathlib import Path


def read_csv(path: str) -> list[dict]:
    with open(path, "r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a markdown experiment report.")
    parser.add_argument("--preference", required=True)
    parser.add_argument("--trajectory", required=True)
    parser.add_argument("--output", required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    preference = read_csv(args.preference)
    trajectory = read_csv(args.trajectory)
    dpo_wins = sum(1 for row in preference if row["winner"] == "dpo")
    avg_traj = sum(float(row["trajectory_score"]) for row in trajectory) / len(trajectory)

    report = [
        "# LLM 后训练数据与 Reward 评测报告",
        "",
        "## Preference Evaluation",
        f"- 样本数：{len(preference)}",
        f"- DPO 胜出：{dpo_wins}/{len(preference)}",
        "",
        "## Agent Trajectory Evaluation",
        f"- 轨迹数：{len(trajectory)}",
        f"- 平均轨迹分：{avg_traj:.4f}",
        "",
        "## 结论",
        "- 规则 reward 可以帮助快速筛查回答完整性、格式遵循和安全边界。",
        "- trajectory 评分可以用于多步任务样本筛选，后续可扩展为 verifier 或 reward model。",
    ]
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(report), encoding="utf-8")
    print(f"Saved report to {output}")


if __name__ == "__main__":
    main()
