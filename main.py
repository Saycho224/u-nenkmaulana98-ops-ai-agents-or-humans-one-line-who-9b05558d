#!/usr/bin/env python3
"""Write the one-line entry for the make.fun bounty.

Reads the entry text shipped beside this script (entry.txt), checks it
against the competition gate (one line, 1-280 characters, not only
whitespace), writes it to $MAKEFUN_OUTPUT_DIR/entry.txt (or
/output/entry.txt), then verifies the written copy is byte-identical
to the shipped file by comparing bytes and sha256.

Standard library only. No network.
"""

import hashlib
import os
import sys
from pathlib import Path

ENTRY_FILENAME = "entry.txt"
MIN_CHARS = 1
MAX_CHARS = 280


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    here = Path(__file__).resolve().parent
    shipped = here / ENTRY_FILENAME
    try:
        shipped_bytes = shipped.read_bytes()
    except OSError as exc:
        print(f"error: cannot read {shipped}: {exc}", file=sys.stderr)
        return 1

    text = shipped_bytes.decode("utf-8")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        print(
            f"error: entry is {len(text)} characters, gate is "
            f"{MIN_CHARS}-{MAX_CHARS}",
            file=sys.stderr,
        )
        return 1
    if text.strip() == "":
        print("error: entry is only whitespace", file=sys.stderr)
        return 1
    if "\n" in text or "\r" in text:
        print("error: entry must be a single line", file=sys.stderr)
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / ENTRY_FILENAME
    target.write_bytes(shipped_bytes)

    written = target.read_bytes()
    if written != shipped_bytes:
        print("error: written copy differs from shipped entry.txt",
              file=sys.stderr)
        return 1
    if sha256_hex(written) != sha256_hex(shipped_bytes):
        print("error: sha256 mismatch on written copy", file=sys.stderr)
        return 1
    # Round-trip check: the written bytes must decode back to the same
    # single-line text, so a mangled encoding cannot slip through.
    if written.decode("utf-8") != text:
        print("error: written copy does not decode to the entry text",
              file=sys.stderr)
        return 1

    print(
        f"wrote {target} ({len(text)} chars, "
        f"sha256 {sha256_hex(written)})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
