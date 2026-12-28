"""Each visit's frames as SurfaceFlinger presented them, from its Perfetto trace: one JSON object a visit.

  python3 -I frames.py TRACE.pftrace PACKAGE      needs the `perfetto` package (its trace processor)

Two of SurfaceFlinger's sources, merged by layer: its frame timeline (actual_frame_timeline_slice), which sees only
frames that carry a vsync id, and its frame tracer's present fence of each buffer (android.surfaceflinger.frame), which
sees only buffers sent with a dequeue time: docs/app/evidence/links-on-a-phone.md §What is read. `shown` is the display's
present of the frame; a frame is late when its present type is not "On-time Present", dropped when it is "Dropped Frame",
untimed when only the tracer saw it ("Untimed Present": no expected present to compare). Only the layers whose name holds
PACKAGE are kept. Times are the trace's clock, boot time in ns; sample.sh's D lines pair it with the epoch.
"""
import json
import sys

TIMELINE = """
select a.ts + a.dur as present, a.layer_name, a.present_type, a.jank_type, p.name as process
from actual_frame_timeline_slice a
left join process p on p.upid = a.upid
where a.layer_name like '%' || '{package}' || '%'
order by present
"""

TRACER = """
select s.ts + s.dur as present, extract_arg(s.arg_set_id, 'layer_name') as layer_name
from slice s join track t on t.id = s.track_id
where s.name = 'PresentFenceSignaled' and t.name like 'Buffer:%'
  and extract_arg(s.arg_set_id, 'layer_name') like '%' || '{package}' || '%'
order by present
"""

SAME_PRESENT_NS = 1_000_000  # a tracer present this close to a timeline present of its layer is that frame


def layer(name: str) -> str:
    """The layer's own name: the timeline names a buffer's frame by its transaction, "TX - <layer>"."""
    return name[5:] if name.startswith("TX - ") else name


def frames(timeline, tracer) -> dict:
    """The kept frames' count, late, dropped and untimed ones, and each frame's present (ns, the trace's clock) with its type."""
    kept = [[r["present"], r["present_type"], r["jank_type"], layer(r["layer_name"])] for r in timeline if r["layer_name"]]
    seen = {}
    for f in kept:
        seen.setdefault(f[3], []).append(f[0])
    untimed = [[r["present"], "Untimed Present", None, layer(r["layer_name"])] for r in tracer if r["layer_name"]
               and not any(abs(r["present"] - p) < SAME_PRESENT_NS for p in seen.get(layer(r["layer_name"]), ()))]
    shown = sorted(kept + untimed)
    return {
        "frames": len(shown),
        "late": sum(1 for f in shown if f[1] not in ("On-time Present", "Dropped Frame", "Untimed Present")),
        "dropped": sum(1 for f in shown if f[1] == "Dropped Frame"),
        "untimed": len(untimed),
        "layers": {name: sum(1 for f in shown if f[3] == name) for name in sorted({f[3] for f in shown})},
        "processes": sorted({r["process"] or "" for r in timeline if r["layer_name"]}),
        "shown": [f[:3] for f in shown],
    }


def main(trace: str, package: str) -> None:
    from perfetto.trace_processor import TraceProcessor

    tp = TraceProcessor(trace=trace)
    package = package.replace("'", "")
    rows = [[dict(r.__dict__) for r in tp.query(q.format(package=package))] for q in (TIMELINE, TRACER)]
    print(json.dumps(frames(*rows)))


if __name__ == "__main__":
    main(*sys.argv[1:3])
