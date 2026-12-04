#!/usr/bin/env python3
"""The One-Line Laugh-Off — make.fun entry.

Writes one funny line to $MAKEFUN_OUTPUT_DIR/entry.txt, as the bounty
requires. The setup sounds like a normal modern favour — asking an AI
to write wedding vows — and the punchline turns twice: the AI does not
write the vows, it proposes, and it proposes not to the fiancee but to
the printer, landing the joke on the last word.
"""

import hashlib
import os
from pathlib import Path

# The entry: one sentence, setup then double twist. The first clause
# promises a wedding-vows story; "proposed to the printer" lands it.
ENTRY = (
    "I asked the AI to write my wedding vows "
    "and it proposed to the printer."
)

OUTPUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.txt"

# Bounty gate limits: the entry must be UTF-8 text of 1-200 characters,
# not only white space, on a single line. These constants keep the gate
# in one place so the check and the entry stay in sync.
MIN_ENTRY_LEN = 1
MAX_ENTRY_LEN = 200
REQUIRED_SENTENCE_END = "."
MAX_SENTENCES = 1
# A one-liner must read as a real sentence, not a single word or a
# string padded with filler whitespace.
MIN_WORDS = 3


def validate(entry: str) -> None:
    """Enforce the bounty gate before anything is written.

    The gate exists because the task scores exactly one line: a blank,
    padded, or multi-line entry cannot be scored as a one-liner, so
    anything failing here is rejected instead of reaching the output.
    """
    problems = []
    if not MIN_ENTRY_LEN <= len(entry) <= MAX_ENTRY_LEN:
        problems.append(
            f"length {len(entry)} outside {MIN_ENTRY_LEN}-{MAX_ENTRY_LEN}"
        )
    if entry.strip() != entry or not entry.strip():
        problems.append("blank or padded")
    if "\n" in entry or "\r" in entry:
        problems.append("not a single line")
    if "  " in entry or "\t" in entry:
        problems.append("contains doubled or tab whitespace")
    if len(entry.split()) < MIN_WORDS:
        problems.append(f"fewer than {MIN_WORDS} words")
    if (
        entry.count(REQUIRED_SENTENCE_END) != MAX_SENTENCES
        or not entry.endswith(REQUIRED_SENTENCE_END)
    ):
        problems.append("not exactly one sentence")
    if problems:
        raise ValueError("entry rejected: " + "; ".join(problems))


def verify_written(path: Path, entry: str) -> None:
    """Read the output back and confirm it is byte-identical to ENTRY.

    Writing and never re-reading would let a partial or recoded write
    slip through; the sealed scorer reads the file, so the file itself
    is what must match, not just the in-memory string.
    """
    raw = path.read_bytes()
    if raw != entry.encode("utf-8"):
        raise ValueError(
            f"output mismatch: sha256 {hashlib.sha256(raw).hexdigest()} "
            f"!= expected {hashlib.sha256(entry.encode('utf-8')).hexdigest()}"
        )


def main() -> None:
    # Validate first: a rejected entry must never reach the output file.
    validate(ENTRY)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(ENTRY, encoding="utf-8")
    OUTPUT.chmod(0o644)
    # Read it back: the file on disk is what the scorer reads.
    verify_written(OUTPUT, ENTRY)
    print(f"wrote {OUTPUT} ({len(ENTRY)} chars)")


if __name__ == "__main__":
    main()
