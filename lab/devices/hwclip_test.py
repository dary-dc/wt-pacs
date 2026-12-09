#!/usr/bin/env python3
"""hwclip.py's reading of protocol A (docs/design/us-element.md §5 on claude/us-element) on made-up rows and log lines."""
import copy
import json
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import hwclip

failures = []


def check(ok, claim):
    print(f"{'PASS' if ok else 'FAIL'} {claim}")
    if not ok:
        failures.append(claim)


def paced(out_ms, fed_ms=None):
    return dict(periodMs=31.25, fedMs=fed_ms or [0.0] * len(out_ms), outMs=out_ms)


def run(round_, k, acceleration, start, exact=True, late_ms=10.0, judged=True):
    frames = [dict(i=i, format="RGBA" if acceleration != "prefer-software" else "I420", ms=5.0 + i, chroma=0, judged=judged,
                   exact=exact if judged else None) for i in range(4)]
    return dict(clip="c", form="V", round=round_, run=k, acceleration=acceleration, wallStart=start, wallEnd=start + 900,
                frames=frames, paced=paced([10.0, late_ms, 10.0, 10.0]))


def rounds(n=2, **kw):
    order = ["prefer-hardware", "prefer-software", "prefer-software", "prefer-hardware"]
    return [run(r, k, a, 10_000 * r + 1000 * k, **kw) for r in range(n) for k, a in enumerate(order)]


def log(names_at):
    return [f"  {ms / 1000:.3f}  123  456 I CCodec  : setting up '{name}'" for ms, name in names_at]


def main():
    """Claims, each a reading the protocol fixes."""
    hw_log = log([(10_000 * r + 1000 * k + 100, "c2.qti.av1.decoder") for r in range(2) for k in (0, 3)]
                 + [(10_000 * r + 1000 * k + 100, "c2.android.av1.decoder") for r in range(2) for k in (1, 2)])
    v = hwclip.verdict(rounds(), hw_log)
    check(v["hardwareRounds"] == 2 and v["verdict"] == "yes", f"hardware named in both prefer-hardware runs, exact, on time: yes ({v['verdict']})")
    check(v["hardwareArm"]["decoders"] == ["c2.qti.av1.decoder"], "each run owns only the log lines inside its wall-clock span")

    mixed = hw_log + log([(3_100, "c2.android.av1.decoder")])
    check(hwclip.verdict(rounds(), mixed)["hardwareRounds"] == 1, "a software name in a prefer-hardware run makes its round not hardware")
    one = [line for line in hw_log if not line.strip().startswith("13.100")]
    check(hwclip.verdict(rounds(), one)["hardwareRounds"] == 1, "a prefer-hardware run that names no decoder makes its round not hardware")
    check(hwclip.verdict(rounds(), [])["verdict"] == "no hardware round", "no log, no hardware round")

    off = rounds()
    off[0]["frames"][2]["exact"] = False
    check(hwclip.verdict(off, hw_log)["verdict"].startswith("not exact: 1 of"), "one judged frame off: not exact, with the count")
    check(hwclip.verdict(rounds(judged=False), hw_log)["verdict"].startswith("unresolved"), "no frame judged: unresolved")

    slow = rounds(late_ms=62.6)
    v = hwclip.verdict(slow, hw_log)
    check(v["verdict"] == "exact but slow" and v["hardwareArm"]["late"] == 4, f"output past two periods is late ({v['hardwareArm']['late']} late)")
    on_time = hwclip.verdict(rounds(late_ms=62.5), hw_log)
    check(on_time["hardwareArm"]["late"] == 0, "output exactly at its due time is not late")
    first = rounds()
    for r in first:
        r["paced"]["outMs"][0] = 500.0
    check(hwclip.verdict(first, hw_log)["hardwareArm"]["late"] == 0, "the run's first frame is left out of the late count")
    fed = rounds()
    fed[0]["paced"]["fedMs"][1] = 31.3
    v = hwclip.verdict(fed, hw_log)
    check(v["hardwareArm"]["fedLate"] == 1 and v["hardwareArm"]["late"] == 1, "a frame fed more than a period late is late and counted apart")
    missing = rounds()
    missing[0]["paced"]["outMs"][2] = None
    check(hwclip.verdict(missing, hw_log)["hardwareArm"]["late"] == 1, "a frame never output is late")
    check(hwclip.verdict(rounds(), hw_log)["hardwareArm"]["paced"] == 2 * 2 * 3, "the n is the hardware runs' paced frames, after each run's first")

    v = hwclip.verdict(copy.deepcopy(rounds()), hw_log)["hardwareArm"]
    check(v["firstDecodeMs"]["median"] == 5.0 and v["decodeMs"]["n"] == 4 * 3, "the first decode reported apart from the others")
    chroma = rounds()
    chroma[1]["frames"][0]["chroma"] = 3
    check(hwclip.verdict(chroma, hw_log)["software"]["largestChromaStep"] == 3, "chroma off mid-grey counted with its largest step")

    late_rounds = rounds()
    for r in late_rounds:
        r["paced"] = paced([10.0] * 51)
    hw_runs = [r for r in late_rounds if r["acceleration"] != "prefer-software"]
    for r in hw_runs[:2]:
        r["paced"]["outMs"][5] = 99.0
    v = hwclip.verdict(late_rounds, hw_log)
    check(v["hardwareArm"]["paced"] == 200 and v["verdict"] == "yes", f"2 late of 200 is within 1 %: yes ({v['verdict']})")
    hw_runs[2]["paced"]["outMs"][5] = 99.0
    check(hwclip.verdict(late_rounds, hw_log)["verdict"] == "exact but slow", "3 late of 200 is past 1 %: exact but slow")

    only_first = [line for line in hw_log if float(line.split()[0]) < 10] + log([(10_000 + 1000 * k + 100, "c2.android.av1.decoder") for k in range(4)])
    bad_second = rounds()
    for r in bad_second[4:]:
        for f in r["frames"]:
            f["exact"] = False
    v = hwclip.verdict(bad_second, only_first)
    check(v["hardwareRounds"] == 1 and v["hardwareArm"]["runs"] == 2 and v["verdict"] == "yes",
          f"one round hardware: the other round is left out, its frames off do not count ({v['verdict']})")
    omx = log([(10_000 * r + 1000 * k + 100, "OMX.google.av1.decoder") for r in range(2) for k in range(4)])
    check(hwclip.verdict(rounds(), omx)["hardwareRounds"] == 0, "OMX.google.* is software")

    for kind, mark in (("missing", dict(missing=True)), ("unread", dict(error=dict(name="TypeError", message="m")))):
        lost = rounds()
        lost[1]["frames"][3] = dict(i=3, **mark)
        v = hwclip.verdict(lost, hw_log)
        check(v["software"][kind] == 1 and v["verdict"].startswith("incomplete"), f"a {kind} frame, on either arm: counted, and no yes ({v['verdict']})")

    expanded = rounds()
    for r in expanded:
        if r["acceleration"] != "prefer-software":
            for f in r["frames"]:
                f.update(exact=False, limitedRange=True)
    v = hwclip.verdict(expanded, hw_log)
    check(v["verdict"].startswith("read as limited range: 16 of 16"), f"every off frame off by the range expansion is told apart ({v['verdict']})")
    expanded[0]["frames"][0]["limitedRange"] = False
    check(hwclip.verdict(expanded, hw_log)["verdict"].startswith("not exact: 16 of 16 judged frames off (15 by"), "one frame off otherwise: not exact, the expansion counted")

    keyed = rounds()
    for r in keyed:
        for f in r["frames"]:
            f["key"] = f["i"] % 2 == 0
        r["paced"]["keys"] = [k % 4 % 2 == 0 for k in range(4)]
    check(hwclip.verdict(keyed, hw_log)["hardwareArm"]["keysAsExactness"], "paced key marks as the exactness pass's: held")
    keyed[0]["paced"]["keys"] = [True, False, False, False]
    check(not hwclip.verdict(keyed, hw_log)["hardwareArm"]["keysAsExactness"], "a paced key mark unlike the exactness pass's: caught")
    cell_c_claims()
    sampler_claims()
    codec_claims()
    fresh_claims()
    print(f"hwclip: {'every claim holds' if not failures else f'{len(failures)} claims fail'}")
    sys.exit(1 if failures else 0)


ACCELERATION = dict(copy="prefer-hardware", frame="prefer-hardware", software="prefer-software")
# CPU seconds a run, by arm and its first or second run of the round: 4 frames drawn, so 0.004 s is 1 ms a frame.
CPU = dict(copy=(0.004, 0.012), frame=(0.008, 0.016), software=(0.040, 0.044))


def cell_c_rows(drawn=4, work_ms=1.0, copied=100, cpu=CPU, software_copied=None):
    """Cell C on made-up rows: one clip, a check run a draw and one round of cine runs (each arm twice), 4 frames each, CPU and PSS marks."""
    rows = [dict(kind="env"), dict(kind="end")]
    for k, draw in enumerate(hwclip.ARMS):
        rows.append(dict(kind="run", clip="c", form="L", round=0, run=k, draw=draw, pass_="check", acceleration=ACCELERATION[draw],
                         config=dict(hardwareAcceleration=ACCELERATION[draw]), frames=[dict(i=i, judged=True, exact=True) for i in range(4)]))
    seen = []
    for k, draw in enumerate(hwclip.mirrored(hwclip.ARMS, 0)):
        at = dict(clip="c", form="V", round=0, run=k)
        out = [10.0] * drawn + [None] * (4 - drawn)
        rows.append(dict(kind="run", draw=draw, pass_="cine", acceleration=ACCELERATION[draw], config=dict(hardwareAcceleration=ACCELERATION[draw]),
                         wallStart=1000 * k, wallEnd=1000 * k + 900,
                         cine=dict(periodMs=31.25, fedMs=[0.0] * 4, outMs=out, workMs=[work_ms] * 4, copied=[0 if draw == "frame" else software_copied if draw == "software" and software_copied is not None else copied] * 4),
                         **at))
        rows += [dict(kind="mark", at="start", pssKb=100 * 1024, **at),
                 dict(kind="mark", at="end", cpuS={"renderer/DedicatedWorker": cpu[draw][seen.count(draw)], "codec/HwBinder": 0.0 if draw == "software" else 0.004}, peakPssKb=164 * 1024,
                      peakPssKbByKind=dict(gpu=64 * 1024, renderer=100 * 1024), **at),
                 dict(kind="mark", at="after", afterCollectionPssKb=110 * 1024, afterPssKbByKind=dict(gpu=10 * 1024, renderer=100 * 1024),
                      collected=True, **at)]
        rows[-3]["pssKbByKind"] = dict(renderer=100 * 1024)
        seen.append(draw)
    for r in rows:
        if "pass_" in r:
            r["pass"] = r.pop("pass_")
    return rows


def cell_c_claims():
    """Cell C's reading on made-up rows."""
    d = hwclip.cell_c(cell_c_rows(), [])["draws"]
    check(d["copy"]["exact"] == 4 and d["frame"]["judged"] == 4, "the check pass's frames counted by draw")
    check(all(d[a]["runs"] == 2 for a in hwclip.ARMS) and d["copy"]["paced"] == 6, "two cine runs an arm, each frame after its first counted")
    check(d["copy"]["pssPeakMiB"]["median"] == 64.0 and d["copy"]["pssAfterMiB"]["median"] == 10.0, "PSS growth from the run's start: peak and after the collection")
    check(d["copy"]["pssPeakMiBByKind"]["gpu"]["median"] == 64.0 and d["copy"]["pssAfterMiBByKind"]["renderer"]["median"] == 0.0,
          "PSS growth by process kind, a kind absent at the start growing from zero")
    check(d["copy"]["cpuMsPerFrame"]["renderer/DedicatedWorker"]["median"] == 2.0, "CPU ms a frame drawn: the thread's seconds over the frames drawn")
    check(d["copy"]["copiedBytes"]["median"] == 100 and d["software"]["copiedBytes"]["median"] == 100 and d["frame"]["copiedBytes"]["high"] == 0,
          "bytes copied in JS, by arm")
    COPIES = "copy and software copy in JS, frame copies nothing"
    ALIKE = "the arms alike but for the decoder: software asked prefer-software, copy and frame the hardware arm's preference"
    whole = hwclip.cell_c(cell_c_rows(), [])
    claims = hwclip.expect_copies(dict(whole, end={}), "software")
    check(claims[COPIES] and claims[ALIKE], "the dry claims on copies and on the arms' decoders hold on rows made so")
    d = hwclip.cell_c(cell_c_rows(drawn=3), [])["draws"]
    check(d["frame"]["late"] == 2 and d["frame"]["cpuMsPerFrame"]["renderer/DedicatedWorker"]["median"] == 4.0,
          f"a frame never drawn is late, and the CPU is shared over the frames drawn ({d['frame']['late']} late)")
    nothing = hwclip.cell_c(cell_c_rows(copied=0), [])
    check(not hwclip.expect_copies(dict(nothing, end={}), "software")[COPIES], "a copy draw that copies nothing fails the dry claim")
    uncopied = hwclip.cell_c(cell_c_rows(software_copied=0), [])
    check(not hwclip.expect_copies(dict(uncopied, end={}), "software")[COPIES], "a software arm that copies nothing fails the dry claim")
    wrong = cell_c_rows()
    for r in wrong:
        if r.get("draw") == "software" and r["kind"] == "run":
            r["config"] = dict(hardwareAcceleration="prefer-hardware")
    check(not hwclip.expect_copies(dict(hwclip.cell_c(wrong, []), end={}), "software")[ALIKE], "a software arm that asked for hardware fails the dry claim")
    p = whole["paired"]
    check(p["copy - software"]["renderer"]["msPerFrame"]["median"] == -8.5 and p["copy - software"]["renderer"]["aaSpread"] == 2.0
          and p["copy - software"]["renderer"]["reading"] == "copy lower",
          f"copy against software paired within the round, each arm's two runs averaged, against the larger A/A spread ({p['copy - software']['renderer']})")
    check(p["frame - copy"]["renderer"]["reading"] == "a tie, inside the A/A spread", "a difference inside the A/A spread is a tie")
    check(p["copy - software"]["codec"]["msPerFrame"]["median"] == 1.0 and p["copy - software"]["total"]["msPerFrame"]["median"] == -7.5,
          f"the codec service counted in the total, its own difference beside ({p['copy - software']['total']})")
    one = [r for r in cell_c_rows() if not (r.get("draw") == "software" and r.get("run") == 3)]
    check(hwclip.cell_c(one, [])["paired"]["copy - software"]["renderer"] == dict(n=0), "a round missing an arm's second run is not paired")


class Device:
    """A browser of made-up processes: pid to kind, and each pid's thread stat lines as /proc prints them."""

    def __init__(self):
        self.kinds, self.lines = {10: "renderer", 20: "gpu"}, {}

    def thread(self, pid, tid, name, ticks, start=1000):
        self.lines.setdefault(pid, {})[tid] = f"{tid} ({name}) S 1 1 1 0 -1 0 0 0 0 0 {ticks} 0 0 0 20 0 1 0 {start} 0 0"

    def processes(self):
        return dict(self.kinds)

    def threads(self, pids):
        return [line for p in pids for line in self.lines.get(p, {}).values()]

    def pss(self, pid):
        return 1024


def sampler_claims():
    """The Sampler's CPU difference on made-up stat lines: per thread, then summed by kind and name."""
    hz = hwclip.os.sysconf("SC_CLK_TCK")
    device = Device()
    device.thread(10, 11, "ThreadPoolForeg", 1000)
    device.thread(10, 12, "ThreadPoolForeg", 0)
    device.thread(20, 21, "VizCompositorTh", 50)
    s = hwclip.Sampler(device)
    s.stop.set()
    s.start()
    del device.lines[10][11]
    device.thread(10, 12, "ThreadPoolForeg", 100)
    device.thread(20, 21, "VizCompositorTh", 80)
    cpu = s.end()["cpuS"]
    check(cpu.get("renderer/ThreadPoolForeg") == round(100 / hz, 2), f"a thread that exits during the run takes none of its sibling's ticks with it ({cpu})")
    check(cpu.get("gpu/VizCompositorTh") == round(30 / hz, 2), "a thread alive throughout counts its ticks since the start")
    s.start()
    device.lines[10] = {}
    device.thread(10, 12, "ThreadPoolForeg", 40, start=2000)
    cpu = s.end()["cpuS"]
    check(cpu.get("renderer/ThreadPoolForeg") == round(40 / hz, 2), f"a thread id reused by a new thread counts from zero ({cpu})")


def codec_claims():
    """The codec service is read beside Chrome, the hardware one included (the S23's `media.hwcodec`): a kind of its own, outside Chrome's PSS total."""
    phone = object.__new__(hwclip.Phone)
    phone.shell = lambda _: "\n".join(["  PID NAME", "  101 com.android.chrome", "  102 com.android.chrome:sandboxed_process0:org.chromium.content.app.SandboxedProcessService0:0",
                                        "  103 com.android.chrome:privileged_process0", "  201 media.swcodec", "  202 vendor.qti.media.c2@1.2-service",
                                        "  203 android.hardware.media.c2@1.2-default-service", "  204 media.hwcodec", "  301 surfaceflinger", "  302 media.extractor"])
    kinds = phone.processes()
    check(kinds == {101: "browser", 102: "renderer", 103: "gpu", 201: "codec", 202: "codec", 203: "codec", 204: "codec"},
          f"Chrome's processes by kind and the codec service's as codec, nothing else ({kinds})")
    device = Device()
    device.kinds[30] = "codec"
    s = hwclip.Sampler(device)
    s.stop.set()
    check(s.start()["pssKb"] == 2048 and s.after()["afterCollectionPssKb"] == 2048, "PSS totals are Chrome's: the codec service's kB beside, not in them")


def fresh_claims():
    """Cell C opens each run in a browser of its own, so no run starts on memory another run left (US-PROTOCOL-COPIES-REVIEW B1)."""
    urls = hwclip.pages("cell=copies&seconds=90", ["a", "b"], 3)
    named = [hwclip.parse_qs(u.split("?")[1]) for u in urls]
    check(len(urls) == 2 * (3 + 6 * 3), f"a page a run: three checks and three rounds of six cines a clip ({len(urls)} pages)")
    check([n["seq"] for n in named] == [[str(i)] for i in range(len(urls))], "each page carries its place in the order")
    rounds = [[n["draw"][0] for n in named if n["clip"] == ["a"] and n["round"] == [str(r)] and n["pass"] == ["cine"]] for r in range(3)]
    check(rounds == [["copy", "frame", "software", "software", "frame", "copy"], ["frame", "software", "copy", "copy", "software", "frame"],
                     ["software", "copy", "frame", "frame", "copy", "software"]],
          f"each arm twice a round, mirrored, the first arm rotated a round ({rounds})")
    check(sorted(n["draw"][0] for n in named if n["clip"] == ["a"] and n["pass"] == ["check"]) == sorted(hwclip.ARMS), "the check pass runs every arm once")
    check(hwclip.pages("seconds=90", ["a"], 3) == [hwclip.pages("seconds=90", ["a"], 3)[0]], "protocol A's other runs stay one page")

    class Browser:
        calls = []

        def close(self):
            self.calls.append("close")

        def open(self, url):
            self.calls.append(url)
            ended.set()

    ended = hwclip.threading.Event()
    b = Browser()
    check(hwclip.visit(b, ["p", "q"], ended) and b.calls == ["close", "p", "close", "q"], f"the browser closed before each page opens ({b.calls})")
    tabs_claims()
    stdin_claim()


class DevTools(BaseHTTPRequestHandler):
    """A browser's DevTools list: the owner's tab, a killed run's restored tab and the page just opened."""
    tabs, calls = {}, []

    def do_GET(self):
        verb, _, tab = self.path.removeprefix("/json/").partition("/")
        self.calls.append(self.path)
        if verb == "close":
            self.tabs.pop(tab, None)
        body = json.dumps([dict(id=k, type="page", url=u) for k, u in self.tabs.items()]).encode() if verb == "list" else b"ok"
        self.send_response(200)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


def tabs_claims():
    server = ThreadingHTTPServer(("127.0.0.1", 0), DevTools)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    hwclip.DEVTOOLS = server.server_address[1]
    owner, killed, new = "https://news.example/", hwclip.ORIGIN + "play.html?seq=3", hwclip.ORIGIN + "play.html?seq=4"
    DevTools.tabs = dict(o=owner, k=killed, n=new)
    hwclip.close_pages()
    check(DevTools.tabs == dict(o=owner), f"closing the browser's pages closes the kit's and leaves the owner's ({DevTools.tabs})")
    DevTools.tabs, DevTools.calls = dict(o=owner, k=killed, n=new), []
    hwclip.front(new, seconds=1)
    check(DevTools.tabs == dict(o=owner, n=new) and "/json/activate/n" in DevTools.calls,
          f"a page just opened is brought to the front and a killed run's tab closed ({DevTools.tabs}, {DevTools.calls})")
    server.shutdown()


def stdin_claim():
    """adb reads its stdin; a line meant for the script's prompt must still be there after an adb call."""
    with tempfile.TemporaryDirectory() as tmp:
        adb = Path(tmp) / "adb"
        adb.write_text("#!/bin/sh\nread -r line\nexit 0\n")
        adb.chmod(0o755)
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import hwclip; p = hwclip.Phone.__new__(hwclip.Phone); p.adb = sys.argv[2]; "
                "p.call('get-state'); print(sys.stdin.readline().strip())")
        r = subprocess.run([sys.executable, "-c", code, str(Path(__file__).parent), str(adb)], input="Enter\n", capture_output=True, text=True)
        check(r.stdout.strip() == "Enter", f"an adb call leaves the caller's stdin alone ({r.stdout.strip()!r}, {r.stderr[-200:]!r})")


if __name__ == "__main__":
    main()
