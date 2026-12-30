state: done
started: 2026-12-30 20:38 UTC
heartbeat: 2026-12-30 21:32 UTC
by: ANJ9fcij
outputs: claude/ordered-list 36a13101a6, PR 1101 (draft, not merged); ledger docs/queue/ORDERED-LIST-LEANER/page.md

## Resume

2026-12-30 21:24 UTC: waiting on CI's gate (product) for 36a13101a6; gate (lab) failed on an untouched timing test; next: ledger.py done
2026-12-30 21:15 UTC: waiting on CI for 36a13101a6 on PR 1101; result drafted; next: ledger.py done
2026-12-30 21:04 UTC: all steps pushed, branch at 36a13101a6; next: page's counts updated, CI on PR 1101 read, ledger.py done
2026-12-30 20:58 UTC: step 2 pushed e744faf417 on claude/ordered-list (gate --quick stops at the prerequisites: no wasm-pack here, CI's run on PR 1101 to read); next: step 3 and lines counted, written into the ledger page
2026-12-30 20:57 UTC: step 2 code pushed on claude/ordered-list 88a94d4d55; next: gate (scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/ORDERED-LIST-LEANER/gate.log), line doc, step 3 on the page
2026-12-30 20:44 UTC: step 2 server side edited locally, not pushed; next: cargo test, page side (downloader.js sendList, frame-session want), WIRE.md
2026-12-30 20:42 UTC: step 1 pushed (ledger docs/queue/ORDERED-LIST-LEANER/page.md); next: step 2 on claude/ordered-list: again out of fod, planner, server, page; four-unacknowledged and forget-acknowledged out; tests
2026-12-30 20:40 UTC: reading step (1) on claude/ordered-list 092d4aa5bd; nothing pushed yet; next: write the cases into docs/queue/ORDERED-LIST-LEANER/page.md on the ledger
2026-12-30 20:38 UTC: claimed. Next: the brief.

## Result

The list does without `again`: every case where the page needs a frame it already received in this connection (failed decode, dead decoder, refused kept copy, no store or a full one) is served by `request_frame`, which the server always answers (read; `docs/queue/ORDERED-LIST-LEANER/page.md` §1). A frame finished after the reader left is kept, not dropped.
Built on `claude/ordered-list` (PR 1101, draft, not merged): `again` out of `want`, the page, the server; `--four-unacknowledged`, `--forget-acknowledged` and the link's acknowledged frames out. The page asks by name each frame landed here and wanted back, and leaves it out of the list.
Tests kept and rewritten; added: a frame asked by name comes once whatever the list says (planner, model, WebTransport). Every new check mutated and failing (measured). The model test's race on a loaded run fixed.
Lines, this row: product +32 −120, test +91 −89, docs +18 −16.
Found: with `again`, a frame asked again after a decoder died went twice if the reader moved; now once. A stream cut short in a live connection is never re-sent either way; by reading it cannot happen.
Cost: an ask by name goes ahead of the list's other frames, so with no store a window of seen and unseen frames gets the seen ones first; how common, not known.
Step 3: the server must keep one bit a frame for the connection (only it knows what is on its way). With the list the only way, `stream_frames` and `end_stream` and about 210 lines would go; `request_frame` stays (exact and lost frames). Listed, not removed.
Gate: not runnable here (no WASM client); unit suites run here; CI on 36a13101a6: product and native gates green; lab gate red on one untouched timing test (quinn over a darkened relay), which passes 5 of 5 here and on the base.
Fixtures: server unit fixtures, the model's pretend link, the page's fake session; no browser, no real link, no timing.
