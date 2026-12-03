#!/usr/bin/env python3
"""Deliver the 3 Dec 2026 broadsheet front page as /output/entry.png.

The picture itself is pre-rendered (see README for how it was built) and
ships in this repository as entry.png. This entrypoint only copies that
file to the grader's output path after checking it is exactly the image
it claims to be: a 1024x1024 PNG no larger than 1 MiB. Standard library
only: no third-party imports, no network, no randomness, no timestamps,
so two runs produce a byte-identical output file.
"""
import hashlib
import os
import shutil
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
EXPECT_W, EXPECT_H = 1024, 1024


def fail(message):
    print("error: " + message, file=sys.stderr)
    raise SystemExit(1)


def read_header(path):
    """Return (width, height, size) after validating the PNG header."""
    try:
        with open(path, "rb") as handle:
            head = handle.read(33)
    except OSError as exc:
        fail("cannot read %s: %s" % (path, exc))
    if len(head) < 33:
        fail("entry.png is truncated (%d bytes)" % len(head))
    if head[:8] != PNG_MAGIC:
        fail("entry.png is not a PNG (bad magic bytes)")
    chunk_len, chunk_type = struct.unpack(">I4s", head[8:16])
    if chunk_type != b"IHDR" or chunk_len != 13:
        fail("entry.png has no IHDR chunk first")
    width, height, depth, colour = struct.unpack(">IIBB", head[16:26])
    if depth != 8 or colour != 2:
        fail("entry.png must be 8-bit RGB, got depth %d colour %d"
             % (depth, colour))
    if (width, height) != (EXPECT_W, EXPECT_H):
        fail("entry.png must be 1024x1024, got %dx%d" % (width, height))
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        fail("entry.png is %d bytes, over the 1 MiB limit" % size)
    return width, height, size


def pick_out_dir(here):
    """Return the output directory, falling back next to main.py.

    The grader provides /output; if it cannot be created (read-only root,
    missing permission), use ./output beside this file instead of dying,
    and say so on stdout so the fallback is visible in the run log.
    """
    try:
        os.makedirs("/output", exist_ok=True)
        return "/output"
    except OSError as exc:
        fallback = os.path.join(here, "output")
        try:
            os.makedirs(fallback, exist_ok=True)
        except OSError as exc2:
            fail("cannot create /output (%s) nor %s (%s)"
                 % (exc, fallback, exc2))
        print("warning: /output unavailable (%s); using %s" % (exc, fallback))
        return fallback


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    width, height, size = read_header(source)
    out_dir = pick_out_dir(here)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    with open(source, "rb") as handle:
        source_digest = hashlib.sha256(handle.read()).hexdigest()
    with open(target, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    if digest != source_digest:
        fail("copied entry.png failed integrity check "
             "(source %s, target %s)" % (source_digest, digest))
    if os.path.getsize(target) != size:
        fail("copied entry.png is %d bytes, expected %d"
             % (os.path.getsize(target), size))
    print("entry.png: %dx%d, %d bytes, sha256 %s"
          % (width, height, size, digest))
    print("wrote " + target)


if __name__ == "__main__":
    main()
