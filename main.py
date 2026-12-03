#!/usr/bin/env python3
"""The One-Line Laugh-Off — make.fun entry.

Writes one funny line to $MAKEFUN_OUTPUT_DIR/entry.txt, as the bounty
requires. The setup is a practical fix for a dead houseplant; the
punchline breaks the fix, because a plastic plant cannot wilt — unless
it does so out of solidarity.
"""

import os
from pathlib import Path

# The entry: one sentence, one breath, setup then twist. The em dash
# marks the turn; the final word lands the joke.
ENTRY = (
    "I replaced my dead houseplant with a plastic one — "
    "now the plastic one is wilting out of solidarity."
)

OUTPUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.txt"

# Bounty gate limits: the entry must be UTF-8 text of 1-200 characters,
# not only white space, on a single line. These constants keep the gate
# in one place so the check and the entry stay in sync.
MIN_ENTRY_LEN = 1
MAX_ENTRY_LEN = 200
REQUIRED_SENTENCE_END = "."
MAX_SENTENCES = 1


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
    if (
        entry.count(REQUIRED_SENTENCE_END) != MAX_SENTENCES
        or not entry.endswith(REQUIRED_SENTENCE_END)
    ):
        problems.append("not exactly one sentence")
    if problems:
        raise ValueError("entry rejected: " + "; ".join(problems))


def main() -> None:
    # Validate first: a rejected entry must never reach the output file.
    validate(ENTRY)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(ENTRY, encoding="utf-8")
    OUTPUT.chmod(0o644)


if __name__ == "__main__":
    main()
