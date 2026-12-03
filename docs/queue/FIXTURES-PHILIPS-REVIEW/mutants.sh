#!/usr/bin/env bash
# The review's mutants of ingest/from-dicom/dicom_series.py, each applied alone and reverted; run from a checkout of
# claude/fixtures-philips (f09a13685) with S=<data from fetch.sh>, M=<work dir>, and the venv of ingest/requirements.txt.
set -u
F=ingest/from-dicom/dicom_series.py
run() { rm -rf "$M"; .venv/bin/python lab/ingest-conformance/check.py ingest/.build "$S" "$M" Magdeburg_2014 Rosetta_2013 enh_t1 >/dev/null 2>&1; echo "$1 exit=$?"; git checkout -q $F; }
sed -i 's/frames += \[frame_display(d, per\[i\]/frames += [frame_display(ds[0] if not per else d, per[i]/' $F; run W1-first-file-window
sed -i 's/            varying\[k\] = values$/            varying[k] = values[1:] + values[:1]/' $F; run W2-perframe-shifted
sed -i 's/out\["window"\] = {"center": floats(w.WindowCenter)/out["window"] = {"center": [2 * round(c \/ 2) for c in floats(w.WindowCenter)]/' $F; run W3-centre-rounded
sed -i 's/t, w = pick("PixelValueTransformationSequence"), pick("FrameVOILUTSequence")/t, w = pick("PixelValueTransformationSequence"), (group(shared, "FrameVOILUTSequence") or d)/' $F; run W4-window-shared-only
sed -i '0,/^def display(ds):/s//def display(ds):\n    if len(ds) > 1:\n        raise SystemExit("refused: mutant")/' $F; run R1-refused
