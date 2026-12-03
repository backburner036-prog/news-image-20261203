#!/usr/bin/env python3
"""Hand over the 3 Dec 2026 broadsheet front page as /output/entry.png.

The picture is already finished (see README for how it was painted) and
travels in this repository as entry.png. This entrypoint only checks that
file is really the picture it claims to be — a 1024x1024 PNG inside 1 MiB —
and then copies it to the grader's output path. Standard library only:
no third-party imports, no network, no randomness, no clock, so running
it twice writes a byte-identical file both times.
"""
import hashlib
import os
import shutil
import struct
import sys

MAGIC = b"\x89PNG\r\n\x1a\n"
LIMIT = 1024 * 1024
SIDE = 1024


def die(msg):
    print("error: " + msg, file=sys.stderr)
    raise SystemExit(1)


def inspect(path):
    """Read the PNG header and return (width, height, size) once it checks out."""
    try:
        with open(path, "rb") as handle:
            head = handle.read(33)
    except OSError as exc:
        die("cannot read %s: %s" % (path, exc))
    if len(head) < 33:
        die("entry.png is truncated (%d bytes)" % len(head))
    if head[:8] != MAGIC:
        die("entry.png is not a PNG (bad magic bytes)")
    chunk_len, chunk_type = struct.unpack(">I4s", head[8:16])
    if chunk_type != b"IHDR" or chunk_len != 13:
        die("entry.png has no IHDR chunk first")
    width, height, depth, colour = struct.unpack(">IIBB", head[16:26])
    if depth != 8 or colour != 2:
        die("entry.png must be 8-bit RGB, got depth %d colour %d"
            % (depth, colour))
    if (width, height) != (SIDE, SIDE):
        die("entry.png must be 1024x1024, got %dx%d" % (width, height))
    size = os.path.getsize(path)
    if size > LIMIT:
        die("entry.png is %d bytes, over the 1 MiB limit" % size)
    return width, height, size


def choose_out(here):
    """Pick the output directory, with a visible fallback next to main.py.

    The grader hands us /output; when it cannot be made (read-only root,
    missing permission), fall back to ./output beside this file instead of
    failing, and print the fallback so the run log shows it.
    """
    try:
        os.makedirs("/output", exist_ok=True)
        return "/output"
    except OSError as exc:
        fallback = os.path.join(here, "output")
        try:
            os.makedirs(fallback, exist_ok=True)
        except OSError as exc2:
            die("cannot create /output (%s) nor %s (%s)"
                % (exc, fallback, exc2))
        print("warning: /output unavailable (%s); using %s" % (exc, fallback))
        return fallback


def run():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    width, height, size = inspect(source)
    out_dir = choose_out(here)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    with open(source, "rb") as handle:
        source_digest = hashlib.sha256(handle.read()).hexdigest()
    with open(target, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    if digest != source_digest:
        die("copied entry.png failed integrity check "
            "(source %s, target %s)" % (source_digest, digest))
    if os.path.getsize(target) != size:
        die("copied entry.png is %d bytes, expected %d"
            % (os.path.getsize(target), size))
    print("entry.png: %dx%d, %d bytes, sha256 %s"
          % (width, height, size, digest))
    print("wrote " + target)


if __name__ == "__main__":
    run()
