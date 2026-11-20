"""Invoice extraction eval: runs the real extractor on labelled samples (real LLM calls).

Run from backend/:  uv run pytest evals/extraction/invoice -v
"""

import json
from pathlib import Path

import pytest
from pydantic_ai import BinaryContent

from app.pipeline.extraction.extractor import InvoiceExtractor
from app.pipeline.extraction.schemas import ExtractedInvoice

EVAL_DIR = Path(__file__).parent
GOLDEN_FILE = EVAL_DIR / "golden.json"
SAMPLES_DIR = EVAL_DIR / "samples"


def load_cases() -> list[tuple[str, dict]]:
    """Read golden.json (a list of {file, expected}) into (file, expected) pairs."""
    cases = []
    for case in json.loads(GOLDEN_FILE.read_text()):
        cases.append((case["file"], case["expected"]))
    return cases


@pytest.fixture(scope="module")
def extractor() -> InvoiceExtractor:
    """The real extractor, built once and shared by every case."""
    return InvoiceExtractor()


@pytest.mark.parametrize(("file", "expected"), load_cases())
def test_invoice_extraction(
    extractor: InvoiceExtractor, file: str, expected: dict
) -> None:
    document = BinaryContent.from_path(SAMPLES_DIR / file)
    predicted = extractor.extract(document)

    # Parse expected into the same types (date, Decimal) so values compare correctly.
    expected_invoice = ExtractedInvoice.model_validate(expected)

    mismatches = []
    for field in ExtractedInvoice.model_fields:
        want = getattr(expected_invoice, field)
        got = getattr(predicted, field)
        if field == "unreadable_fields":
            want, got = sorted(want), sorted(got)
        if want != got:
            mismatches.append(f"{field}: expected: {want}, got: {got}")

    assert not mismatches, f"file: {file} | " + " | ".join(mismatches)
