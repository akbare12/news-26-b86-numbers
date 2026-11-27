#!/usr/bin/env python3
"""news-26-b86-numbers entry point (standard library only).

The graded image is rendered at build time by gen.py (PIL) and committed
as entry.png next to this file. At grade time this script only copies that
committed file into MAKEFUN_OUTPUT_DIR as entry.png. It imports nothing
beyond the standard library, never touches the network, and never runs
gen.py, so it works in a bare stdlib-only environment. The copy is verified
byte-for-byte against the committed image before the script exits.
"""
import hashlib
import os
import shutil
import sys

ENTRY_NAME = "entry.png"
HERE = os.path.dirname(os.path.abspath(__file__))


def source_path():
    """Absolute path of the committed entry image."""
    return os.path.join(HERE, ENTRY_NAME)


def output_dir():
    """Grader output dir, or a local 'out' fallback."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "out")


def output_path():
    """Absolute path of the deliverable inside the output dir."""
    return os.path.join(output_dir(), ENTRY_NAME)


def sha256_of(path):
    """Hex SHA-256 of a file, streamed in 1 MiB chunks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def file_size(path):
    """Size of a file in bytes."""
    return os.path.getsize(path)


def copy_entry(src, dst):
    """Copy the committed image to the deliverable path."""
    parent = os.path.dirname(dst)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copyfile(src, dst)
    return dst


def verify_copy(src, dst):
    """The copy must be byte-identical to the committed image."""
    if sha256_of(src) != sha256_of(dst):
        raise SystemExit("entry.png copy failed checksum")
    if file_size(src) != file_size(dst):
        raise SystemExit("entry.png copy size mismatch")


def report(dst):
    """Print the deliverable checksum and size for the grade log."""
    print("sha256 %s" % sha256_of(dst))
    print("bytes %d" % file_size(dst))


def main(argv=None):
    """Copy entry.png into MAKEFUN_OUTPUT_DIR and report its checksum."""
    src = source_path()
    if not os.path.isfile(src):
        raise SystemExit("committed entry.png not found next to main.py "
                         "(run gen.py at build time first)")
    dst = output_path()
    copy_entry(src, dst)
    verify_copy(src, dst)
    print("copied %s -> %s" % (src, dst))
    report(dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
