#!/usr/bin/env python3
"""Copy entry.png next to this script into /output/entry.png.

Stdlib only (os + shutil). No image libraries, no network.
Exits non-zero with a message if the copy is missing or empty.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = "/output"
    dst = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(src):
        print(f"entry.png not found next to main.py: {src}", file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)

    if not os.path.isfile(dst) or os.path.getsize(dst) == 0:
        print(f"copy failed: {dst} is missing or empty", file=sys.stderr)
        return 1

    print(f"copied {src} -> {dst} ({os.path.getsize(dst)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
