#!/usr/bin/env python3
"""Copy entry.png next to this script into /output/entry.png.

Stdlib only (os + shutil + sys). No image libraries, no network.
After copying, the copy's byte size must match the source's byte size
exactly; a mismatch exits non-zero with a message.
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

    src_size = os.path.getsize(src)
    if src_size == 0:
        print(f"source is empty: {src}", file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)

    if not os.path.isfile(dst):
        print(f"copy failed: {dst} is missing", file=sys.stderr)
        return 1

    dst_size = os.path.getsize(dst)
    if dst_size != src_size:
        print(
            f"copy failed: size mismatch, source {src_size} bytes "
            f"but copy {dst_size} bytes",
            file=sys.stderr,
        )
        return 1

    print(f"copied {src} -> {dst} ({dst_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
