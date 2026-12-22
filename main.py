#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity.

Writes the entry picture (1024x1024 JPEG bytes, which the gate accepts
at /output/entry.png) from the artwork shipped in this repository.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARTWORK = os.path.join(HERE, "assets", "corgi-ramen.jpg")
OUTPUT = "/output/entry.png"
MAX_BYTES = 1_048_576  # 1 MiB gate limit
EXPECTED = (1024, 1024)


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a JPEG's start-of-frame segment."""
    if not data.startswith(b"\xff\xd8"):
        raise ValueError("artwork is not a JPEG")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG marker stream")
        marker = data[pos + 1]
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry the frame size
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        pos += 2 + length
    raise ValueError("no JPEG frame header found")


def main() -> int:
    with open(ARTWORK, "rb") as fh:
        data = fh.read()
    try:
        size = jpeg_size(data)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if size != EXPECTED:
        print(f"artwork is {size}, expected {EXPECTED}", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"artwork is {len(data)} bytes, over the 1 MiB gate", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "wb") as fh:
        fh.write(data)
    print(f"wrote {OUTPUT}: {size[0]}x{size[1]}, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
