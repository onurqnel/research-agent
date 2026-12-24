"""
Tests that the repo keeps FinanceBench's licence terms.
This repo is public, so a FinanceBench file in git would be published. The first
test asks git for its list of files and looks at each file's name and fingerprint.
The Records do quote FinanceBench, so the second test reads the notice beside them.
What we check:
1. No file in git, or about to be added to it, is a FinanceBench file.
2. The notice beside the Records names the licence and the FinanceBench paper.
3. The code is under MIT, and the README and the notice leave the Records out of it.
"""

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[1]  # the repo root
LOCK = ROOT / "corpus" / "financebench.lock"  # fingerprints of FinanceBench files
NOTICE = ROOT / "evals" / "records" / "NOTICE.md"  # the licence notice
LICENCE = ROOT / "LICENSE"  # the code's licence; GitHub looks for this spelling
README = ROOT / "README.md"


def test_no_financebench_file_in_git():  # AC-17
    # Setup: read the fingerprints of the FinanceBench files we know.
    lock = json.loads(LOCK.read_text())
    known_fingerprints = lock["files"].values()  # the lock maps path to fingerprint
    # Setup: ask git for its files, and for new files that could still be added.
    command = [
        "git",
        "ls-files",
        "--cached",  # files already in git
        "--others",  # new files, not in git yet
        "--exclude-standard",  # leaves out what .gitignore lists, such as data/
    ]
    # check_output runs the command and returns the text it prints, one path per line.
    output = subprocess.check_output(command, cwd=ROOT, text=True)
    paths = output.splitlines()
    # Run: collect the files that look like FinanceBench files.
    found = []
    for path in paths:
        file = ROOT / path
        if not file.exists():
            continue  # skip it: deleted here, but the deletion isn't committed yet
        file_name = file.name.lower()  # lower case, so .PDF counts as .pdf
        content = file.read_bytes()
        fingerprint = hashlib.sha256(content).hexdigest()
        is_pdf = file_name.endswith(".pdf")
        is_jsonl = file_name.endswith(".jsonl")
        is_dataset = is_jsonl and file_name.startswith("financebench")
        is_known = fingerprint in known_fingerprints  # catches a renamed file
        if is_pdf or is_dataset or is_known:
            found.append(path)
    # Check: there are none. If there are, the message names them.
    message = f"Keep FinanceBench files in data/, not in git: {found}"
    assert found == [], message


def test_notice_names_licence_and_paper():  # AC-17
    # Setup and run: read the notice.
    notice = NOTICE.read_text()
    # Check: it names the licence, as FinanceBench's Hugging Face page gives it.
    assert "CC BY-NC 4.0" in notice
    # Check: it cites the paper by its title, as arXiv gives it.
    assert "FinanceBench: A New Benchmark for Financial Question Answering" in notice


def test_mit_leaves_out_the_records():  # AC-17
    # Setup and run: read the three files that speak about the licence.
    licence = LICENCE.read_text()
    readme = README.read_text()
    notice = NOTICE.read_text()
    # Check: the code is under MIT.
    assert licence.startswith("MIT License")
    # Check: the README and the notice both say that MIT stops at this folder.
    assert "It doesn't cover [`evals/records/`]" in readme
    assert "MIT licence doesn't cover this folder" in notice
