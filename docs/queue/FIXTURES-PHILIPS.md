state: done
started: 2026-12-03 08:07 UTC
heartbeat: 2026-12-03 08:40 UTC
by: XF2A7AJk
outputs: claude/fixtures-philips ebfa310b6 (lab/ingest-conformance), f09a13685 (docs/FIXTURES.md §Conformance sets, docs/lines/metadata.md); no PR: opening it was refused by this session's permission layer, not retried; its body is docs/queue/FIXTURES-PHILIPS/pr-body.md
## Resume
Done. Owed: a session or the owner opens the draft PR from claude/fixtures-philips (f09a13685) into claude/eval-release
with docs/queue/FIXTURES-PHILIPS/pr-body.md as its body; then FIXTURES-PHILIPS-REVIEW. Rerun the check:
  OUT=D lab/ingest-conformance/fetch.sh
  cargo build --release -p from-parser -p pack-series && ingest/tools.sh
  .venv/bin/python lab/ingest-conformance/check.py ingest/.build D WORK      # one JSON line a set, WORK/rows.json
## Result
1. Both repositories fetched at their pins: dcm_qa_philips 1a851fb2e9cf (BSD 2-clause), and dcm_qa_enh 5b42d0a96c05
   (BSD 2-clause), fetched because it adds one object with two rescales (read from its headers); dcm2niix f6d7a0018d9d
   (tag v1.0.20250506, reports v1.0.20250505) built as the lab's second reader. Nothing fetched is committed.
2. The brief's table confirmed from the headers (measured, pydicom 3.0.1); added: 60 x 34, 9 x 3, 50 x 34, 40 x 17.
3. Measured, one 4-vCPU container, 2 min 13 s: 8 of 9 sets ingested exact, six bundles byte-identical per set, 0 of
   5 351 frames differ from the second reader (samples, window, rescale), every dcm2niix slice an ingest frame, 0
   identifying values carried. Refused by name: enh_xa10 (a series over four multi-frame objects); not fixed.
4. Mutants M1-M4 in dicom_series.py each fail the check (per-frame group ignored; samples a bit off; StudyDate copied;
   name order for InstanceNumber).
5. Found, nothing changed: a 2-D series scrolls 34 images of a slice before the next; a derived image marked ORIGINAL
   is served in place; the parser's stand-in carries no window or rescale.
6. Quick gate GATE OK in 809 s on f09a13685 (contains eval-release bd36b2be1); six skips by name.
7. Fixtures and limits: nine MR series, 64 to 256 px, uncompressed explicit little endian, 12/16 bits; HTJ2K only; no
   colour, compressed syntax, US or DBT. Set names are the sources' and two hold a city (for the review).
In plain words: two public collections of brain MRI test files now check that our DICOM reader gets every pixel, every
brightness setting and every scaling right on awkward files. It does on eight of nine; the ninth, one series split
across four files, is refused with a clear message. Nothing about speed is claimed: these images are tiny and not our
use case. Owner decisions: none.
