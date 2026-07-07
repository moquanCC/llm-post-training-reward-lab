from __future__ import annotations

import re
from hashlib import sha1
from typing import Iterable


CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
SPACE = re.compile(r"\s+")


def clean_text(text: str) -> str:
    text = CONTROL_CHARS.sub("", text)
    text = SPACE.sub(" ", text)
    return text.strip()


def stable_hash(text: str) -> str:
    return sha1(text.encode("utf-8")).hexdigest()


def deduplicate(records: Iterable[dict], text_key: str = "text") -> list[dict]:
    seen: set[str] = set()
    output: list[dict] = []
    for record in records:
        cleaned = clean_text(str(record.get(text_key, "")))
        if not cleaned:
            continue
        key = stable_hash(cleaned)
        if key in seen:
            continue
        seen.add(key)
        copied = dict(record)
        copied[text_key] = cleaned
        output.append(copied)
    return output


def chunk_text(text: str, max_chars: int, min_chars: int) -> list[str]:
    text = clean_text(text)
    if len(text) <= max_chars:
        return [text] if len(text) >= min_chars else []

    chunks: list[str] = []
    current = ""
    for sentence in re.split(r"(?<=[。！？.!?])", text):
        sentence = sentence.strip()
        if not sentence:
            continue
        if len(current) + len(sentence) <= max_chars:
            current += sentence
        else:
            if len(current) >= min_chars:
                chunks.append(current)
            current = sentence
    if len(current) >= min_chars:
        chunks.append(current)
    return chunks
