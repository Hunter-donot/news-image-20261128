#!/usr/bin/env python3
"""Copy the pre-rendered front page to the grader output directory.

Stdlib only (os + shutil): the grader runs with no third-party packages,
so this program must not import Pillow or anything else.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")

OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
DST = os.path.join(OUT_DIR, "entry.png")


def main():
    if not os.path.isfile(SRC):
        print("missing entry.png next to main.py", file=sys.stderr)
        return 1
    os.makedirs(OUT_DIR, exist_ok=True)
    shutil.copyfile(SRC, DST)
    size = os.path.getsize(DST)
    if size <= 0 or size > 1048576:
        print("bad output size: %d bytes" % size, file=sys.stderr)
        return 1
    with open(SRC, "rb") as fh:
        head = fh.read(8)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        print("output is not a PNG", file=sys.stderr)
        return 1
    print("wrote %s (%d bytes)" % (DST, size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
