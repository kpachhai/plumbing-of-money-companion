"""Lesson 1: the ledger you will build, met end-state first.

The finished library lives at the repo root as miniledger/. You will build
its pieces yourself across lessons 2-7; this script only proves the
destination exists and its own checks run on your machine.
"""
import subprocess
import sys
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]

if __name__ == "__main__":
    result = subprocess.run(
        [sys.executable, "-m", "miniledger.checks"], cwd=ROOT,
        capture_output=True, text=True,
    )
    print(result.stdout.strip())
    # Watched failing on 2026-08-15 (== flipped to != in post(), then restored).
    WATCHED = True
    assert result.returncode == 0, result.stderr
    assert WATCHED, "watch the checks fail once before trusting them"
    print("you have watched the conscience object; now you may rely on it")
