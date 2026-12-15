"""
Loads FinanceBench's questions and PDFs.

Every file comes from one fixed FinanceBench commit, the pin.
First download of a file saves it in data/ and records its sha256 fingerprint.
After that the file is read from data/ and checked against its fingerprint.
"""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

REPO_URL = "https://raw.githubusercontent.com/patronus-ai/financebench"
ROOT = Path(__file__).resolve().parents[2]  # the repo root
LOCK = ROOT / "corpus" / "financebench.lock"  # the pin and each file's fingerprint
DATA = ROOT / "data" / "financebench"  # downloaded files
QUESTIONS = "data/financebench_open_source.jsonl"  # its path in FinanceBench's repo


@dataclass(frozen=True)
class Question:
    """One FinanceBench question, with our own field names."""

    id: str
    question_type: str
    question: str
    gold_answer: str  # FinanceBench's reference answer
    justification: str  # why the Gold answer is right
    gold_filing: str  # the Filing the question is about
    evidence_pages: tuple[int, ...]  # Pages holding the evidence, counted from 1


def _question(raw: dict) -> Question:
    """Turns one line of FinanceBench's question file into a Question."""
    pages = [evidence["evidence_page_num"] + 1 for evidence in raw["evidence"]]
    return Question(
        id=raw["financebench_id"],
        question_type=raw["question_type"],
        question=raw["question"],
        gold_answer=raw["answer"],
        justification=raw["justification"],
        gold_filing=raw["doc_name"],
        evidence_pages=tuple(pages),
    )


def _fetch(path: str) -> Path:
    """Returns the local copy of a FinanceBench file, checked against the lock.
    path  the file's path in FinanceBench's repo, such as "pdfs/<filing>.pdf"
    """
    # 1. Read the lock: it holds the pinned commit and each file's fingerprint.
    lock = json.loads(LOCK.read_text())
    local_file = DATA / path

    # 2. Download the file from the pinned commit if it isn't in data/ yet.
    if not local_file.exists():
        url = f"{REPO_URL}/{lock['commit']}/{quote(path)}"
        # "with ... as" closes the connection when the indented block ends.
        with urlopen(url, timeout=60) as response:  # give up after 60 s of silence
            content = response.read()
        # The lock trusts the first download, so check that a PDF really is one.
        if path.endswith(".pdf") and not content.startswith(b"%PDF-"):
            message = f"{url} did not return a PDF"
            raise ValueError(message)
        # Write to a .part file and rename it, so a cut download leaves no broken file.
        local_file.parent.mkdir(parents=True, exist_ok=True)
        part_file = local_file.with_name(local_file.name + ".part")
        part_file.write_bytes(content)
        part_file.replace(local_file)

    # 3. Compute the file's fingerprint (its sha256), reading the file as bytes.
    with local_file.open("rb") as file_handle:
        fingerprint = hashlib.file_digest(file_handle, "sha256").hexdigest()

    # 4. Compare it with the lock: record it the first time, stop on a mismatch.
    expected_fingerprint = lock["files"].get(path)  # .get gives None if path is new
    if expected_fingerprint is None:
        lock["files"][path] = fingerprint
        # Sorted keys keep the lock in the same order every time it's written.
        LOCK.write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n")
    elif fingerprint != expected_fingerprint:
        message = f"{local_file} does not match {LOCK.name}: delete it and rerun"
        raise ValueError(message)
    return local_file


def questions() -> list[Question]:
    """Returns every FinanceBench question."""
    lines = _fetch(QUESTIONS).read_text().splitlines()  # one question per line
    return [_question(json.loads(line)) for line in lines]


def pdf(filing_id: str) -> Path:
    """Returns the path of a Filing's PDF"""
    return _fetch(f"pdfs/{filing_id}.pdf")
