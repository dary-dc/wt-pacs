#!/usr/bin/env python3
"""lab/host/h3.py: S serves each frame's own bytes, alone and in order, with a manifest that names them; the MP4's samples are
found where the element writer puts them; the job refuses a taken port and bad arguments; the config carries the protocol's tuning."""
import hashlib
import json
import os
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import h3  # noqa: E402


def sbnd(path, frames, meta):
    m = json.dumps(meta).encode()
    out = bytearray(struct.pack("<4sIII", b"SBND", 1, len(m), len(frames)))
    at = 16 + 12 * len(frames) + len(m)
    for f in frames:
        out += struct.pack("<QI", at, len(f))
        at += len(f)
    path.write_bytes(bytes(out + m + b"".join(frames)))


def box(kind, body):
    return struct.pack(">I4s", 8 + len(body), kind) + body


def test_each_frame_served_as_its_own_bytes():
    """`f/NNN` is frame N's bytes, `all` every frame in order, and the manifest's offsets and hashes point at them."""
    frames = [os.urandom(n) for n in (1000, 17, 4096, 1)]
    with tempfile.TemporaryDirectory() as d:
        studies, out = Path(d, "studies"), Path(d, "out")
        studies.mkdir()
        sbnd(studies / "s1.sbnd", frames, {"frameCount": 4, "codec": "htj2k"})
        m = h3.content(["s1"], studies, out)["s1"]
        target = out / "h3/data/s1"
        whole = (target / "all").read_bytes()
        assert whole == b"".join(frames)
        assert m["bytes"] == len(whole) and m["allSha256"] == hashlib.sha256(whole).hexdigest()
        for i, f in enumerate(frames):
            assert (target / f"f/{i:03d}").read_bytes() == f
            e = m["frames"][i]
            assert whole[e["offset"]:e["offset"] + e["length"]] == f and e["sha256"] == hashlib.sha256(f).hexdigest(), (i, e)
        assert json.loads((target / "manifest.json").read_text()) == m


def test_mp4_samples_are_each_mdat_payload():
    """The MP4 beside a series is served whole, and each fragment's mdat payload is a sample with its end offset and hash."""
    samples = [b"one", b"second sample", b"3"]
    mp4 = box(b"ftyp", b"iso6") + box(b"moov", b"x" * 40) + b"".join(box(b"moof", b"m" * 9) + box(b"mdat", s) for s in samples)
    with tempfile.TemporaryDirectory() as d:
        studies, out = Path(d, "studies"), Path(d, "out")
        studies.mkdir()
        sbnd(studies / "v.sbnd", [b"a", b"b", b"c"], {"frameCount": 3, "codec": "av1"})
        (studies / "v.mp4").write_bytes(mp4)
        (studies / "v.mp4.json").write_text('{"codecs": "av01.0.08M.08"}')
        m = h3.content(["v"], studies, out)["v"]["mp4"]
        assert (out / "h3/data/v/v.mp4").read_bytes() == mp4
        assert [mp4[s["end"] - s["length"]:s["end"]] for s in m["samples"]] == samples
        assert m["samples"][1]["sha256"] == hashlib.sha256(b"second sample").hexdigest()
        assert m["overFrames"] == len(mp4) - sum(map(len, samples)) and m["codecs"] == "av01.0.08M.08"


def test_mp4_from_the_data_directory():
    """A series placed in STUDIES takes its MP4 from lab/host/h3-data, where the build left it."""
    with tempfile.TemporaryDirectory() as d:
        studies, data, out = Path(d, "studies"), Path(d, "data"), Path(d, "out")
        studies.mkdir(), data.mkdir()
        sbnd(studies / "v.sbnd", [b"a"], {"frameCount": 1, "codec": "av1"})
        (data / "v.mp4").write_bytes(box(b"moof", b"m") + box(b"mdat", b"a"))
        saved, h3.DATA = h3.DATA, data
        try:
            assert h3.content(["v"], studies, out)["v"]["mp4"]["samples"][0]["length"] == 1
        finally:
            h3.DATA = saved


def test_a_box_overrunning_the_file_is_refused():
    """A truncated MP4 is an error, never a short sample list."""
    try:
        h3.mp4_samples(box(b"moof", b"m") + struct.pack(">I4s", 100, b"mdat") + b"short")
    except ValueError:
        return
    raise AssertionError("an overrunning mdat was read")


def test_refusals():
    """No server starts on a taken 4434, and the arguments are checked before anything is read."""
    taken = lambda *a, **k: type("R", (), {"stdout": "udp UNCONN 0 0 0.0.0.0:4434 0.0.0.0:*\n"})()
    free = lambda *a, **k: type("R", (), {"stdout": ""})()
    assert h3.port_taken(taken) and not h3.port_taken(free)
    saved, h3.port_taken = h3.port_taken, lambda: True
    try:
        assert h3.serve(10, ["s1"], {}) == 3
    finally:
        h3.port_taken = saved
    for bad in ([], ["10"], ["0", "s1"], ["3001", "s1"], ["10", "../x"], ["ten", "s1"]):
        assert h3.main(bad, {}) == 2, bad


def test_config_is_the_protocols():
    """The tuning §8.1 sets, each line present."""
    for line in ("http3_stream_buffer_size 4m;", "quic_gso on;", "ssl_early_data off;", "listen 4434 quic reuseport;",
                 "listen 4434 ssl;", "http2 on;", "add_header Alt-Svc 'h3=\":4434\"; ma=86400' always;",
                 "add_header Cache-Control no-store always;", "add_header Access-Control-Expose-Headers Content-Range always;"):
        assert line in h3.CONFIG, line


def test_phone_config():
    """The phone's S: the protocol's tuning kept, `workers` workers, the migration line's level logged, each GET's address."""
    for workers in (1, 2):
        conf = h3.phone_config(workers)
        assert f"worker_processes {workers};" in conf and "worker_processes auto;" not in conf
        assert "error_log /results/error.log info;" in conf
        assert '"$http_range" $remote_addr $remote_port\';' in conf
        for line in ("http3_stream_buffer_size 4m;", "quic_gso on;", "ssl_early_data off;", "listen 4434 quic reuseport;"):
            assert line in conf, line
    for bad in (["phone"], ["phone", "10", "3", "s1"], ["phone", "10", "1"], ["phone", "ten", "1", "s1"]):
        assert h3.main(bad, {}) == 2, bad


def test_addresses_labelled_across_both_logs():
    """One address one label in both logs, v4 and v6, a port kept; a clock or a version is not an address."""
    access = '1796.1 HTTP/3.0 206 10 0.001 "GET /f/000?tag=r0&g=1" "bytes=0-" 203.0.113.9 50001\n' \
             '1797.2 HTTP/3.0 206 10 0.001 "GET /f/001?tag=r0&g=2" "bytes=0-" 2001:db8::7 50002\n'
    error = "2026/12/21 15:43:12 [info] 7#7: *3 quic migrated to path seq:1 addr:[2001:db8::7]:50002 nginx/1.29.8\n" \
            "2026/12/21 15:43:13 [info] 7#7: *3 client 203.0.113.9:50001 closed\n"
    a, e = h3.labelled([access, error])
    assert "203.0.113.9" not in a + e and "2001:db8" not in a + e
    assert a.split("\n")[0].endswith("remote-1 50001") and a.split("\n")[1].endswith("remote-2 50002")
    assert "addr:[remote-2]:50002" in e and "client remote-1:50001" in e
    assert "15:43:12" in e and "nginx/1.29.8" in e


def test_a_long_log_is_cut_at_a_line():
    """The log's tail starts at a line, so no address is cut in two and left unlabelled."""
    line = b"1796.1 HTTP/3.0 206 10 0.001 \"GET /f/000\" \"bytes=0-\" 198.51.100.23 50001\n"
    data = line * (h3.LOG_BYTES // len(line) + 3)
    cut = h3.tail(data)
    assert len(cut) <= h3.LOG_BYTES and cut.startswith(b"1796.1 ") and cut.endswith(b"\n")
    assert "198.51.100.23" not in h3.labelled([cut.decode()])[0]


def test_phone_logs_written_labelled():
    """In phone mode both logs reach the results labelled; the host's own runs keep the access log as it is."""
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as d:
        logs, results = Path(d, "logs"), Path(d, "results")
        logs.mkdir()
        results.mkdir()
        Path(logs, "access.log").write_text('1.0 HTTP/3.0 206 1 0.0 "GET /x" "-" 192.0.2.4 4000\n')
        Path(logs, "error.log").write_text("2026/12/21 15:00:00 [info] 1#1: *1 quic migrated to path seq:1 addr:192.0.2.4:4001\n")
        h3.write_logs(logs, results, phone=True)
        both = Path(results, "access.log").read_text() + Path(results, "error.log").read_text()
        assert "192.0.2.4" not in both and both.count("remote-1") == 2
        h3.write_logs(logs, results, phone=False)
        assert "192.0.2.4" in Path(results, "access.log").read_text()


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print(f"ok {name}")
