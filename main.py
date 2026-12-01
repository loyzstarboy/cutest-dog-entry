#!/usr/bin/env python3
"""Cutest Dog Picture Showdown entry (Python 3, standard library only).

The picture is the entry.png beside this file; the program copies it to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png outside the grader).
The gate takes a whole PNG or JPEG of at most 1 MiB and 1024 by 1024
pixels, and the judge sees exactly the bytes copied.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"
MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def picture_size(data: bytes):
    """Width/height from a PNG IHDR or a JPEG frame header, else None."""
    png_sig = b"\x89PNG\r\n\x1a\n"
    if len(data) >= 24 and data[:8] == png_sig and data[12:16] == b"IHDR":
        w, h = struct.unpack(">II", data[16:24])
        return w, h
    if len(data) >= 3 and data[:3] == b"\xff\xd8\xff":
        at = 2
        while at + 9 <= len(data) and data[at] == 0xFF:
            marker = data[at + 1]
            if marker == 0xFF:
                at += 1
            elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
                at += 2
            elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", data[at + 5:at + 9])
                return w, h
            elif marker in (0xD9, 0xDA):
                return None
            else:
                at += 2 + struct.unpack(">H", data[at + 2:at + 4])[0]
    return None


def picture_refusals(data: bytes):
    """Each gate limit entry.png is past, one line each; none when within."""
    size = picture_size(data)
    found = []
    if len(data) > MAX_BYTES:
        found.append(
            f"picture cap: entry.png is {len(data):,} bytes (max {MAX_BYTES:,})"
        )
    if size is None:
        found.append(
            "picture: entry.png is neither a PNG nor a JPEG whose size can be read"
        )
    elif size[0] > MAX_WIDTH or size[1] > MAX_HEIGHT:
        found.append(
            f"picture cap: entry.png is {size[0]}x{size[1]} pixels "
            f"(max {MAX_WIDTH}x{MAX_HEIGHT})"
        )
    return found


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(SRC, dest)
    data = SRC.read_bytes()
    copied = dest.read_bytes()
    if copied != data:
        print(
            f"main.py: copied output {dest} does not match source entry.png "
            f"({len(copied):,} bytes vs {len(data):,} bytes)",
            file=sys.stderr,
        )
        return 1
    size = picture_size(data)
    facts = f"{len(data):,} bytes" + (
        f", {size[0]}x{size[1]} pixels" if size else ""
    )
    print(f"main.py: copied entry.png ({facts}) to {dest}")
    refusals = picture_refusals(data)
    if refusals:
        print(
            f"main.py: copied entry.png ({facts}), but the gate refuses it:",
            file=sys.stderr,
        )
        for line in refusals:
            print(f"  {line}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
