#!/usr/bin/env python3
"""Entry point for the news-image-20261128 entry (round 3).

The grader runs this file with a bare interpreter (python3 -P -s, no
Pillow installed), so it uses only the standard library. It copies the
pre-rendered image that sits next to it into the output directory.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

if not os.path.isfile(os.path.join(HERE, "entry.png")):
    raise SystemExit("entry.png not found next to main.py")
os.makedirs(OUT_DIR, exist_ok=True)
shutil.copyfile(
    os.path.join(HERE, "entry.png"),
    os.path.join(OUT_DIR, "entry.png"),
)
dest = os.path.join(OUT_DIR, "entry.png")
if not os.path.isfile(dest) or os.path.getsize(dest) == 0:
    raise SystemExit("copied entry.png is missing or empty")
print("copied entry.png to", OUT_DIR)
