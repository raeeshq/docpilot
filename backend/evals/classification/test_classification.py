"""Classification eval: runs the real classifier on labelled samples (real LLM calls).

Run from backend/:  uv run pytest evals/classification -v
"""

import json
from pathlib import Path

import pytest
from pydantic_ai import BinaryContent

from app.pipeline.classification.classifier import DocumentClassifier

EVAL_DIR = Path(__file__).parent
GOLDEN_FILE = EVAL_DIR / "golden.json"
SAMPLES_DIR = EVAL_DIR / "samples"


def load_cases() -> list[tuple[str, str]]:
    """Read golden.json (a list of {file, expected}) into (file, expected) pairs."""
    cases = []
    for case in json.loads(GOLDEN_FILE.read_text()):
        cases.append((case["file"], case["expected"]))
    return cases


@pytest.fixture(scope="module")
def classifier() -> DocumentClassifier:
    """The real classifier, built once and shared by every case."""
    return DocumentClassifier()


@pytest.mark.parametrize(("file", "expected"), load_cases())
def test_classification(
    classifier: DocumentClassifier, file: str, expected: str
) -> None:
    document = BinaryContent.from_path(SAMPLES_DIR / file)
    predicted = classifier.classify(document)
    assert predicted == expected, (
        f"file: {file} | expected: {expected} | got: {predicted}"
    )
