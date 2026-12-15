"""
Loads FinanceBench's questions and PDFs.

Every file comes from one fixed FinanceBench commit, the pin. The first download of
a file saves it in data/ and records its sha256 fingerprint in the lock file. After
that the file is read from data/ and checked against its fingerprint, and a file that
doesn't match stops the loader, so changed data never slips in. data/ is git-ignored
because FinanceBench's licence doesn't allow committing its files.

FinanceBench counts pages from 0. This module turns them into Pages counted from 1,
and it is the only place that does.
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
DATA = ROOT / "data" / "financebench"  # downloaded files (git-ignored)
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


def questions() -> list[Question]:
    """Returns every FinanceBench question."""
    lines = _fetch(QUESTIONS).read_text().splitlines()  # one question per line
    return [_question(json.loads(line)) for line in lines]


def pdf(filing_id: str) -> Path:
    """Returns the path of a Filing's PDF, downloading it the first time."""
    return _fetch(f"pdfs/{filing_id}.pdf")


def _question(raw: dict) -> Question:
    """Turns one line of FinanceBench's question file into a Question."""
    # FinanceBench counts pages from 0, a Page counts from 1: the only place this changes.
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
    """
    Returns the local copy of a FinanceBench file, checked against the lock.

    path  the file's path in FinanceBench's repo, like "pdfs/3M_2018_10K.pdf"
    """
    lock = json.loads(LOCK.read_text())
    local_file = DATA / path

    # 1. Download the file from the pinned commit if it isn't in data/ yet.
    if not local_file.exists():
        url = f"{REPO_URL}/{lock['commit']}/{quote(path)}"
        with urlopen(url, timeout=60) as response:  # give up after 60 s of silence
            content = response.read()
        # The lock trusts the first download, so check that a PDF really is one.
        if path.endswith(".pdf") and not content.startswith(b"%PDF-"):
            raise ValueError(f"{url} did not return a PDF")
        # Write to a .part file and rename it, so a cut download leaves no broken file.
        local_file.parent.mkdir(parents=True, exist_ok=True)
        part_file = local_file.with_name(local_file.name + ".part")
        part_file.write_bytes(content)
        part_file.replace(local_file)

    # 2. Compute the file's fingerprint.
    with local_file.open("rb") as f:
        fingerprint = hashlib.file_digest(f, "sha256").hexdigest()

    # 3. Compare it with the lock: record it the first time, stop on a mismatch.
    expected = lock["files"].get(path)
    if expected is None:
        lock["files"][path] = fingerprint
        # Sorted keys keep the lock in the same order every time it's written.
        LOCK.write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n")
    elif fingerprint != expected:
        message = f"{local_file} does not match {LOCK.name}: delete it and rerun"
        raise ValueError(message)
    return local_file
