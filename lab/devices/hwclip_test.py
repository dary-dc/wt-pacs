#!/usr/bin/env python3
"""hwclip.py's reading of protocol A (docs/design/us-element.md §5 on claude/us-element) on made-up rows and log lines."""
import copy
import sys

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
    fresh_claims()
    print(f"hwclip: {'every claim holds' if not failures else f'{len(failures)} claims fail'}")
    sys.exit(1 if failures else 0)


def cell_c_rows(drawn=4, work_ms=1.0, copied=100):
    """Cell C on made-up rows: one clip, a check run and two cine runs a draw, 4 frames each, CPU and PSS marks."""
    rows = [dict(kind="env"), dict(kind="end")]
    for k, draw in enumerate(("copy", "frame")):
        rows.append(dict(kind="run", clip="c", form="L", round=0, run=k, draw=draw, pass_="check", acceleration="prefer-hardware",
                         frames=[dict(i=i, judged=True, exact=True) for i in range(4)]))
    for k, draw in enumerate(("copy", "frame", "frame", "copy")):
        at = dict(clip="c", form="V", round=0, run=k)
        out = [10.0] * drawn + [None] * (4 - drawn)
        rows.append(dict(kind="run", draw=draw, pass_="cine", acceleration="prefer-hardware", wallStart=1000 * k, wallEnd=1000 * k + 900,
                         cine=dict(periodMs=31.25, fedMs=[0.0] * 4, outMs=out, workMs=[work_ms] * 4, copied=[copied if draw == "copy" else 0] * 4),
                         **at))
        rows += [dict(kind="mark", at="start", pssKb=100 * 1024, **at),
                 dict(kind="mark", at="end", cpuS={"renderer/DedicatedWorker": 0.004 * (k + 1)}, peakPssKb=164 * 1024,
                      peakPssKbByKind=dict(gpu=64 * 1024, renderer=100 * 1024), **at),
                 dict(kind="mark", at="after", afterCollectionPssKb=110 * 1024, afterPssKbByKind=dict(gpu=10 * 1024, renderer=100 * 1024),
                      collected=True, **at)]
        rows[-3]["pssKbByKind"] = dict(renderer=100 * 1024)
    for r in rows:
        if "pass_" in r:
            r["pass"] = r.pop("pass_")
    return rows


def cell_c_claims():
    """Cell C's reading on made-up rows."""
    d = hwclip.cell_c(cell_c_rows(), [])["draws"]
    check(d["copy"]["exact"] == 4 and d["frame"]["judged"] == 4, "the check pass's frames counted by draw")
    check(d["copy"]["runs"] == 2 and d["copy"]["paced"] == 6, "two cine runs a draw, each frame after its first counted")
    check(d["copy"]["pssPeakMiB"]["median"] == 64.0 and d["copy"]["pssAfterMiB"]["median"] == 10.0, "PSS growth from the run's start: peak and after the collection")
    check(d["copy"]["pssPeakMiBByKind"]["gpu"]["median"] == 64.0 and d["copy"]["pssAfterMiBByKind"]["renderer"]["median"] == 0.0,
          "PSS growth by process kind, a kind absent at the start growing from zero")
    check(d["copy"]["cpuMsPerFrame"]["renderer/DedicatedWorker"]["median"] == 2.5, "CPU ms a frame drawn: the thread's seconds over the frames drawn")
    check(d["copy"]["copiedBytes"]["median"] == 100 and d["frame"]["copiedBytes"]["high"] == 0, "bytes copied in JS, by draw")
    check(hwclip.expect_copies(dict(draws=d, end={}), "software")["copy copies in JS, frame copies nothing"], "the dry claim on copies holds on rows that copy")
    d = hwclip.cell_c(cell_c_rows(drawn=3), [])["draws"]
    check(d["frame"]["late"] == 2 and d["frame"]["cpuMsPerFrame"]["renderer/DedicatedWorker"]["median"] == 3.3,
          f"a frame never drawn is late, and the CPU is shared over the frames drawn ({d['frame']['late']} late)")
    nothing = hwclip.cell_c(cell_c_rows(copied=0), [])["draws"]
    check(not hwclip.expect_copies(dict(draws=nothing, end={}), "software")["copy copies in JS, frame copies nothing"], "a copy draw that copies nothing fails the dry claim")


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


def fresh_claims():
    """Cell C opens each run in a browser of its own, so no run starts on memory another run left (US-PROTOCOL-COPIES-REVIEW B1)."""
    urls = hwclip.pages("cell=copies&seconds=90", ["a", "b"], 3)
    named = [hwclip.parse_qs(u.split("?")[1]) for u in urls]
    check(len(urls) == 2 * (2 + 4 * 3), f"a page a run: two checks and three rounds of four cines a clip ({len(urls)} pages)")
    check([n["seq"] for n in named] == [[str(i)] for i in range(len(urls))], "each page carries its place in the order")
    check([n["draw"][0] for n in named if n["clip"] == ["a"] and n["round"] == ["1"] and n["pass"] == ["cine"]] == ["copy", "frame", "frame", "copy"],
          "a round's cines in the order copy, frame, frame, copy")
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


if __name__ == "__main__":
    main()
