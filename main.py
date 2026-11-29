#!/usr/bin/env python3
"""Entry for make.fun news-image-20261129: write entry.png to the output dir.

The grader runs this in a plain Python 3.13 container with no network, no
Pillow and a read-only repository directory, so this program does one thing
it can always do: copy the committed entry.png (drawn by draw.py, which
renders the day's news with Pillow at build time) into the output directory.
The copy is byte-identical on every run, so the two grader runs agree.

Usage (outside the grader):  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def png_size(path):
    """(width, height) of a PNG from its IHDR chunk, or None if not a PNG."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)

    size = os.path.getsize(dst)
    dims = png_size(dst)
    problems = []
    if size > MAX_BYTES:
        problems.append("picture cap: entry.png is %d bytes (max %d)"
                        % (size, MAX_BYTES))
    if dims is None:
        problems.append("picture: entry.png is not a PNG")
    else:
        w, h = dims
        if w > MAX_WIDTH or h > MAX_HEIGHT:
            problems.append("picture cap: entry.png is %dx%d pixels (max %dx%d)"
                            % (w, h, MAX_WIDTH, MAX_HEIGHT))
    for p in problems:
        print(p, file=sys.stderr)
    if not problems:
        print("wrote %s (%d bytes, %dx%d pixels)"
              % (dst, size, dims[0], dims[1]))
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
