#!/usr/bin/env python3
"""One-line pancake recipe entry.

Writes the single-line recipe to entry.txt inside the output directory
named by MAKEFUN_OUTPUT_DIR (falling back to /output). The text is
validated before anything touches disk: exactly one line, non-empty,
and within the character cap. The write is atomic (temp file in the
same directory, then rename) and the result is read back and compared
byte for byte, so a truncated or mangled file can never pass silently.
"""

import os
import sys
import tempfile

TEXT = 'Whisk 250g flour, 2 tsp baking powder, 1 tbsp sugar, salt, 300ml milk, 1 egg, 30g melted butter; rest 10 min, fry medium till bubbles pop, flip once 60 sec - keep batter lumpy.'
MAX_CHARS = 200
OUTPUT_NAME = "entry.txt"


def validate(text, limit):
    """Gate checks for the entry text; raises ValueError on any breach."""
    if not text or not text.strip():
        raise ValueError("entry text is empty")
    if "\n" in text or "\r" in text:
        raise ValueError("entry text must be a single line")
    if len(text) > limit:
        raise ValueError(f"entry text is {len(text)} chars, cap is {limit}")
    return text


def output_directory():
    """Resolve the destination directory from the environment."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def atomic_write(path, payload):
    """Write payload to path atomically via a sibling temp file."""
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
        os.chmod(path, 0o644)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main():
    validate(TEXT, MAX_CHARS)
    payload = (TEXT + "\n").encode("utf-8")
    target = os.path.join(output_directory(), OUTPUT_NAME)
    atomic_write(target, payload)
    with open(target, "rb") as handle:
        written = handle.read()
    if written != payload:
        raise RuntimeError(f"read-back mismatch for {target}")
    print(f"wrote {target}: {len(TEXT)}/{MAX_CHARS} chars, single line, read-back ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
