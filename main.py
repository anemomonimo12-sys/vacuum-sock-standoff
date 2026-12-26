#!/usr/bin/env python3
"""Wordless Standoff: Robot Vacuum vs. One Stubborn Sock.

This entry is a single wordless visual-comedy image: a robot vacuum and one
stubborn sock locked in a standoff, with no text anywhere in the frame. The
script's whole job is to hand that bundled image to the grader unchanged:

1. Read ``entry.png`` from beside this file.
2. Validate it against the competition gates (real PNG, at most 1 MiB,
   exactly 1024 by 1024 pixels) so a corrupted or wrong-sized asset fails
   loudly here instead of silently scoring zero.
3. Copy the exact bytes to ``/output/entry.png`` atomically, so the grader
   only ever sees either no file or the complete file, never a partial write.

The image bytes are never re-encoded, resized, or otherwise touched: what was
bundled is byte-for-byte what gets graded.
"""

import os
import struct

# --- Competition gates -------------------------------------------------------
# First 8 bytes of every PNG file; catches "renamed JPEG" style mistakes.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
# The entry image must be at most 1 MiB.
MAX_BYTES = 1024 * 1024
# The entry image must be exactly 1024 by 1024 pixels.
EXPECTED_DIMENSIONS = (1024, 1024)
# Byte offsets of the IHDR width/height fields: 8 bytes of magic, then the
# 4-byte chunk length and the 4-byte "IHDR" chunk type, then width and height
# as two big-endian unsigned 32-bit integers.
IHDR_DIMENSIONS_SLICE = slice(16, 24)
# Name of the bundled asset and of the file the grader expects.
ENTRY_FILENAME = "entry.png"
# Directory the grader provides for the finished entry.
GRADER_OUTPUT_DIR = "/output"


def validate_png_bytes(data: bytes) -> None:
    """Check raw image bytes against every gate, raising ValueError if not.

    The checks run cheapest-and-most-fundamental first: signature, then size,
    then dimensions. Dimension reading assumes the IHDR chunk is present,
    which the magic check plus a minimum-length guard make safe.
    """
    if not data.startswith(PNG_MAGIC):
        raise ValueError("entry.png is not a PNG file")
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB gate")
    if len(data) < IHDR_DIMENSIONS_SLICE.stop:
        raise ValueError("entry.png is too short to contain an IHDR chunk")
    width, height = struct.unpack(">II", data[IHDR_DIMENSIONS_SLICE])
    if (width, height) != EXPECTED_DIMENSIONS:
        raise ValueError(
            f"entry.png is {width} by {height} pixels, not 1024 by 1024"
        )


def load_entry_image(entry_path: str) -> bytes:
    """Read the bundled image and return its bytes only if it passes the gates."""
    with open(entry_path, "rb") as handle:
        data = handle.read()
    validate_png_bytes(data)
    return data


def resolve_output_dir(script_dir: str) -> str:
    """Return the directory to write into, creating it if needed.

    The grader provides ``/output``; when that cannot be created (a local
    run outside the grader), fall back to an ``output`` folder beside this
    file so the script still produces a checkable result.
    """
    try:
        os.makedirs(GRADER_OUTPUT_DIR, exist_ok=True)
        return GRADER_OUTPUT_DIR
    except OSError:
        fallback_dir = os.path.join(script_dir, "output")
        os.makedirs(fallback_dir, exist_ok=True)
        return fallback_dir


def write_atomically(destination_path: str, data: bytes) -> None:
    """Write ``data`` to ``destination_path`` so no partial file is visible.

    The bytes land in a temporary sibling file first and are then moved over
    the destination with ``os.replace``, which is atomic on the same
    filesystem: a reader sees the old file or the complete new one.
    """
    destination_dir = os.path.dirname(destination_path)
    tmp_path = os.path.join(destination_dir, ".entry.png.tmp")
    try:
        with open(tmp_path, "wb") as handle:
            handle.write(data)
    except BaseException:
        # Never leave a half-written temp file behind for the grader to trip on.
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    os.replace(tmp_path, destination_path)


def main() -> None:
    """Validate the bundled standoff image and copy it to the grader output."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    image_bytes = load_entry_image(os.path.join(script_dir, ENTRY_FILENAME))
    output_dir = resolve_output_dir(script_dir)
    write_atomically(os.path.join(output_dir, ENTRY_FILENAME), image_bytes)


if __name__ == "__main__":
    main()
