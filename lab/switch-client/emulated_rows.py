#!/usr/bin/env python3
"""One line per run of emulated.py, and per cell and arm the counts and medians:
docs/native/evidence/migration-arms-emulated.md §Results reads them.

  emulated_rows.py RUN_DIR...   each a directory holding a cell's run directories (or one run's files)
"""
import re
import struct
import sys
from pathlib import Path
from statistics import median

RATE_BPS = 50e6
INITIAL_WINDOW = 240_000  # the server's default controller, quinn's BBR: 200 datagrams of 1,200 bytes
INITIAL_RTT_S = 0.333
R_S = {"cell": 0.080, "wifi": 0.040}
NEW = {"lost": ("10.2.0.2", "cell"), "appears": ("10.1.0.2", "wifi")}
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def rows(path):
    out = []
    for line in path.read_text().splitlines()[1:]:
        t, event, frame, size, note = (line.split("\t") + [""] * 5)[:5]
        num = lambda v: None if v == "-" else int(v)  # noqa: E731
        out.append((int(t) / 1e6, event, num(frame), num(size), note))
    return sorted(out, key=lambda r: r[0])


def steps(path):
    return [(int(m) / 1e9, int(r) / 1e9, name) for m, r, name in (line.split("\t", 2) for line in
                                                                    path.read_text().splitlines())]


def pcap(path):
    """(realtime s, source, destination:port, UDP payload bytes, long header) per IPv4 datagram on Ethernet."""
    data = path.read_bytes() if path.exists() else b""
    out, at = [], 24
    while at + 16 <= len(data):
        sec, usec, cap, _ = struct.unpack_from("<IIII", data, at)
        pkt = data[at + 16:at + 16 + cap]
        at += 16 + cap
        if len(pkt) >= 42 and pkt[12:14] == b"\x08\x00":
            ihl = (pkt[14] & 15) * 4
            src, dst = ".".join(map(str, pkt[26:30])), ".".join(map(str, pkt[30:34]))
            port, length = struct.unpack_from(">HH", pkt, 14 + ihl + 2)
            long_header = len(pkt) > 14 + ihl + 8 and pkt[14 + ihl + 8] & 0x80
            out.append((sec + usec / 1e6, src, f"{dst}:{port}", length - 8, bool(long_header)))
    return out


def _varint(b, i):
    n = 1 << (b[i] >> 6)
    return int.from_bytes(bytes([b[i] & 0x3F]) + b[i + 1:i + n], "big"), i + n


def _expand_label(secret, label, length):
    from cryptography.hazmat.primitives.hashes import SHA256
    from cryptography.hazmat.primitives.kdf.hkdf import HKDFExpand
    full = b"tls13 " + label
    info = length.to_bytes(2, "big") + bytes([len(full)]) + full + b"\x00"
    return HKDFExpand(SHA256(), length, info).derive(secret)


def server_hello_psk(path):
    """Per client address:port, whether the server's ServerHello carries pre_shared_key (41), i.e. a resumption:
    its Initial decrypted with the keys every observer can derive from the client's first DCID (RFC 9001 §5.2)."""
    import hmac
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    salt = bytes.fromhex("38762cf7f55934b34d179ae6a4c80cadccbb7f0a")
    data, at, dcids, out = (path.read_bytes() if path.exists() else b""), 24, {}, {}
    while at + 16 <= len(data):
        cap = struct.unpack_from("<IIII", data, at)[2]
        pkt = data[at + 16:at + 16 + cap]
        at += 16 + cap
        ihl = (pkt[14] & 15) * 4
        src, dst = ".".join(map(str, pkt[26:30])), ".".join(map(str, pkt[30:34]))
        sport, dport = struct.unpack_from(">HH", pkt, 14 + ihl)
        u = pkt[14 + ihl + 8:]
        if not u or u[0] & 0xB0 != 0x80:  # long header, Initial; the fixed bit may be greased (RFC 9287)
            continue
        dcid = u[6:6 + u[5]]
        client = f"{src}:{sport}" if dport == 4433 else f"{dst}:{dport}"
        if dport == 4433:
            dcids.setdefault(client, dcid)
            continue
        if client not in dcids or client in out:
            continue
        i = 6 + u[5]
        i += 1 + u[i]
        token, i = _varint(u, i)
        length, i = _varint(u, i + token)
        if len(u) < i + length:
            continue
        secret = _expand_label(hmac.new(salt, dcids[client], "sha256").digest(), b"server in", 32)
        key, iv, hp = (_expand_label(secret, b"quic " + k, n) for k, n in ((b"key", 16), (b"iv", 12), (b"hp", 16)))
        mask = Cipher(algorithms.AES(hp), modes.ECB()).encryptor().update(u[i + 4:i + 20])
        first = u[0] ^ (mask[0] & 0x0F)
        pn_len = (first & 3) + 1
        pn = bytes(x ^ m for x, m in zip(u[i:i + pn_len], mask[1:]))
        header = bytes([first]) + u[1:i] + pn
        nonce = bytes(x ^ y for x, y in zip(iv, int.from_bytes(pn, "big").to_bytes(12, "big")))
        plain = AESGCM(key).decrypt(nonce, u[i + pn_len:i + length], header)
        out[client] = 41 in _server_hello_extensions(plain)
    return out


def _server_hello_extensions(frames):
    i, crypto = 0, b""
    while i < len(frames):
        kind = frames[i]
        if kind == 0x06:
            _, j = _varint(frames, i + 1)
            n, j = _varint(frames, j)
            crypto += frames[j:j + n]
            i = j + n
        elif kind in (0x02, 0x03):
            j = i + 1
            for _ in range(2):
                _, j = _varint(frames, j)
            ranges, j = _varint(frames, j)
            _, j = _varint(frames, j)
            for _ in range(2 * ranges):
                _, j = _varint(frames, j)
            if kind == 0x03:
                for _ in range(3):
                    _, j = _varint(frames, j)
            i = j
        else:
            i += 1
    j = 4 + 2 + 32
    j += 1 + crypto[j] + 2 + 1
    end = j + 2 + int.from_bytes(crypto[j:j + 2], "big")
    j += 2
    kinds = []
    while j < end:
        kinds.append(int.from_bytes(crypto[j:j + 2], "big"))
        j += 4 + int.from_bytes(crypto[j + 2:j + 4], "big")
    return kinds


def server_lines(path, real_from, real_to):
    """The server log's lines stamped inside [real_from, real_to], with the stamp in realtime seconds."""
    out = []
    for line in (path.read_text(errors="replace").splitlines() if path.exists() else []):
        line = ANSI.sub("", line)
        m = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:(\d\d\.\d+))Z", line)
        if not m:
            continue
        day = m.group(1)[:16]
        real = _epoch(day) + float(m.group(2))
        if real_from <= real <= real_to:
            out.append((real, line[m.end():].strip()))
    return out


def _epoch(minute):
    import calendar
    import time
    return calendar.timegm(time.strptime(minute, "%Y-%m-%dT%H:%M"))


def one(run, server_log):
    r = rows(run / "rows.tsv")
    st = steps(run / "switch.tsv")
    start, end = st[0], st[-1]
    _, cell, arm, ask, settle = start[2].split()
    kind = "port" if any("port_change" in s[2] for s in st) else cell.split("-")[0]
    out = {"cell": cell if kind != "port" else "port", "run": run.name, "arm": arm, "ask": ask,
           "settle_ms": settle.split("=")[1],
           "end": next((n.split()[0] for t, e, f, b, n in r if e == "end"), "none"),
           "conns": next((n.split("conns=")[1] for t, e, f, b, n in r if e == "end"), "?")}
    switch_steps = [s for s in st if s[2].split()[0] not in ("start", "end", "switched", "port_change")]
    if not switch_steps:
        return out
    first_kind = {"lost": "del_addr", "appears": "new_addr"}.get(kind)
    since_start = switch_steps[0][0] - start[0]  # the client starts after `start`, so its clock reads less
    netlinks = [t for t, e, f, b, n in r if e == "netlink" and n == first_kind and t > since_start - 1.0]
    if not netlinks:
        out["note"] = "no netlink row for the switch"
        return out
    t_sw = netlinks[0]
    to_client = lambda mono: mono - (switch_steps[0][0] - t_sw)  # noqa: E731
    real_to_mono = switch_steps[0][0] - switch_steps[0][1]
    out["S_ms"] = round((switch_steps[1][0] - switch_steps[0][0]) * 1000) if kind == "lost" else 0
    acts = [(t, e, n) for t, e, f, b, n in r if t >= t_sw and e in ("change", "move", "dial", "send_error")]
    change = next((t for t, e, n in acts if e == "change" and "no route" not in n), None)
    action = next((t for t, e, n in acts if e in ("move", "dial")), None)
    out["change_ms"] = _ms(change, t_sw)
    out["action_ms"] = _ms(action, t_sw)
    out["send_error_ms"] = _ms(next((t for t, e, n in acts if e == "send_error"), None), t_sw)
    new_addr, net = NEW.get(kind, ("", "cell"))
    captured = pcap(run / "router.pcap")
    out["resumed"] = ";".join(f"{c}={int(r)}" for c, r in server_hello_psk(run / "router.pcap").items())
    first_new = next((to_client(real + real_to_mono) for real, src, *_ in captured if src == new_addr
                      and to_client(real + real_to_mono) > t_sw - 1), None)
    out["first_new_ms"] = _ms(first_new, t_sw)
    out["bound_early"] = int(arm in ("D1", "E-os", "E-err") and first_new is not None and
                             (action is None or first_new < action - 0.001))
    mig = [line for _, line in server_lines(server_log, start[1], end[1]) if "migration initiated" in line]
    out["server_migrations"] = len(mig)
    out["migrated_to"] = ",".join(sorted({line.split("remote=")[1] for line in mig}))
    timed = waited(r, t_sw)
    if timed is None:
        return out
    frame, t_ask, t_last, size = timed
    out.update(wait_columns(frame, t_ask, t_last, t_sw))
    sent_new = None if first_new is None else first_new - R_S[net] / 2  # the router's capture is one way downstream
    kept = [n for t, e, f, b, n in r if e == "keep" and t >= t_sw]
    if kept and frame in {int(f) for f in re.findall(r"\d+", kept[0].split("frames=")[1])}:
        lo, hi = kept_on_old(size, ask, t_ask - t_sw)
    else:
        lo, hi = predicted(arm, kind, net, size, ask, t_ask, max(t_ask, t_sw), action if arm != "C0" else sent_new)
    out.update(pred_lo_ms=lo, pred_hi_ms=hi,
               inside=int(lo is not None and lo - 5 <= out["wait_ms"] <= hi + 5) if lo is not None else "")
    return out


def waited(r, t_sw):
    """The frame a switch at `t_sw` holds up, with its first ask, last byte and size; None when no frame lands after it.
    docs/transport/evidence/switch-designs.md §7 change 1"""
    asks = {f: t for t, e, f, b, n in reversed(r) if e == "ask" and f is not None}  # the first: NM §5.3's statistic
    first = {f: t for t, e, f, b, n in reversed(r) if e == "first_byte"}
    last = {f: (t, b) for t, e, f, b, n in r if e == "last_byte"}
    if asks:
        frame = min((f for f in asks if f in last and (asks[f] >= t_sw or last[f][0] > t_sw)), default=None)
        t_ask = asks.get(frame)
    else:
        flying = [f for f in last if first.get(f, 1e9) <= t_sw < last[f][0]]
        frame = max(flying, key=lambda f: last[f][0]) if flying else min((f for f in last if last[f][0] > t_sw),
                                                                         default=None)
        t_ask = t_sw
    return None if frame is None else (frame, t_ask, *last[frame])


def wait_columns(frame, t_ask, t_last, t_sw):
    return {"frame": frame, "a_ms": _ms(t_ask, t_sw), "wait_ms": _ms(t_last, max(t_ask, t_sw)),
            "land_ms": _ms(t_last, t_sw)}


def predicted(arm, kind, net, size, ask, t_ask, t_from, t_act):
    """NM §4's cost after the arm's own action, from the action's measured time: (lo, hi) in ms, or (None, None)."""
    if kind == "port":
        return None, None
    rr = R_S[net]
    xfer = size * 8 / RATE_BPS
    paced = size * INITIAL_RTT_S / INITIAL_WINDOW  # a frame inside the reset window, paced at window / initial RTT
    x_lo, x_hi = (xfer if ask == "pace" else 0.0), xfer + paced
    if t_act is None or (kind == "appears" and arm == "E-err"):
        old = R_S["cell"] if kind == "appears" else rr
        return round((old + xfer) * 1000), round((old + xfer + paced) * 1000)
    cost = (2 * rr, 2 * rr) if arm == "D1" else (2 * rr, 3 * rr)
    late = max(0.0, t_ask - t_act)
    before = max(0.0, t_act - t_from)
    lo = before + max(cost[0] - late, rr) + x_lo
    hi = before + max(cost[1] - late, rr) + x_hi
    return round(lo * 1000), round(hi * 1000)


def kept_on_old(size, ask, asked_s):
    """NM §4's make-before-break row: a frame in flight finishes on the old path as if nothing had changed. From the
    switch: a pace's ask, `asked_s` from it, took the old path's whole cost; a fill's frame, anything up to it."""
    xfer = size * 8 / RATE_BPS
    whole = (R_S["cell"] + xfer, R_S["cell"] + xfer + size * INITIAL_RTT_S / INITIAL_WINDOW)
    if ask == "fill":
        return 0, round(whole[1] * 1000)
    return tuple(round(max(0.0, w + asked_s) * 1000) for w in whole)


def _ms(t, origin):
    return "" if t is None else round((t - origin) * 1000)


def cpu_max(cpu_file, mono_from, mono_to):
    worst = 0.0
    for line in (cpu_file.read_text().splitlines() if cpu_file.exists() else []):
        t, *busy = line.split("\t")
        if mono_from <= int(t) / 1e9 <= mono_to + 1:
            worst = max(worst, *map(float, busy))
    return worst


COLS = ["cell", "ask", "run", "arm", "settle_ms", "end", "conns", "S_ms", "change_ms", "action_ms", "send_error_ms",
        "first_new_ms", "bound_early", "server_migrations", "migrated_to", "frame", "a_ms", "wait_ms", "land_ms",
        "pred_lo_ms", "pred_hi_ms", "inside", "cpu_max", "resumed", "note"]


def main():
    lines = []
    for root in map(Path, sys.argv[1:]):
        runs = [p for p in sorted(root.iterdir()) if (p / "rows.tsv").exists()] if not (root / "rows.tsv").exists() \
            else [root]
        for run in runs:
            server_log = run / "server.log" if (run / "server.log").exists() else root / "server.log"
            out = one(run, server_log)
            if run != root:
                out["cell"] = root.name
            st = steps(run / "switch.tsv")
            cpu = next((p / "cpu.tsv" for p in (root, root.parent, root.parent.parent) if (p / "cpu.tsv").exists()),
                       root / "cpu.tsv")
            out["cpu_max"] = f"{cpu_max(cpu, st[0][0], st[-1][0]):.2f}"
            lines.append(out)
    print("\t".join(COLS))
    for out in lines:
        print("\t".join(str(out.get(c, "")) for c in COLS))
    print_summary(lines)


def print_summary(lines):
    print("\n# cell\tarm\truns\tdone\tmoved_or_dialled\tbound_early\tsaturated\tinside\tmedian_action_ms\t"
          "median_wait_ms\tmedian_land_ms\tmedian_pred_lo_hi_ms", file=sys.stderr)
    groups = {}
    for out in lines:
        groups.setdefault((out["cell"], out["arm"]), []).append(out)
    for (cell, arm), runs in sorted(groups.items()):
        num = lambda k: [o[k] for o in runs if isinstance(o.get(k), (int, float))]  # noqa: E731
        moved = sum(1 for o in runs if (o.get("server_migrations") if arm == "C0" else o.get("action_ms") != ""))
        inside = [o["inside"] for o in runs if o.get("inside", "") != "" and float(o["cpu_max"]) <= 0.8]
        med = lambda xs: round(median(xs)) if xs else ""  # noqa: E731
        print(f"{cell}\t{arm}\t{len(runs)}\t{sum(o['end'] == 'done' for o in runs)}\t{moved}\t"
              f"{sum(o.get('bound_early', 0) for o in runs)}\t{sum(float(o['cpu_max']) > 0.8 for o in runs)}\t"
              f"{sum(inside)}/{len(inside)}\t{med(num('action_ms') if arm != 'C0' else num('first_new_ms'))}\t"
              f"{med(num('wait_ms'))}\t{med(num('land_ms'))}\t{med(num('pred_lo_ms'))}-{med(num('pred_hi_ms'))}",
              file=sys.stderr)


if __name__ == "__main__":
    main()
