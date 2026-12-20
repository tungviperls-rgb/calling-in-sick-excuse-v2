#!/usr/bin/env python3
"""Write the one-line sick-day excuse entry for make.fun.

The competition gate accepts UTF-8 text of 1 to 160 characters in
/output/entry.txt. This program writes exactly one line, with no
trailing newline, so the judged text is the excuse and nothing else.
"""

import os
import sys

ENTRY = (
    "My wife Mara bet me $20 I couldn't eat 12 oysters; I won, and my "
    "stomach is collecting the payout in installments all morning."
)
MAX_CHARS = 160
OUTPUT_PATH = "/output/entry.txt"


def write_entry(path: str, text: str) -> None:
    """Write text to path atomically and verify what landed on disk.

    Writing to a sibling temp file and replacing the target means a
    crashed or interrupted run can never leave a truncated entry for
    the grader, and the read-back check catches any encoding surprise
    before this program reports success.
    """
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    temp_path = path + ".tmp"
    with open(temp_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    os.replace(temp_path, path)
    with open(path, encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != text:
        raise OSError(f"read-back mismatch for {path}: {written!r}")
    if not 1 <= len(written) <= MAX_CHARS:
        raise OSError(f"written entry is {len(written)} characters")


def main() -> int:
    if not ENTRY.strip():
        print("entry is empty", file=sys.stderr)
        return 1
    if len(ENTRY) > MAX_CHARS:
        print(f"entry is {len(ENTRY)} characters, over {MAX_CHARS}", file=sys.stderr)
        return 1
    if "\n" in ENTRY or "\r" in ENTRY:
        print("entry must be one line", file=sys.stderr)
        return 1

    try:
        write_entry(OUTPUT_PATH, ENTRY)
        written_to = OUTPUT_PATH
    except OSError:
        # Local runs outside the grader sandbox may not allow /output;
        # fall back to ./output/entry.txt so the entry can be verified.
        written_to = os.path.join(os.getcwd(), "output", "entry.txt")
        write_entry(written_to, ENTRY)

    print(ENTRY)
    print(f"wrote {written_to}: {len(ENTRY)} characters, "
          f"{len(ENTRY.encode('utf-8'))} bytes, gate {MAX_CHARS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
