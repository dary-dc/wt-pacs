"""The frames each AV1 frame of an IVF file decodes against, read from its headers by ffmpeg's trace_headers.

    python3 lab/revisit-cost/refs.py stream.ivf     docs/client/evidence/revisit-cost.md §4

The rows' streams, G 8 and 24 frames, G 16 and 32 (ffmpeg 6.1.1, libaom 3.8.2):
    ffmpeg -f lavfi -i testsrc2=s=256x256:r=25 -frames:v 24 -vf format=gray,format=yuv420p -c:v libaom-av1 \
      -cpu-used 6 -lag-in-frames 0 -auto-alt-ref 0 -g 8 -keyint_min 8 -crf 30 -b:v 0 g8.ivf
"""
import re
import subprocess
import sys

trace = subprocess.run(["ffmpeg", "-hide_banner", "-i", sys.argv[1], "-c", "copy", "-bsf:v", "trace_headers", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
slots, n, frame = [None] * 8, 0, None
for line in trace.splitlines():
    m = re.search(r"\]\s+\d+\s+(\S+)\s+\S+ = (\d+)$", line)
    if not m:
        continue
    name, value = m.group(1), int(m.group(2))
    if name == "show_existing_frame":
        frame = {"refs": []}
    elif name == "frame_type":
        frame["key"] = value == 0
    elif name == "primary_ref_frame":
        frame["primary"] = value
    elif name == "refresh_frame_flags":
        frame["refresh"] = value
    elif name.startswith("ref_frame_idx"):
        frame["refs"].append(value)
    # A key frame's header ends its references at order_hint (refresh is all slots); an inter frame's after its seventh.
    if frame and not frame.get("done") and ((frame.get("key") and name == "order_hint") or len(frame["refs"]) == 7):
        frame["done"] = True
        refs = [] if frame["key"] else sorted({slots[i] for i in frame["refs"]})
        primary = "none" if frame["key"] or frame.get("primary", 7) == 7 else slots[frame["refs"][frame["primary"]]]
        print(f"frame {n}: {'key' if frame['key'] else 'inter'}, references frames {refs}, its CDFs from frame {primary}")
        refresh = 255 if frame["key"] else frame["refresh"]
        slots = [n if refresh >> i & 1 else s for i, s in enumerate(slots)]
        n += 1
