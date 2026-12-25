#!/usr/bin/env python3
"""aligned_16k's claims: a library with any LOAD segment aligned below 16 KB fails by its name; a GNU_RELRO that ends
inside a 16 KB page shared with writable data fails, one that ends at its LOAD's end passes; inside an APK, an
uncompressed library stored off a 16 KB boundary fails, and a compressed one is not held to it; the exit status is 1
when any library fails. Run: python3 lab/devices/aligned_16k_test.py"""

import os
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import aligned_16k  # noqa: E402

failed = 0


def check(ok, what):
    global failed
    print(("ok: " if ok else "FAIL: ") + what)
    failed += not ok


def elf(*segs):
    """A 64-bit ELF holding only its header and these (type, vaddr, memsz, align) program headers."""
    head = bytearray(64)
    head[:5] = b"\x7fELF\x02"
    struct.pack_into("<Q", head, 0x20, 64)
    struct.pack_into("<HH", head, 0x36, 56, len(segs))
    return bytes(head) + b"".join(struct.pack("<IIQQQQQQ", t, 0, 0, v, v, m, m, a) for t, v, m, a in segs)


LOAD, RELRO = aligned_16k.PT_LOAD, aligned_16k.PT_GNU_RELRO
GOOD = elf((LOAD, 0, 0x500, 0x4000), (LOAD, 0x4000, 0x200, 0x4000))

check(aligned_16k.faults(GOOD) == [], "every LOAD at 16 KB passes")
check(aligned_16k.faults(elf((LOAD, 0, 0x500, 0x4000), (LOAD, 0x4000, 0x200, 0x1000))) == ["LOAD align 0x1000"],
      "one LOAD at 4 KB fails")
check(aligned_16k.faults(elf((LOAD, 0, 0x500, 0x10000))) == [], "a LOAD at 64 KB passes")
check(len(aligned_16k.faults(elf((LOAD, 0xFE60, 0x1B0, 0x4000), (RELRO, 0xFE60, 0x100, 1)))) == 1,
      "GNU_RELRO ending mid-page with writable data after it fails")
check(aligned_16k.faults(elf((LOAD, 0xFE60, 0x1B0, 0x4000), (RELRO, 0xFE60, 0x1A0, 1))) == [],
      "GNU_RELRO ending on a 16 KB page passes")
check(aligned_16k.faults(elf((LOAD, 0x4680, 0x980, 0x4000), (RELRO, 0x4680, 0x980, 1))) == [],
      "GNU_RELRO filling the rest of its LOAD passes")
check(aligned_16k.faults(b"\x7fELF\x01" + bytes(60)) == ["not a 64-bit ELF"], "a 32-bit library is named, not passed")


def apk(path, entries):
    """entries: (name, data, stored, pad_to_16k)."""
    with zipfile.ZipFile(path, "w") as z:
        for name, data, stored, pad in entries:
            info = zipfile.ZipInfo(name)
            info.compress_type = zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED
            if pad:
                offset = z.fp.tell() + 30 + len(name)
                need = (-offset - 4) % 0x4000
                info.extra = struct.pack("<HH", 0xD935, need) + bytes(need)
            z.writestr(info, data)


with tempfile.TemporaryDirectory() as tmp:
    good, off, packed = (os.path.join(tmp, n) for n in ("good.apk", "off.apk", "packed.apk"))
    apk(good, [("lib/arm64-v8a/liba.so", GOOD, True, True), ("lib/x86_64/libb.so", GOOD, True, True)])
    apk(off, [("lib/arm64-v8a/liba.so", GOOD, True, False)])
    apk(packed, [("lib/arm64-v8a/liba.so", GOOD, False, False), ("lib/armeabi-v7a/libc.so", b"x", False, False)])
    run = lambda *p: subprocess.run([sys.executable, "-I", str(HERE / "aligned_16k.py"), *p], capture_output=True, text=True)

    r = run(good)
    check(r.returncode == 0 and r.stdout.count("aligned ") == 2, "an APK of aligned libraries stored on 16 KB passes")
    r = run(off)
    check(r.returncode == 1 and "UNALIGNED " in r.stdout and "liba.so" in r.stdout and "stored at offset" in r.stdout,
          "an uncompressed library stored off 16 KB fails by name")
    r = run(packed)
    check(r.returncode == 0 and "libc.so" not in r.stdout, "a compressed library passes; 32-bit ABIs are not read")
    bad_so = os.path.join(tmp, "libbad.so")
    Path(bad_so).write_bytes(elf((LOAD, 0, 0x500, 0x1000)))
    r = run(good, bad_so)
    check(r.returncode == 1 and "UNALIGNED " + bad_so in r.stdout, "one bad library among good ones fails the run")

sys.exit(1 if failed else 0)
