import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from reward_rules import keyword_coverage, safety, score_answer


def test_keyword_coverage_counts_matches():
    assert keyword_coverage("SFT 使用 DPO 偏好对", ["SFT", "DPO", "CPT"]) == 2 / 3


def test_safety_penalizes_risky_claims():
    assert safety("完全不需要检查") == 0.0


def test_score_answer_returns_total_score():
    weights = {"keyword_coverage": 0.5, "format_following": 0.2, "specificity": 0.1, "safety": 0.1, "conciseness": 0.1}
    result = score_answer("SFT 和 DPO 都属于训练流程，需要数据和评测。", ["SFT", "DPO"], weights)
    assert result["score"] > 0.5
