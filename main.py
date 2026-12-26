#!/usr/bin/env python3
"""Wordless Standoff: Robot Vacuum vs. One Stubborn Sock.

Copies the bundled wordless visual-comedy image to /output/entry.png.
"""
import os
import struct


PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # gate: at most 1 MiB
EXPECTED_SIZE = (1024, 1024)  # gate: exactly 1024 by 1024 pixels


def _load_image(path: str) -> bytes:
    with open(path, "rb") as fh:
        data = fh.read()
    if not data.startswith(PNG_MAGIC):
        raise ValueError("entry.png is not a PNG file")
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB gate")
    # IHDR width/height sit right after the 8-byte magic, length and "IHDR".
    if struct.unpack(">II", data[16:24]) != EXPECTED_SIZE:
        raise ValueError("entry.png is not 1024 by 1024 pixels")
    return data


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    data = _load_image(os.path.join(here, "entry.png"))
    # The grader provides /output; fall back beside this file for local runs
    # where /output cannot be created.
    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = os.path.join(here, "output")
        os.makedirs(out_dir, exist_ok=True)
    # Write atomically so a partial file is never left behind.
    tmp_path = os.path.join(out_dir, ".entry.png.tmp")
    with open(tmp_path, "wb") as fh:
        fh.write(data)
    os.replace(tmp_path, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
