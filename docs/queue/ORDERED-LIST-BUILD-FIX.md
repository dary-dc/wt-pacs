state: done
started: 2026-12-30 21:50 UTC
heartbeat: 2026-12-30 22:22 UTC
by: HH2Pbpnz
outputs: claude/ordered-list, a974573ffc, PR 1101

## Resume

2026-12-30 22:20 UTC: all pushed (a974573ffc); CI native, lab, deploy, parts green; product gate still running; next read it, then done
2026-12-30 22:04 UTC: all pushed (a974573ffc); line doc trimmed under 12 288 after CI's product gate failed on it; next read CI on a974573ffc, then done
2026-12-30 22:00 UTC: all fixes and line doc pushed (cbc42b672a); gate stops at its WASM prerequisite (no wasm-pack); next read CI on PR 1101, then done
2026-12-30 21:59 UTC: B1-B3, m1-m4 pushed (65ca9c80e0); next lab-levers suite, gate.sh --brief, CI on PR 1101, line doc
2026-12-30 21:58 UTC: B1-B3, m1, m2 tests pushed (eaee7776c0), all seven mutants caught; next m3 WIRE.md words, m4 list_frames loop
2026-12-30 21:53 UTC: B1 and B2 tests pushed (e1092c3a2c), each mutant caught; next B3, m1, m2 page tests in client/transport/downloader.test.mjs
2026-12-30 21:51 UTC: B1 test pushed (18a4d6a348, mutant fill&&owed caught); next B2: the patch's unsent count under unacknowledged bytes
2026-12-30 21:50 UTC: claimed. Next: the brief.

## Result

Done 12-30 on `claude/ordered-list` at `a974573ffc` (PR 1101), from `36a13101a6`: B1–B3 and m1–m4 of the review's findings, no design change, no flag.
* B1 `ts/test/run.ts`: a frame the newest `want` does not name, arriving after it, reaches its `onFrame`. B2 `server.rs`: with every ACK to the server dropped, 4 kB sent read 0 unsent (`gated_connection` split out of `gated_fill`). B3 `downloader.test.mjs`: a re-dial is sent the whole list once adopted.
* m1: a keep part keeps today's asks, no list. m2: a frame landed on the old connection and wanted back is listed on the new, not asked by name. Also: a frame dropped from the list is not owed (no re-dial for it).
* m3: `docs/WIRE.md` worded to the code (the frame past the series, or the list's first frame for a too-long list); the unit test now pins the index. m4: `list_frames` counts each run, no boxed iterator.
* Mutants (measured, each alone, then reverted): `fill && owed`; the patch's `self.offset`; `adopt`'s list removed; `landedHere`'s guard removed; `landedHere` set once, never reset; `listed` true beside a keep part; a dropped frame kept in `wanted`. All 7 caught.
* Lines: product +2 −2 (`planner.rs`); tests +103 −23; docs +3 −3.
* Checked (measured): `cargo test -p series-server` 222 passed, `--features lab-levers` 247 passed; page suite and `ts/test/run.mjs` pass; comment budget ok. `scripts/gate.sh` stops at its WASM prerequisite (no wasm-pack here): `gate.log`. CI on `a974573ffc`: product, native, lab, deploy, parts green. A first CI run on `cbc42b672a` failed the product gate on the line doc over 12 288 bytes, fixed.
* Fixtures: the server's loopback QUIC with a gated socket, unit fixtures, the page's fake sessions; one cloud container; no browser, nothing timed.
For the owner: the review found seven lines of the list whose breaking no test noticed. Each now has a test, and breaking each line on purpose fails its test. Only one product line changed: a loop written more plainly. The wire doc's sentence on a refused list now says what the server actually does. Next is the blind re-review.
