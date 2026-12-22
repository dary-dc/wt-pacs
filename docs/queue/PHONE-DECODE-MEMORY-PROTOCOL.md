state: done
started: 2026-12-22 00:12 UTC
heartbeat: 2026-12-22 00:33 UTC
by: svJnhpVg
outputs: claude/phone-decode-memory f1177f383, PR 606 (draft, into claude/phone-viewer-driver)

## Resume

2026-12-22 00:32 UTC: f1177f383: page, cells E and M, tests mutated, dry run of E,M on both hosts passed; next: scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/PHONE-DECODE-MEMORY-PROTOCOL/gate.log, then draft PR into claude/phone-viewer-driver, then ledger done
2026-12-22 00:21 UTC: c6590dab6 pushed (cells E, M); building the dry run's tools: ingest/tools.sh (OpenJPH), cargo series-server; then OUT=/tmp/claude-0/dry lab/phone/viewer_cells_dry.sh /tmp/claude-0/dry --cells E,M --pairs 2
2026-12-22 00:21 UTC: page 008750ca1; cells E and M in viewer_cells.py c6590dab6, tests mutated; next: desktop dry run of E and M (viewer_cells_dry.sh shape), README section, line doc, PR into claude/phone-viewer-driver
2026-12-22 00:17 UTC: page pushed at 008750ca1 on claude/phone-decode-memory (based on claude/phone-viewer-driver a684cfa5a, PR 591, to reuse viewer_cells.py); next: cells E and M in lab/phone/viewer_cells.py (series list, opts, no-wipe cached arm, cine step, PSS sampler), tests, dry run via viewer_cells_dry.sh
2026-12-22 00:12 UTC: claimed. Next: the brief.

## Result

Page pre-registered before any run: docs/client/evidence/exact-decode-and-frame-memory-on-a-phone.md (008750ca1), on claude/phone-decode-memory f1177f383, draft PR 606 stacked on PR 591 (claude/phone-viewer-driver).
Q1 (theory): HTJ2K dbts_b1 decode on a phone predicted at 78–109 ms a decoder at three decoders (from the cloud's ratio), so the crossover is ~470–660 Mbit/s. A b1 median outside that range refutes the prediction.
Q2 (C9, rule stated): shared stays only if its renderer peak is lower in every pair, with the 95 % interval above zero, and its fill is not shown slower. Prediction (from the desktop rows): shared goes.
Driver: viewer_cells.py cells E (cold then cached, per series) and M (transferred/shared, 30 s cine, renderer PSS sampled about once a second); --series takes a list; --read gives the crossover and C9's verdict.
Checked: 35 unit tests and 14 mutants. Two mutants passed at first and got a test each; after that, every mutant failed. Dry run of E and M on both hosts in desktop Chromium: every open passed. It checks the driver only and times nothing.
Not run: scripts/gate.sh stops at its prerequisites (no wasm-pack; workers may not install), and gate.yml does not run on this branch. No phone, no lab host.
Fixtures (when run): one phone, one evening, dbts_a1/c1/b1 (one dataset), the lab's origin (must serve lab/ and be cross-origin isolated), software decode, about 45 min and about 0.9 GB on the radio (derived).
For the owner, in plain words: two questions get answered in the phone sitting. First, how long the phone takes to decode one lossless frame. The driver reopens each series from the phone's own cache, so the network can't slow it down, which shows on which networks the lossless fill waits on the network and on which it waits on the phone. Second, whether to keep the old shared-memory way of handing frames over. On a desktop, it piled up gigabytes during a cine. The page fixes in advance the test that would keep it, and predicts it fails, which would delete one code path.
Owner decision: none now. When M has run, C9's rule decides by itself.
