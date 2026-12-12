#!/usr/bin/env python3
"""Ninety-Nine Percent All Morning.

Writes one honest restart-popup line to entry.txt in the grader output
directory. Standard library only.
"""

import os
import sys
import tempfile

# Slot 2 angle: the second restart after the update finally finishes.
# The scene escalates (99% all morning, everything given back, one more
# restart demanded) and the punch is a new loss revealed in the last
# word: the morning itself was never included in "everything".
ENTRY = (
    "After 99% all morning and a restart that gave everything back, "
    "it needs one more; apparently everything excluded your morning."
)


def validate(text):
    """One plain-text ASCII line, 1-199 chars, no surrounding whitespace."""
    if not isinstance(text, str):
        return False
    if not 1 <= len(text) <= 199:
        return False
    if text != text.strip():
        return False
    if "\n" in text or "\r" in text:
        return False
    if not text.isascii():
        return False
    return bool(text.strip())


def output_dir():
    """MAKEFUN_OUTPUT_DIR, then /output, then ./output, then a temp dir."""
    candidates = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        candidates.append(env_dir)
    candidates.append("/output")
    candidates.append(os.path.join(os.getcwd(), "output"))
    for path in candidates:
        try:
            os.makedirs(path, exist_ok=True)
            if os.path.isdir(path) and os.access(path, os.W_OK):
                return path
        except OSError:
            continue
    return tempfile.mkdtemp(prefix="restart-required-slot2-")


def main():
    if not validate(ENTRY):
        print("entry failed validation", file=sys.stderr)
        return 1
    directory = output_dir()
    target = os.path.join(directory, "entry.txt")
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(ENTRY)
        # mkstemp creates 0600; the grader may run as another user, and
        # slot 1 failed exactly there. Make entry.txt world-readable
        # before the atomic replace, whatever the umask says.
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    print(ENTRY)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
