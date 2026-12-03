#!/usr/bin/env python3
"""Hand over the 3 Dec 2026 broadsheet front page as /output/entry.png.

The picture is already finished (see README for how it was painted) and
travels in this repository as entry.png. This entrypoint only checks that
file is really the picture it claims to be — a 1024x1024 PNG inside 1 MiB —
and then copies it to the grader's output path. Standard library only:
no third-party imports, no network, no randomness, no clock, so running
it twice writes a byte-identical file both times."""
import hashlib
import os
import shutil
import struct
import sys

MAGIC = b"\x89PNG\r\n\x1a\n"
LIMIT = 1024 * 1024
SIDE = 1024
MAIN_OUT = "/output"


def die(msg):
    print("error: " + msg, file=sys.stderr)
    sys.exit(1)


def _digest(fpath):
    with open(fpath, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def inspect(fpath):
    """Read the PNG header and return (width, height, size) once it checks out."""
    try:  # read the first 33 bytes: signature + IHDR
        with open(fpath, "rb") as fh:
            hdr = fh.read(33)
    except OSError as err:
        die("cannot read %s: %s" % (fpath, err))
    if len(hdr) < 33:
        die("entry.png is truncated (%d bytes)" % len(hdr))
    if hdr[:8] != MAGIC:
        die("entry.png is not a PNG (bad magic bytes)")
    n_len, n_kind = struct.unpack(">I4s", hdr[8:16])
    if n_kind != b"IHDR" or n_len != 13:
        die("entry.png has no IHDR chunk first")
    w, h, dep, col = struct.unpack(">IIBB", hdr[16:26])
    if dep != 8 or col != 2:
        die("entry.png must be 8-bit RGB, got depth %d colour %d" % (dep, col))
    if (w, h) != (SIDE, SIDE):
        die("entry.png must be 1024x1024, got %dx%d" % (w, h))
    size = os.path.getsize(fpath)
    if size > LIMIT:
        die("entry.png is %d bytes, over the 1 MiB limit" % size)
    return w, h, size


def choose_out(base):
    """Pick the output directory, with a visible fallback next to main.py.

    The grader hands us /output; when it cannot be made (read-only root,
    missing permission), fall back to ./output beside this file instead of
    failing, and print the fallback so the run log shows it."""
    try:  # the grader's output directory first
        os.makedirs(MAIN_OUT, exist_ok=True)
        return MAIN_OUT
    except OSError as err:
        spare = os.path.join(base, "output")
        try:  # fall back beside this file
            os.makedirs(spare, exist_ok=True)
        except OSError as err2:
            die("cannot create /output (%s) nor %s (%s)" % (err, spare, err2))
        print("warning: /output unavailable (%s); using %s" % (err, spare))
        return spare


def run():
    base = os.path.dirname(os.path.abspath(__file__))
    src_path = os.path.join(base, "entry.png")
    w, h, size = inspect(src_path)
    odir = choose_out(base)
    dst_path = os.path.join(odir, "entry.png")
    shutil.copyfile(src_path, dst_path)
    src_hash = _digest(src_path)
    dst_hash = _digest(dst_path)
    if dst_hash != src_hash:
        die("copied entry.png failed integrity check "
            "(source %s, target %s)" % (src_hash, dst_hash))
    if os.path.getsize(dst_path) != size:
        die("copied entry.png is %d bytes, expected %d"
            % (os.path.getsize(dst_path), size))
    print("entry.png: %dx%d, %d bytes, sha256 %s" % (w, h, size, dst_hash))
    print("wrote " + dst_path)


RUN_AS_SCRIPT = __name__ == "__main__"
if RUN_AS_SCRIPT:
    run()
