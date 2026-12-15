"""
Tests for the FinanceBench loader (src/filings_agent/financebench.py).

The loader downloads FinanceBench files, keeps them in a cache folder, and checks
each file against its fingerprint in the lock file. These tests never use the
internet: each one writes a small made-up file into a temporary folder and points
the loader there.

What we check:
1. Page numbers come out counted from 1, not from 0.
2. A cached file that matches the lock is simply read from disk.
3. A cached file that doesn't match the lock stops the loader with an error.
"""

import hashlib
import json

import pytest

from filings_agent import financebench

FILING = "ACME_2022_10K"  # a made-up Filing name
PDF_PATH = f"pdfs/{FILING}.pdf"  # where the loader looks for its PDF

# A made-up question in FinanceBench's format (real data can't be committed).
# FinanceBench counts pages from 0, so its page 0 is the PDF's first page.
RAW_QUESTION = {
    "financebench_id": "financebench_id_00001",
    "question_type": "metrics-generated",
    "question": "What was Acme's FY2022 revenue?",
    "answer": "$1.0 billion",
    "justification": "",
    "doc_name": FILING,
    "evidence": [{"evidence_page_num": 0}, {"evidence_page_num": 41}],
}


def fake_cache(tmp_path, monkeypatch, path, content, lock_content=None):
    """
    Sets up a fake cache and lock in tmp_path, and points the loader at them.

    content       what the cached file holds
    lock_content  what the lock thinks the file holds (default: content, so they match)
    """
    # 1. Save the file in the cache, so the loader finds it and never downloads it.
    cached_file = tmp_path / path
    cached_file.parent.mkdir(parents=True, exist_ok=True)
    cached_file.write_bytes(content)
    # 2. Write a lock with the file's fingerprint (sha256). The commit is a dummy.
    if lock_content is None:
        lock_content = content
    fingerprint = hashlib.sha256(lock_content).hexdigest()
    lock = tmp_path / "financebench.lock"
    lock.write_text(json.dumps({"commit": "dummy", "files": {path: fingerprint}}))
    # 3. Point the loader at our fake lock and cache instead of the real ones.
    monkeypatch.setattr(financebench, "LOCK", lock)
    monkeypatch.setattr(financebench, "DATA", tmp_path)


def test_pages_start_at_1(tmp_path, monkeypatch):  # AC-6, page basis
    # Setup: a question file holding our one made-up question.
    question_file = json.dumps(RAW_QUESTION).encode() + b"\n"
    fake_cache(tmp_path, monkeypatch, financebench.QUESTIONS, question_file)
    # Run: load the questions.
    questions = financebench.questions()
    # Check: FinanceBench's pages 0 and 41 become our Pages 1 and 42.
    assert len(questions) == 1
    question = questions[0]
    assert question.evidence_pages == (1, 42)
    assert question.gold_filing == FILING


def test_cached_file_is_used(tmp_path, monkeypatch):
    # Setup: the cached PDF matches its fingerprint in the lock.
    fake_cache(tmp_path, monkeypatch, PDF_PATH, b"%PDF- made-up content")
    # Run and check: the loader returns the cached file without downloading anything.
    assert financebench.pdf(FILING).read_bytes() == b"%PDF- made-up content"


def test_changed_file_fails(tmp_path, monkeypatch):
    # Setup: the lock expects "original", but the cached PDF says "changed".
    original = b"%PDF- original"
    changed = b"%PDF- changed"
    fake_cache(tmp_path, monkeypatch, PDF_PATH, changed, lock_content=original)
    # Run and check: the loader stops with an error that names the file.
    with pytest.raises(ValueError, match=FILING):
        financebench.pdf(FILING)
