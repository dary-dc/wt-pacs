"""The checks of docs/native/evidence/paint-under-page.md §Protocol over ios/under.sh's or android/under.sh's OUT: each
visit's, and whether each mutant was caught. Prints one line a visit and writes OUT/verdict.json.
  python3 -I lab/viewer-shell/ios/under_verdict.py OUT"""
import json
import struct
import sys
import zlib
from pathlib import Path

# iOS's status bar and home indicator, points: the system draws over both, so the picture is compared between them.
# Android's app hides its bars and reports in pixels what they still cover.
TOP_PT, BOTTOM_PT = 62, 40
# Around a control, CSS px: its shadow and the slider thumb's overhang.
MARGIN = 6
SAME, DRAWN = 2, 16
# 12 moves of 16 CSS px, a slice each 8 px.
SCROLLED = 12 * 16 // 8


def bmp(path):
    """Width, height and RGB bytes top-down of a 24- or 32-bit uncompressed or bitfield BMP."""
    data = path.read_bytes()
    offset, = struct.unpack_from("<I", data, 10)
    width, height, _, bits, compression = struct.unpack_from("<iiHHI", data, 18)
    if bits not in (24, 32) or compression not in (0, 3):
        raise ValueError(f"{path.name}: {bits}-bit BMP, compression {compression}")
    step, stride = bits // 8, (width * bits // 8 + 3) & ~3
    rgb = bytearray()
    for r in range(abs(height)):
        start = offset + (abs(height) - 1 - r if height > 0 else r) * stride
        row = data[start:start + width * step]
        rgb += bytes(c for i in range(0, len(row), step) for c in (row[i + 2], row[i + 1], row[i]))
    return width, abs(height), bytes(rgb)


def screencap(path):
    """Width, height and RGB bytes of `adb exec-out screencap`'s raw RGBA_8888, after its 12- or 16-byte header."""
    data = path.read_bytes()
    width, height, fmt = struct.unpack_from("<III", data)
    start = len(data) - width * height * 4
    if fmt != 1 or start not in (12, 16):
        raise ValueError(f"{path.name}: format {fmt}, header {start} bytes")
    rgb = bytearray(data[start:])
    del rgb[3::4]
    return width, height, bytes(rgb)


def write_png(path, width, height, channels, data):
    """8-bit RGB or RGBA, every row unfiltered, so read_png reads it back without a decoder."""
    chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    stride = width * channels
    raw = b"".join(b"\0" + data[y * stride:(y + 1) * stride] for y in range(height))
    header = struct.pack(">IIBBBBB", width, height, 8, {3: 2, 4: 6}[channels], 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def read_png(path):
    """Width, height, channels and bytes of a PNG as write_png writes it."""
    data, pos, idat = path.read_bytes(), 8, b""
    while pos < len(data):
        length, kind = struct.unpack_from(">I4s", data, pos)
        body = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            width, height, depth, colour = struct.unpack_from(">IIBB", body)
        elif kind == b"IDAT":
            idat += body
        pos += 12 + length
    channels = {2: 3, 6: 4}[colour]
    raw, stride = zlib.decompress(idat), width * channels + 1
    if depth != 8 or any(raw[y * stride] for y in range(height)):
        raise ValueError(f"{path.name}: not as write_png writes it")
    return width, height, channels, b"".join(raw[y * stride + 1:(y + 1) * stride] for y in range(height))


def keep_as_png(shots):
    """Each screen and the painter's read-back beside it, as lossless PNG in place of the BMP and the raw RGBA."""
    for shot in sorted([*shots.glob("*.bmp"), *shots.glob("*.raw")]):
        w, h, rgb = bmp(shot) if shot.suffix == ".bmp" else screencap(shot)
        write_png(shot.with_suffix(".png"), w, h, 3, rgb)
        shot.unlink()
        painted = shot.with_suffix(".rgba")
        if painted.exists() and painted.stat().st_size == w * h * 4:
            write_png(shot.with_name(shot.stem + "-readback.png"), w, h, 4, painted.read_bytes())
            painted.unlink()


def compare(stem, mark, page, bars):
    """The screen against the painter's read-back: outside the controls the picture shows through, inside them it does not."""
    shot, painted = Path(f"{stem}-{mark}.png"), Path(f"{stem}-{mark}-readback.png")
    if not shot.exists() or not painted.exists():
        return {"error": "no shot" if not shot.exists() else "no read-back"}
    w, h, _, rgb = read_png(shot)
    pw, ph, _, rgba = read_png(painted)
    if (pw, ph) != (w, h):
        return {"error": f"screen {w}x{h}, read-back {pw}x{ph}"}
    c = page["controls"]
    scale = w / c["innerWidth"]
    boxes = {k: [round((c[k]["left"] - MARGIN) * scale), round((c[k]["top"] - MARGIN) * scale),
                 round((c[k]["left"] + c[k]["width"] + MARGIN) * scale), round((c[k]["top"] + c[k]["height"] + MARGIN) * scale)]
             for k in ("slice", "finger", "number")}
    inside = lambda x, y, b: b[0] <= x < b[2] and b[1] <= y < b[3]
    out_n = out_same = 0
    drawn = {k: [0, 0] for k in boxes}
    largest = 0
    top, bottom = (bars["top"], bars["bottom"]) if bars else (round(TOP_PT * scale), round(BOTTOM_PT * scale))
    for y in range(top, h - bottom, 2):
        for x in range(0, w, 2):
            diff = max(abs(rgb[3 * (y * w + x) + i] - rgba[4 * (y * w + x) + i]) for i in range(3))
            hit = [k for k, b in boxes.items() if inside(x, y, b)]
            for k in hit:
                drawn[k][0] += 1
                drawn[k][1] += diff > DRAWN
            if not hit:
                out_n += 1
                out_same += diff <= SAME
                largest = max(largest, diff)
    return {"screen": [w, h], "pictureThrough": round(out_same / out_n, 5), "largestDiff": largest,
            "controlsDrawn": {k: round(v[1] / max(v[0], 1), 4) for k, v in drawn.items()}}


def checks(row, out):
    stem = str(out / "shots" / f"{row['runtime']}-{row['round']}-{row['visit']}")
    result = {}
    for mark in ("before", "return"):
        rec = row.get(mark)
        if not isinstance(rec, dict):
            result[mark] = {"error": rec}
            continue
        page, native = rec["page"], rec["native"]
        state, counts = native["state"], native["counts"]
        steps = {s["name"]: s for s in page["steps"]}
        c = {"screen": compare(stem, mark, page, native.get("bars"))}
        if mark == "before":
            c["loaded"] = state["held"] == state["count"] and state["exact"] + state["unchecked"] == state["count"] and not state["failed"]
            s = steps["scroll"]
            c["scroll"] = {"messages": s["messages"], "slices": s["last"], "painted": s["painted"], "differing": s["differing"],
                           "ok": s["messages"] == s["last"] == s["painted"] == SCROLLED and s["differing"] == 0}
        j, asked = steps["jump"], state["count"] * 2 // 3 if mark == "before" else 1
        c["jump"] = {"messages": j["messages"], "to": j["last"], "asked": asked, "painted": j["painted"], "differing": j["differing"],
                     "ok": j["messages"] == j["painted"] == 1 and j["last"] == asked and j["differing"] == 0}
        expected = counts["shows"] - page["unpainted"] + counts["repaints"]
        c["everyShowPainted"] = {"painter": state["painted"], "expected": expected, "ok": state["painted"] == expected}
        scr = c["screen"]
        c["pictureThrough"] = scr.get("pictureThrough", 0) >= 0.99
        c["controlsOver"] = all(v >= 0.05 for v in scr.get("controlsDrawn", {"none": 0}).values())
        if mark == "return":
            r = native.get("repainted") or {}
            c["repainted"] = counts["repaints"] == 1 and r.get("painted") is True and r.get("differing") == 0
            c["neverAway"] = counts["away"] == 0
        c["events"] = native["events"]
        result[mark] = c
    return result


def passed(c):
    keys = ("loaded", "pictureThrough", "controlsOver", "repainted", "neverAway")
    flat = [c.get(k) for k in keys if k in c] + [c[k]["ok"] for k in ("scroll", "jump", "everyShowPainted") if k in c]
    return "error" not in c and all(flat)


def main():
    out = Path(sys.argv[1])
    keep_as_png(out / "shots")
    rows = [json.loads(l) for l in (out / "rows.jsonl").read_text().splitlines() if l.strip()]
    verdict, failures = [], 0
    for row in rows:
        c = checks(row, out)
        ok = {m: passed(v) for m, v in c.items()}
        role = "trial" if row["visit"] == "under" else "mutant"
        if role == "trial":
            state = "passed" if all(ok.values()) else "FAILED"
        elif any("error" in x for x in c.values()):
            state = "NOT RUN"
        else:
            caught = {"opaque": lambda x: not x["pictureThrough"], "drop": lambda x: not x["everyShowPainted"]["ok"]}[row["visit"]]
            state = "killed" if any(caught(x) for x in c.values()) else "SURVIVED"
        failures += state in ("FAILED", "NOT RUN", "SURVIVED")
        verdict.append({"runtime": row["runtime"], "round": row["round"], "visit": row["visit"], "role": role, "state": state, "checks": c})
        failed = [f"{m}.{k}" for m, x in c.items() for k, v in x.items() if v is False or (isinstance(v, dict) and v.get("ok") is False)]
        print(f"{row['runtime']} {row['round']} {row['visit']}: {state}{' ' + ' '.join(failed) if failed else ''}")
    (out / "verdict.json").write_text(json.dumps(verdict, indent=1))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
