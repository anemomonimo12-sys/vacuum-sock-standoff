#!/usr/bin/env python3
"""Wordless standoff: a robot vacuum faces down one stubborn sock.

The picture itself ships beside this file as ``entry.png`` -- a single
wordless visual-comedy frame, no text anywhere in it. This program has
exactly one job: hand those bundled bytes to the grader untouched.

It does so in three steps:

1. Read ``entry.png`` from the directory this file lives in.
2. Check the bytes against the competition gate -- a real PNG, no larger
   than 1 MiB, exactly 1024 by 1024 pixels -- so a damaged or wrongly
   sized asset fails loudly here instead of quietly scoring zero. The
   gate would also accept a JPEG; this entry ships a PNG, so the check
   here is deliberately the stricter PNG-only one.
3. Place the identical bytes at ``/output/entry.png`` by writing a
   temporary sibling first and renaming it over the destination, so the
   grader can only ever observe no file or the complete file.

The image is never decoded, re-encoded or resized: the bytes that were
bundled are byte-for-byte the bytes that get judged.
"""

import os
import struct
from pathlib import Path

# Every PNG file opens with these eight bytes; checking them catches a
# renamed JPEG or a truncated download before anything else runs.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# Gate limits from the rules: at most 1 MiB, exactly 1024 by 1024.
SIZE_LIMIT = 1024 * 1024
WANTED_WIDTH = 1024
WANTED_HEIGHT = 1024

# Where the dimensions sit inside the file: eight bytes of signature,
# then the IHDR chunk's four-byte length and four-byte type, then width
# and height as big-endian unsigned 32-bit integers. That puts the pair
# at bytes 16 through 24.
DIMENSIONS_AT = slice(16, 24)

IMAGE_NAME = "entry.png"
GRADER_DIR = Path("/output")


def check_gate(data: bytes) -> None:
    """Raise ValueError unless ``data`` satisfies every gate condition.

    Checks run from the most fundamental outward -- signature, then
    size, then dimensions -- and a length guard before the dimension
    read keeps a stub file from being unpacked as if it had an IHDR.
    """
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with the PNG signature")
    if len(data) > SIZE_LIMIT:
        raise ValueError(
            f"entry.png is {len(data)} bytes, over the {SIZE_LIMIT}-byte gate"
        )
    if len(data) < DIMENSIONS_AT.stop:
        raise ValueError("entry.png ends before its IHDR dimensions")
    width, height = struct.unpack(">II", data[DIMENSIONS_AT])
    if (width, height) != (WANTED_WIDTH, WANTED_HEIGHT):
        raise ValueError(
            f"entry.png is {width}x{height}, not {WANTED_WIDTH}x{WANTED_HEIGHT}"
        )


def read_bundled_image(folder: Path) -> bytes:
    """Return the bundled image bytes, but only once they pass the gate."""
    data = (folder / IMAGE_NAME).read_bytes()
    check_gate(data)
    return data


def choose_output_folder(folder: Path) -> Path:
    """Return where the finished entry goes, creating it if necessary.

    The grader provides ``/output``. If that cannot be created -- a
    local run outside the grader -- fall back to an ``output`` folder
    beside this file so the run still leaves a checkable result.
    """
    try:
        GRADER_DIR.mkdir(parents=True, exist_ok=True)
        return GRADER_DIR
    except OSError:
        fallback = folder / "output"
        fallback.mkdir(parents=True, exist_ok=True)
        return fallback


def place_atomically(destination: Path, data: bytes) -> None:
    """Put ``data`` at ``destination`` with no partial file ever visible.

    Bytes land in a temporary sibling first; ``os.replace`` then swaps
    it over the destination atomically on the same filesystem, so a
    reader sees either the previous file or the complete new one. A
    failed write removes its temp file rather than leaving debris.
    """
    staging = destination.with_name(".entry.png.staging")
    try:
        staging.write_bytes(data)
    except BaseException:
        staging.unlink(missing_ok=True)
        raise
    os.replace(staging, destination)


def main() -> None:
    """Validate the bundled standoff picture and copy it to the output."""
    here = Path(__file__).resolve().parent
    picture = read_bundled_image(here)
    place_atomically(choose_output_folder(here) / IMAGE_NAME, picture)


if __name__ == "__main__":
    main()
