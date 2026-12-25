# APP-SHELL-TAURI-LOCALHOST-STALL-REVIEW: findings

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of draft PR 847, `claude/app-shell-tauri-arm`
`c01eedbe9..2dce165c0`, 2026-12-25. The reviewer wrote none of the work.

## Checked

* **Page before the run** (*measured*, GitHub's activity API): `c01eedbe9` (the protocol) pushed 01:21:29 UTC; run
  51701275023 created 01:23:39 UTC at `231dfd91b`, its first run at that commit. Pushed first.
* **The change is only the plugin's threading.** `lab/viewer-tauri/localhost-plugin/src/lib.rs` diffed against
  `tauri-plugin-localhost-2.4.0.crate` from crates.io (sha256 `a8c9c1c5…3bb4`, the checksum the old `Cargo.lock` held):
  doc comments cut, `SERIAL` added, and `req.respond(resp)` moved into a closure run by `std::thread::spawn` or, with
  `SERIAL`, in the loop, followed by `eprintln!("viewer-tauri written {url}")`. Licence files byte-identical. Beside it:
  `[patch.crates-io]`, `drive.rs` setting `SERIAL` from `visit.json`, the workflow's `ROUNDS=12` on stock and
  `logcat -G 64M`, the scheme arm dropped: each named in the protocol. tiny_http 0.12 keeps one connection's responses
  in order (`src/util/sequential.rs`, `SequentialWriter`), as the protocol says (*source read*).
* **Rows are what the page says** (recomputed from `android-rows.jsonl`, 61 rows): threaded stock 7 visits, 1 timeout
  (round 3 first); threaded snapshot 9, 1 (round 2 return's first load); serial stock 36, 3 (rounds 2, 7, 11 again);
  serial snapshot 9, 3 (every round's again). 2 of 16 and 6 of 45; snapshot 4 of 18; with §Rerun's 2 of 36, 10 of 97.
  `verdict.py` on the rows gives the page's cells.
* **The trace** (`trace.txt`, 61 processes, one per row in order): the 8 processes of the 8 stalled rows each served
  29, 33 or 34 paths and wrote every one; none served `/client/view/view-worker.js`. Every loaded check visit served it.
* **No emulator time quoted as a phone's** in the new section, `design.md`'s line or the line doc. Scope stated: one
  x86_64 Android 16 emulator, stock 133.0.6943.137 and snapshot 162.0.8232.0 (Chromium 1779747), one series, behaviour.
* Comment budget passes; line doc 12 273 bytes (limit 12 288). `scripts/check_links.py` fails on the 3 links in
  `docs/av1/queue.md` and `docs/cloud-queue.md`, files this branch does not touch (the same on `claude/release-v0`).
  CI's gate has not run on `2dce165c0` (no check runs on the commit).

## Findings (no blocker)

* **M1, the driver's stop rule cuts the counts.** `lab/viewer-tauri/android/run.sh` lines 82-83 (and
  `lab/viewer-shell/android/run.sh` line 100) stop a way of serving after one first visit that never reports, on the
  premise that it "will not report on a repeat". These rows refute the premise: the stalls are intermittent, about 1 in 8,
  and visits after a stall load. Its cost here: the threaded arm got 7 of its 36 stock visits and rounds 4 to 12 ran the
  mutant alone, not interleaved, so "about as often" (2 of 16 against 6 of 45) rests on 16 visits and 27 unpaired ones.
  The refutation stands (one stall refutes), and so does "not the plugin's writes" (the trace). Action: a note on
  VIEWER-START-STALL's brief, whose 60 visits per arm the same rule would stop.
* **M2, retracted claims not corrected in place** (`CLAUDE.md` §Docs). `viewer-in-tauri.md` at `2dce165c0`, §Results'
  verdict, "Added 2026-12-25, after the rerun: the stall came again (§Rerun) and is the plugin's serving, not the page"
  (lines 147-148); §Rerun, "So the page asked and the plugin answered nothing more: the stall is in the localhost arm, not
  the page" (line 165); "each a stall of the plugin's serving after its first files" (line 172). Each wants a marked
  correction pointing at the new section. Doc only: gathered with the file's minors, no fix row.
* **m1.** "The last files are always the decoders' (`htj2k.js`, `xxh3.js`, `wasm-glue.js`, …)": in the trace
  `wasm-glue.js` is served well before the last six in every stalled visit; the last six served are `metadata`,
  `dev-transport.json` or `clock.js`, then five decoder files.
* **m2.** "The page's own resource list shows each of them ended": `progress.json` holds only the last eight resources
  (`drive.rs` line 19, `.slice(-8)`), so it shows those eight ended, not all 29 to 34.
* **m3.** In loaded row 59 (snapshot, threaded, round 3 again) `/series/metadata` is served with no `written` line, so a
  missing `written` line alone would not name a stalled write; the stalled rows have none missing, so nothing changes.
* **m4.** `localhost-plugin/Cargo.toml` drops 2.4.0's unused `log`, `serde`, `serde_json` and `thiserror`, not named in
  the protocol; no behaviour.
* The simpler form: one `thread::spawn` round the write is the smallest change answering each request on its own thread.

Ready to merge: `claude/app-shell-tauri-arm`, `2dce165c0` (not merged, by the row).
