#!/usr/bin/env python3
"""Between the store's two browser processes: the frame files of the chosen frames replaced by fresh copies written
with O_DIRECT, so nothing of them is cached (docs/adr/disk-access.md's cold lever), and every frame file's pages in
memory counted. docs/client/evidence/cache-options.md §7

    direct.py PROFILE BYTES FRAMES COLD,...   prints {"frames": {index: {"cold": bool, "resident_before", "resident_after", "pages"}}}
"""
import ctypes
import json
import mmap
import os
import sys

BLOCK = 4096
libc = ctypes.CDLL(None, use_errno=True)
libc.mmap.restype = ctypes.c_void_p
libc.mmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_long]
libc.mincore.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_char_p]
libc.munmap.argtypes = [ctypes.c_void_p, ctypes.c_size_t]


def resident(path):
    """Pages of the file in the page cache, by mincore(2) on a mapping that reads nothing."""
    size = os.path.getsize(path)
    fd = os.open(path, os.O_RDONLY)
    try:
        at = libc.mmap(None, size, mmap.PROT_READ, mmap.MAP_SHARED, fd, 0)
        pages = (size + BLOCK - 1) // BLOCK
        vec = ctypes.create_string_buffer(pages)
        if libc.mincore(at, size, vec) != 0:
            raise OSError(ctypes.get_errno(), "mincore")
        libc.munmap(at, size)
        return sum(b & 1 for b in vec.raw), pages
    finally:
        os.close(fd)


def first_word(path):
    """The file's first 4 bytes, read past the page cache so the reading caches nothing."""
    buf = mmap.mmap(-1, BLOCK)
    fd = os.open(path, os.O_RDONLY | os.O_DIRECT)
    try:
        os.readv(fd, [buf])
    finally:
        os.close(fd)
    return int.from_bytes(buf[:4], "little")


def copy_direct(path):
    """A fresh inode holding the same bytes, written and read with O_DIRECT, renamed over the file."""
    size = os.path.getsize(path)
    span = (size + BLOCK - 1) // BLOCK * BLOCK
    buf = mmap.mmap(-1, span)
    src = os.open(path, os.O_RDONLY | os.O_DIRECT)
    try:
        assert os.readv(src, [buf]) == size
    finally:
        os.close(src)
    fresh = path + ".direct"
    dst = os.open(fresh, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_DIRECT, 0o600)
    try:
        assert os.writev(dst, [buf]) == span
        os.ftruncate(dst, size)
        os.fsync(dst)
    finally:
        os.close(dst)
    os.rename(fresh, path)


def word_of(i):
    """frameOf's first word in page.js for frame i."""
    x = (0x9E3779B9 ^ (i + 1)) & 0xFFFFFFFF
    return (x * 1664525 + 1013904223) & 0xFFFFFFFF


def main():
    profile, size, frames, cold = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), {int(c) for c in sys.argv[4].split(",") if c}
    index = {word_of(i): i for i in range(frames)}
    files = {}
    for root, _, names in os.walk(os.path.join(profile, "Default", "File System")):
        for n in names:
            p = os.path.join(root, n)
            if os.path.getsize(p) == size + 8 and first_word(p) in index:
                files[index[first_word(p)]] = p
    assert len(files) == frames, f"{len(files)} of {frames} frame files found"
    out = {}
    for i, p in sorted(files.items()):
        before, pages = resident(p)
        if i in cold:
            copy_direct(p)
        out[i] = {"cold": i in cold, "resident_before": before, "resident_after": resident(p)[0], "pages": pages}
    print(json.dumps({"frames": out}))


main()
