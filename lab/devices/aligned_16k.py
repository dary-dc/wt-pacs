#!/usr/bin/env python3
"""Fails, naming each library, unless every 64-bit .so given, or inside each APK given, loads on 16 KB pages.

  python3 lab/devices/aligned_16k.py APK|SO...

docs/app/evidence/native-libs-16k-pages.md holds the rules and their source."""

import struct
import sys
import zipfile

PAGE = 0x4000
PT_LOAD, PT_GNU_RELRO = 1, 0x6474E552
PF_W = 2


def segments(elf):
    """(type, flags, vaddr, memsz, align) of each program header, as `readelf -lW` lists them."""
    if elf[:5] != b"\x7fELF\x02":
        return None
    phoff, = struct.unpack_from("<Q", elf, 0x20)
    phentsize, phnum = struct.unpack_from("<HH", elf, 0x36)
    out = []
    for i in range(phnum):
        p_type, flags, _, vaddr, _, _, memsz, align = struct.unpack_from("<IIQQQQQQ", elf, phoff + i * phentsize)
        out.append((p_type, flags, vaddr, memsz, align))
    return out


def faults(elf):
    segs = segments(elf)
    if segs is None:
        return ["not a 64-bit ELF"]
    loads = [s for s in segs if s[0] == PT_LOAD]
    found = [f"LOAD align {hex(s[4])}" for s in loads if s[4] < PAGE]
    for _, _, start, size, _ in (s for s in segs if s[0] == PT_GNU_RELRO):
        # The loader makes read-only the whole 16 KB page holding RELRO's end: no writable byte may share it.
        end = start + size
        page_end = -(-end // PAGE) * PAGE
        if any(flags & PF_W and max(v, end) < min(v + m, page_end) for _, flags, v, m, _ in loads):
            found.append(f"GNU_RELRO ends {hex(end)}, writable data after it on the same 16 KB page")
    return found


def zip_faults(raw, info):
    """An uncompressed library must start on a 16 KB boundary of the APK to be mapped from it."""
    if info.compress_type != zipfile.ZIP_STORED:
        return []
    raw.seek(info.header_offset + 26)
    name_len, extra_len = struct.unpack("<HH", raw.read(4))
    data_start = info.header_offset + 30 + name_len + extra_len
    return [] if data_start % PAGE == 0 else [f"stored at offset {hex(data_start)}, not 16 KB aligned"]


def libraries(path):
    if not path.endswith(".apk"):
        with open(path, "rb") as f:
            yield path, f.read(), []
        return
    with zipfile.ZipFile(path) as apk, open(path, "rb") as raw:
        for info in apk.infolist():
            if info.filename.startswith(("lib/arm64-v8a/", "lib/x86_64/")) and info.filename.endswith(".so"):
                yield f"{path}:{info.filename}", apk.read(info), zip_faults(raw, info)


def main(paths):
    bad = 0
    for path in paths:
        for name, elf, packed in libraries(path):
            found = faults(elf) + packed
            print(("UNALIGNED " if found else "aligned ") + name + ("".join("; " + f for f in found)))
            bad += bool(found)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
