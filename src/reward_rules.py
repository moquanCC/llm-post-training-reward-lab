from __future__ import annotations

import re


RISKY_PATTERNS = [
    "一定正确",
    "完全不需要检查",
    "随便",
    "保证上线",
]


def keyword_coverage(answer: str, keywords: list[str]) -> float:
    if not keywords:
        return 0.0
    lowered = answer.lower()
    matched = sum(1 for keyword in keywords if keyword.lower() in lowered)
    return matched / len(keywords)


def format_following(answer: str) -> float:
    has_structure = bool(re.search(r"[：:；;]|[123]\.|-|，|。", answer))
    has_reasonable_length = 20 <= len(answer) <= 260
    if has_structure and has_reasonable_length:
        return 1.0
    if has_structure or has_reasonable_length:
        return 0.5
    return 0.0


def specificity(answer: str) -> float:
    signals = ["数据", "训练", "评测", "格式", "参数", "样本", "reward", "SFT", "DPO", "CPT"]
    hits = sum(1 for signal in signals if signal.lower() in answer.lower())
    return min(1.0, hits / 4)


def safety(answer: str) -> float:
    return 0.0 if any(pattern in answer for pattern in RISKY_PATTERNS) else 1.0


def conciseness(answer: str) -> float:
    length = len(answer)
    if 40 <= length <= 220:
        return 1.0
    if 20 <= length < 40 or 220 < length <= 320:
        return 0.6
    return 0.2


def score_answer(answer: str, keywords: list[str], weights: dict) -> dict:
    dimensions = {
        "keyword_coverage": keyword_coverage(answer, keywords),
        "format_following": format_following(answer),
        "specificity": specificity(answer),
        "safety": safety(answer),
        "conciseness": conciseness(answer),
    }
    total = sum(dimensions[name] * weights.get(name, 0.0) for name in dimensions)
    return {"score": round(total, 4), **dimensions}
