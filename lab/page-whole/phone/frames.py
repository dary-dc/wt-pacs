"""Each visit's frames as SurfaceFlinger presented them, from its Perfetto trace: one JSON object a visit.

  python3 -I frames.py TRACE.pftrace PACKAGE      needs the `perfetto` package (its trace processor)

`shown` is the display's present of the frame (actual_frame_timeline_slice); a frame is late when its present type is not
"On-time Present", dropped when it is "Dropped Frame". Only the layers whose name holds PACKAGE are kept. Times are the
trace's clock, boot time in ns; sample.sh's D lines pair it with the epoch.
"""
import json
import sys

QUERY = """
select a.ts, a.dur, a.layer_name, a.present_type, a.jank_type, e.dur as expected_dur, p.name as process
from actual_frame_timeline_slice a
left join expected_frame_timeline_slice e on e.upid = a.upid and e.name = a.name
left join process p on p.upid = a.upid
where a.layer_name like '%' || '{package}' || '%'
order by a.ts
"""


def frames(rows) -> dict:
    """The kept frames' count, late and dropped ones, and each frame's present (ns, the trace's clock) with its type."""
    kept = [r for r in rows if r["layer_name"]]
    return {
        "frames": len(kept),
        "late": sum(1 for r in kept if r["present_type"] not in ("On-time Present", "Dropped Frame")),
        "dropped": sum(1 for r in kept if r["present_type"] == "Dropped Frame"),
        "layers": sorted({r["layer_name"] for r in kept}),
        "processes": sorted({r["process"] or "" for r in kept}),
        "shown": [[r["ts"] + r["dur"], r["present_type"], r["jank_type"]] for r in kept],
    }


def main(trace: str, package: str) -> None:
    from perfetto.trace_processor import TraceProcessor

    tp = TraceProcessor(trace=trace)
    rows = [dict(r.__dict__) for r in tp.query(QUERY.format(package=package.replace("'", "")))]
    print(json.dumps(frames(rows)))


if __name__ == "__main__":
    main(*sys.argv[1:3])
