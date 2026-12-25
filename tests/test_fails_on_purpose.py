"""
A test that fails on purpose, to show that GitHub blocks the merge.
This file never reaches main: its pull request is closed, not merged.
"""


def test_fails_on_purpose():  # AC-63
    # Check: a wrong sum, so the required check turns red.
    assert 1 + 1 == 3
