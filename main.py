#!/usr/bin/env python3
"""Wordless Standoff: Robot Vacuum vs. One Stubborn Sock.

A round robot vacuum and a single defiant sock face off across a quiet
living-room floor -- no words, just the standoff. The finished artwork
ships in this repository as ``entry.png`` (1024x1024). This program
validates that image against the competition gate (a whole PNG, at most
1 MiB, exactly 1024x1024) and copies it atomically to
``/output/entry.png`` for the judge.

Standard library only, fully offline.
"""

import binascii
import hashlib
import os
import struct
import sys
import tempfile
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # 1 MiB gate limit
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024

SCRIPT_DIR = Path(__file__).resolve().parent
SOURCE = SCRIPT_DIR / "entry.png"
PRIMARY_OUTPUT = Path("/output/entry.png")
FALLBACK_OUTPUT = Path.cwd() / "output" / "entry.png"


class GateError(Exception):
    """Raised when the bundled image would fail the competition gate."""


def read_png_dimensions(data: bytes) -> tuple[int, int]:
    """Parse width/height from the PNG IHDR chunk by hand.

    Layout: 8-byte magic, then the first chunk is IHDR:
    4-byte length (13), 4-byte type b"IHDR", then width and height as
    big-endian uint32, followed by bit depth / colour type / etc.
    """
    if len(data) < 8 + 4 + 4 + 13:
        raise GateError(f"file too short to be a PNG ({len(data)} bytes)")
    if data[:8] != PNG_MAGIC:
        raise GateError("missing PNG magic bytes; not a PNG file")

    (chunk_length,) = struct.unpack(">I", data[8:12])
    chunk_type = data[12:16]
    if chunk_type != b"IHDR":
        raise GateError(f"first PNG chunk is {chunk_type!r}, expected b'IHDR'")
    if chunk_length != 13:
        raise GateError(f"IHDR length is {chunk_length}, expected 13")

    width, height = struct.unpack(">II", data[16:24])

    # Verify the IHDR CRC (over chunk type + chunk data) so a corrupt
    # header is caught here instead of failing the sealed gate later.
    ihdr_data_end = 16 + chunk_length
    if len(data) < ihdr_data_end + 4:
        raise GateError("file ends inside the IHDR chunk; truncated PNG")
    (stored_crc,) = struct.unpack(
        ">I", data[ihdr_data_end : ihdr_data_end + 4]
    )
    computed_crc = binascii.crc32(data[12:ihdr_data_end]) & 0xFFFFFFFF
    if stored_crc != computed_crc:
        raise GateError(
            f"IHDR CRC mismatch (stored {stored_crc:#010x}, "
            f"computed {computed_crc:#010x}); corrupt PNG header"
        )
    return width, height


def validate_gate(data: bytes) -> tuple[int, int]:
    """Check size and dimensions against the gate; return (width, height)."""
    if not data:
        raise GateError("entry.png is empty")
    if len(data) > MAX_BYTES:
        raise GateError(
            f"entry.png is {len(data)} bytes, over the 1 MiB "
            f"({MAX_BYTES} bytes) gate limit"
        )
    width, height = read_png_dimensions(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise GateError(
            f"entry.png is {width}x{height}, gate requires exactly "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    # A whole PNG ends with the IEND chunk; refuse truncated files.
    if b"IEND" not in data[-32:]:
        raise GateError("entry.png has no IEND chunk near the end; truncated?")
    return width, height


def atomic_write(destination: Path, data: bytes) -> None:
    """Write ``data`` to ``destination`` via a temp file + rename."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(destination.parent), prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        # mkstemp creates 0600; the judge may run as another user.
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, destination)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def choose_output() -> Path:
    """Prefer /output/entry.png (the grader sandbox); fall back locally."""
    try:
        PRIMARY_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        if os.access(PRIMARY_OUTPUT.parent, os.W_OK):
            return PRIMARY_OUTPUT
    except OSError:
        pass
    return FALLBACK_OUTPUT


def main() -> int:
    if not SOURCE.is_file():
        print(f"error: bundled image not found: {SOURCE}", file=sys.stderr)
        return 1

    data = SOURCE.read_bytes()
    try:
        width, height = validate_gate(data)
    except GateError as exc:
        print(f"error: gate check failed: {exc}", file=sys.stderr)
        return 1

    destination = choose_output()
    try:
        atomic_write(destination, data)
    except OSError as exc:
        print(f"error: could not write {destination}: {exc}", file=sys.stderr)
        return 1

    # Read the copy back and confirm it is byte-identical to the source,
    # so a short write can never slip through as a "valid" entry.
    digest = hashlib.sha256(data).hexdigest()
    written = destination.read_bytes()
    if hashlib.sha256(written).hexdigest() != digest:
        print(
            f"error: {destination} does not match {SOURCE} after copy",
            file=sys.stderr,
        )
        return 1

    print(
        f"wrote {destination} ({len(data)} bytes, {width}x{height} PNG, "
        f"sha256={digest}, gate OK)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
