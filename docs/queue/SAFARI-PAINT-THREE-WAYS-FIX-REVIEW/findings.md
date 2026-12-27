# SAFARI-PAINT-THREE-WAYS-FIX-REVIEW: findings (2026-12-27)

Reviewed: `claude/safari-paint-three-ways` from `9f8797117` to `c5a7ed419` (SAFARI-PAINT-THREE-WAYS-FIX's five commits, draft PR 1071),
blind: this session wrote none of it. Against `SAFARI-PAINT-THREE-WAYS-REVIEW/findings.md` B1 and m1 and the row's brief.

## What was recomputed or reopened

* **Each corrected sentence against the rows** (`ways.jsonl` of runs 52155497485 and 52158863764, `macos-15`, recomputed by this
  session): the seventh step of all 12 Safari bitmap rounds (6 `worker-bitmap`, 6 `page-bitmap`) waits 4028–4075 ms, so 4.03–4.08 s;
  the other six steps 8–34 ms; `macos-26` Safari's longest 318 ms, Chrome's 63 ms: §5 P2's "no step over 0.32 s" holds. The two
  earlier `[diagnose]` runs' `macos-15` `page-bitmap` steps: 4066, 4038 (52160238975) and 3066, 4086 (52166291258): §5's "4.04, 4.07,
  4.09 s and once 3.07 s" holds. T9's "20 of 20 rounds over five runs, 3.07–4.09 s": 12 + 2 + 2 + 4, holds (but see m4). m1's P5
  range (8–14 ms, the one-round arm named) is as B1's review asked. §7, §8, `docs/client/design.md`'s line and
  `bitmap-hand-off.md` §9 are corrected in place with a dated note in `disk-access.md` §2's form; "never froze" no longer stands for
  796's way in §8.
* **§10 pushed before its run:** `62d90e0a0` at 21:17:42 UTC, run 52172914196 created 21:18:04 at `c9be1e156`; the only
  `safari-paint-three-ways` run after it (one allowed). `c9be1e156` changes only the `[diagnose]` matrix (`macos-15`), the
  `RUST_LOG` for that arm, `diagnose-arms.txt` and `ways.py` (stamps kept; a ten-step part).
* **§10's table recomputed** from `rows/diagnose-52172914196/…/server.log` and `ways.jsonl` (seventh key's `sent` as zero): ask
  written +5, +12, +7, +3 ms (§10: +6, +13, +7, +4: sub-ms rounding of an integer `sent`); session end +3.01, +3.02, +3.01, +3.01 s
  (§10's `steps10` 0 says +3.02); the 8th frame received +4.04, +4.06, +3.06, +4.06 s; steps 8–10 waits as given; no `ask written`
  for frames 8–10, a WebSocket session reading them after each end. Steps 1–6: asks within 58 ms, received within 140 ms: holds.
* **The cause traced:** each session ends `session closed by peer err=open uni: connection locally closed` with `misses=8
  in_flight=1` (frames 0–7 read, the 8th's stream never opened): T9's macOS 15 stream-credit stall (`safari-session.md` P4).
  `server/src/transport/link.rs:88-95`: `ask written` is logged before `media.send`, as §10 says. `client/transport/downloader.js:31`
  `stallMs: 3000`; `watch()` (`:625-637`) calls `lost(true)`, which sends the `carrier` change to the WebSocket (`:641-650`): the
  3 s is the viewer's guard, the remainder the WebSocket's start (0.04–1.05 s, recomputed).
* **A fix row's need:** none appended; the reason checked: `docs/transport/design.md` T9 carries the owner's open choice (a recycle
  after fewer than 7 frames, or the WebSocket on macOS 15), and its cell now carries the reader's figure. A new fix row would
  duplicate it.
* **Scope:** nothing outside the brief changed (§5/§7/§8/§10, two design lines, one owner text, the line doc trimmed within its
  size, the diagnose harness). CI's gate green on `c5a7ed419` (run 52174583837). Not rerun here: the gate (no wasm-pack in this
  container).

## Blocker

None.

## Minors (wording; for the gathering row, no fix row)

* **m1.** §10 "all four frames received within 7 ms of each other": `steps10` round 0's are at +3056, 3068, 3072, 3075 ms, 19 ms.
* **m2.** §10 "On `macos-26` … no step waits": run 52166291258's `macos-26` `page-bitmap` round waits 1746 ms at its sixth step.
  True of the seventh step; say that.
* **m3.** §10 "`transferred` hits the same stall, hidden under its 15 s hold" is unlabelled and not shown: in the counted and repeat
  runs' `server.log`, the `transferred` rounds' sessions mostly end `connection lost`, not `open uni` (this session's attribution by
  row time, coarse). Label it *theory* or drop it.
* **m4.** T9's cell "20 of 20 `macos-15` Safari rounds" and client `design.md`'s "a later run's … 12 rounds": the rounds are the two
  bitmap ways' only (the six `transferred` rounds a run wait 12–15 s), and the 12 are from two runs. Name both.

ready to merge: claude/safari-paint-three-ways, c5a7ed419 (the branch stays unmerged by its brief: the owner reads PR 1071 first).
