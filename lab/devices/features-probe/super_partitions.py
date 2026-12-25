"""The logical partitions of an emulator system.img (GPT, then the Android super partition's LP metadata).
Prints: name byte-offset byte-length, one line per extent."""
import struct
import sys

SECTOR = 512
LP_GEOMETRY_MAGIC = 0x616C4467
LP_METADATA_OFFSET = 3 * 4096  # reserved, geometry, backup geometry

f = open(sys.argv[1], "rb")
f.seek(SECTOR)
table_lba, entries, entry_size = struct.unpack_from("<QII", f.read(92), 72)
for i in range(entries):
    f.seek(table_lba * SECTOR + i * entry_size)
    first = struct.unpack_from("<Q", f.read(entry_size), 32)[0]
    if first == 0:
        continue
    base = first * SECTOR
    f.seek(base + 4096)
    if struct.unpack("<I", f.read(4))[0] != LP_GEOMETRY_MAGIC:
        continue
    header = base + LP_METADATA_OFFSET
    f.seek(header)
    head = f.read(128)
    header_size = struct.unpack_from("<I", head, 8)[0]
    part_off, part_n, part_size, ext_off, ext_n, ext_size = struct.unpack_from("<6I", head, 80)
    tables = header + header_size
    f.seek(tables + ext_off)
    extents = [struct.unpack_from("<QIQ", f.read(ext_size)) for _ in range(ext_n)]
    f.seek(tables + part_off)
    for _ in range(part_n):
        entry = f.read(part_size)
        name = entry[:36].rstrip(b"\0").decode()
        first_extent, n_extents = struct.unpack_from("<II", entry, 40)
        for sectors, _, start in extents[first_extent:first_extent + n_extents]:
            print(name, base + start * SECTOR, sectors * SECTOR)
