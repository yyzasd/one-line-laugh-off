#!/usr/bin/env python3
"""One-line laugh-off entry for make.fun.

This script emits a single joke to ``$MAKEFUN_OUTPUT_DIR/entry.txt``.

Why the line works: it opens on a perfectly ordinary 2026 errand —
handing the wedding-vows job to an AI — and then the verb "proposed"
misfires twice at once. The AI does not deliver the vows; it pops the
question itself, and the lucky recipient is not the bride or groom but
the office printer. The whole gag lives in that last word, which is
why the line has to be exactly one sentence: a second sentence would
give the punchline somewhere to hide.
"""

import hashlib
import os
from pathlib import Path

# The joke, kept as a single literal so the gate below and the file
# on disk can never drift apart. Seventy-one characters, one sentence.
JOKE = (
    "I asked the AI to write my wedding vows "
    "and it proposed to the printer."
)

# Where the sealed scorer looks for the entry. The bounty defines the
# directory through the environment; /output is only the fallback.
DESTINATION = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.txt"

# --- The gate -------------------------------------------------------
# The bounty scores exactly one line, so these bounds are the whole
# contract: short enough to be a one-liner, long enough to be a
# sentence, one line only, and clean whitespace. Anything outside
# them is refused before a file is ever created.
LOWER_LEN = 1
UPPER_LEN = 200
FLOOR_WORDS = 3
FULL_STOP = "."


def _length_ok(line: str) -> str | None:
    """Reject lines outside the 1-200 character window."""
    if not LOWER_LEN <= len(line) <= UPPER_LEN:
        return f"length {len(line)} outside {LOWER_LEN}-{UPPER_LEN}"
    return None


def _shape_ok(line: str) -> str | None:
    """Reject blanks, padding, line breaks, and messy whitespace."""
    if not line.strip():
        return "blank entry"
    if line.strip() != line:
        return "leading or trailing whitespace"
    if "\n" in line or "\r" in line:
        return "spans more than one line"
    if "  " in line or "\t" in line:
        return "doubled spaces or tabs"
    return None


def _sentence_ok(line: str) -> str | None:
    """Require at least three words and exactly one full stop, at the end."""
    if len(line.split()) < FLOOR_WORDS:
        return f"fewer than {FLOOR_WORDS} words"
    if line.count(FULL_STOP) != 1 or not line.endswith(FULL_STOP):
        return "must be exactly one sentence ending in a full stop"
    return None


def check_entry(line: str) -> list[str]:
    """Collect every gate violation; an empty list means the line passes."""
    checks = (_length_ok, _shape_ok, _sentence_ok)
    return [fault for fault in (check(line) for check in checks) if fault]


def check_written(path: Path, line: str) -> None:
    """Re-read the file and demand byte-for-byte equality with the joke.

    The scorer reads the file, not this process's memory, so a write
    that silently truncated or re-encoded the text would still look
    fine in memory. Comparing digests catches that before we report
    success.
    """
    written = path.read_bytes()
    want = line.encode("utf-8")
    if written != want:
        raise ValueError(
            "written file differs from the entry: "
            f"sha256 {hashlib.sha256(written).hexdigest()} "
            f"!= expected {hashlib.sha256(want).hexdigest()}"
        )


def run() -> None:
    """Validate the joke, write it, then prove the file matches."""
    faults = check_entry(JOKE)
    if faults:
        raise ValueError("entry rejected: " + "; ".join(faults))
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.write_text(JOKE, encoding="utf-8")
    DESTINATION.chmod(0o644)
    check_written(DESTINATION, JOKE)
    print(f"wrote {DESTINATION} ({len(JOKE)} chars)")


if __name__ == "__main__":
    run()
