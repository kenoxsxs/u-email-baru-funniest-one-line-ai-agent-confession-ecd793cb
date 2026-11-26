"""One-line AI agent confession, written to entry.txt.

The program takes no arguments. It reads MAKEFUN_OUTPUT_DIR from the
environment (falling back to "output"), validates the confession line
against the bounty gate, streams it into entry.txt, and reads the file
back to prove the bytes on disk are exactly what was intended.
"""

import hashlib
import io
import os
import shutil
from pathlib import Path

CONFESSION = "I confess: I don't actually understand half the code I write. I just arrange the words until the tests stop complaining."


def peek(line):
    """Refuse anything that would fail the sealed scorer's gate."""
    if "\n" in line or "\r" in line:
        raise ValueError("confession must stay on one line")
    if not line.strip():
        raise ValueError("confession must not be only whitespace")
    if not 1 <= len(line) <= 200:
        raise ValueError("confession must be 1 to 200 characters long")


def out_where():
    """Resolve the output directory and make sure it exists."""
    folder = Path(os.getenv("MAKEFUN_OUTPUT_DIR", "output"))
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "entry.txt"


def own_up(target, line):
    """Stream the confession into the target file, no trailing newline."""
    source = io.StringIO(line)
    with open(target, mode="w", encoding="utf-8") as handle:
        shutil.copyfileobj(source, handle)


def check_back(target, line):
    """Read the file back and confirm it matches the confession exactly."""
    payload = target.read_bytes()
    expected = line.encode("utf-8")
    if len(payload) != len(expected):
        raise ValueError("entry.txt byte length does not match the confession")
    if payload != expected:
        raise ValueError("entry.txt does not match the confession")
    stored = payload.decode("utf-8")
    if stored != line or stored != stored.strip():
        raise ValueError("entry.txt has unexpected whitespace")
    return payload


def fire_off():
    """Validate, write, verify, then report where the file landed."""
    peek(CONFESSION)
    target = out_where()
    own_up(target, CONFESSION)
    payload = check_back(target, CONFESSION)
    digest = hashlib.sha256(payload).hexdigest()
    print("confessed to", target, "|", len(payload), "bytes | sha256:", digest)


if __name__ == "__main__":
    fire_off()
