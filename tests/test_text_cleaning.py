import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from text_cleaning import chunk_text, clean_text, deduplicate


def test_clean_text_normalizes_space_and_control_chars():
    assert clean_text("a\n\nb\x00 c") == "a b c"


def test_deduplicate_keeps_unique_cleaned_text():
    records = [{"text": "hello"}, {"text": " hello "}, {"text": "world"}]
    assert len(deduplicate(records)) == 2


def test_chunk_text_respects_min_length():
    assert chunk_text("短", max_chars=10, min_chars=5) == []
