"""Each visit's frames as SurfaceFlinger presented them, from its Perfetto trace: one JSON object a visit.

  python3 -I frames.py TRACE.pftrace PACKAGE      needs the `perfetto` package (its trace processor)

Two of SurfaceFlinger's sources, one per layer: its frame timeline (actual_frame_timeline_slice), which sees only
frames that carry a vsync id, and its frame tracer's present fence of each buffer (android.surfaceflinger.frame), which
sees only buffers sent with a dequeue time; a layer is read from the one that saw more of its frames, the timeline on a
tie: docs/app/evidence/links-on-a-phone.md §What is read. `shown` is each frame's present on the display: from the
timeline, the end of the display frame the app's frame went out in (the app's own slice ends when its frame was ready);
from the tracer, the buffer's present fence. A timeline frame is late when its present type is not "On-time Present";
one "Dropped Frame", or with no display frame, is not shown and is listed in `not_shown` at the app's ready time; a
tracer frame is untimed ("Untimed Present": no expected present to compare). Only the layers whose name holds PACKAGE
are kept. Times are the trace's clock, boot time in ns; sample.sh's D lines pair it with the epoch.
"""
import json
import sys

TIMELINE = """
select d.ts + d.dur as present, a.ts + a.dur as ready, a.layer_name, a.present_type, a.jank_type, p.name as process
from actual_frame_timeline_slice a
left join actual_frame_timeline_slice d on d.layer_name is null and cast(d.name as int) = a.display_frame_token
left join process p on p.upid = a.upid
where a.layer_name like '%' || '{package}' || '%'
order by ready
"""

TRACER = """
select s.ts + s.dur as present, extract_arg(s.arg_set_id, 'layer_name') as layer_name
from slice s join track t on t.id = s.track_id
where s.name = 'PresentFenceSignaled' and t.name like 'Buffer:%'
  and extract_arg(s.arg_set_id, 'layer_name') like '%' || '{package}' || '%'
order by present
"""


def layer(name: str) -> str:
    """The layer's own name: the timeline names a buffer's frame by its transaction, "TX - <layer>"."""
    return name[5:] if name.startswith("TX - ") else name


def frames(timeline, tracer) -> dict:
    """The kept frames' count, late and untimed ones, each shown frame's present (ns, the trace's clock) with its type, and the frames not shown."""
    by_layer = {}
    for r in timeline:
        if r["layer_name"]:
            by_layer.setdefault(layer(r["layer_name"]), ([], []))[0].append(r)
    for r in tracer:
        if r["layer_name"]:
            by_layer.setdefault(layer(r["layer_name"]), ([], []))[1].append(r)
    read, not_shown = {}, []
    for name, (timed, untimed) in by_layer.items():
        if len(timed) >= len(untimed):
            read[name] = [[r["present"], r["present_type"], r["jank_type"]] for r in timed if r["present"] is not None and r["present_type"] != "Dropped Frame"]
            not_shown += [[r["ready"], "Dropped Frame" if r["present_type"] == "Dropped Frame" else "No display frame"]
                          for r in timed if r["present"] is None or r["present_type"] == "Dropped Frame"]
        else:
            read[name] = [[r["present"], "Untimed Present", None] for r in untimed]
    shown = sorted(f for fs in read.values() for f in fs)
    return {
        "frames": len(shown),
        "late": sum(1 for f in shown if f[1] not in ("On-time Present", "Untimed Present")),
        "dropped": sum(1 for f in not_shown if f[1] == "Dropped Frame"),
        "no_display": sum(1 for f in not_shown if f[1] == "No display frame"),
        "untimed": sum(1 for f in shown if f[1] == "Untimed Present"),
        "layers": {name: len(fs) for name, fs in sorted(read.items())},
        "processes": sorted({r["process"] or "" for r in timeline if r["layer_name"]}),
        "shown": shown,
        "not_shown": sorted(not_shown),
    }


def main(trace: str, package: str) -> None:
    from perfetto.trace_processor import TraceProcessor

    tp = TraceProcessor(trace=trace)
    package = package.replace("'", "")
    rows = [[dict(r.__dict__) for r in tp.query(q.format(package=package))] for q in (TIMELINE, TRACER)]
    print(json.dumps(frames(*rows)))


if __name__ == "__main__":
    main(*sys.argv[1:3])
