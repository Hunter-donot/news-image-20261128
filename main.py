#!/usr/bin/env python3
"""Copy the pre-rendered entry image to the grader's output directory.

The image is rendered at build time and shipped in this repository as
entry.png. The grader runs this program with the standard library only,
so it imports nothing beyond os and shutil, and it writes exactly one
file: entry.png in the output directory.
"""

import os
import shutil


def output_directory():
    """Return the directory the image must be written to."""
    for name in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        value = os.environ.get(name)
        if value:
            return value
    return "/output"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    target_dir = output_directory()
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, "entry.png")
    if os.path.abspath(source) == os.path.abspath(target):
        return
    shutil.copyfile(source, target)


if __name__ == "__main__":
    main()
