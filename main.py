"""Emit the night scorecard artwork as the entry image.

The card lives next to this script as artwork.png. Before copying it
anywhere, the file is sanity-checked: it must really be a PNG, stay
within the size budget, and fit inside the allowed square. The copy
lands in /output/entry.png when that folder is usable, otherwise in
a local output folder beside this script.
"""

import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "artwork.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
MAX_EDGE = 1024


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def check_card(path):
    if not path.is_file():
        fail(f"artwork not found: {path}")
    size = path.stat().st_size
    if size == 0:
        fail("artwork file is empty, so there is no card to emit")
    if size > MAX_BYTES:
        fail(f"artwork is {size} bytes, over the {MAX_BYTES}-byte limit")
    with path.open("rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or not head.startswith(PNG_SIGNATURE):
        fail("artwork is not a PNG file (bad signature)")
    ihdr_length = struct.unpack(">I", head[8:12])[0]
    if head[12:16] != b"IHDR" or ihdr_length != 13:
        fail("artwork PNG has a malformed IHDR chunk")
    width, height = struct.unpack(">II", head[16:24])
    if width == 0 or height == 0:
        fail(f"artwork reports a zero edge ({width}x{height}), which is invalid")
    if width > MAX_EDGE or height > MAX_EDGE:
        fail(f"artwork is {width}x{height}, over the {MAX_EDGE}px edge limit")
    return size, width, height


def place_card(source):
    primary = Path("/output/entry.png")
    try:
        primary.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, primary)
        return primary
    except OSError:
        fallback = HERE / "output" / "entry.png"
        fallback.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, fallback)
        return fallback


def main():
    size, width, height = check_card(SOURCE)
    destination = place_card(SOURCE)
    print(f"wrote {destination} ({size} bytes, {width}x{height})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
