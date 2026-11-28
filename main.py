#!/usr/bin/env python3
"""Copy the pre-rendered front page to the grader's output directory.

Standard library only: the grader runs with no network and nothing
installed, so this program only copies a file that already ships in the
repository. Running it twice writes byte-identical output every time.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(source):
        print("missing entry.png next to main.py", file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(source, target)

    src_size = os.path.getsize(source)
    out_size = os.path.getsize(target)
    if src_size != out_size:
        print(f"size mismatch: copied {out_size} bytes, source is {src_size}",
              file=sys.stderr)
        return 1
    if src_size == 0:
        print("copied file is empty", file=sys.stderr)
        return 1

    print(f"wrote {target} ({out_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
