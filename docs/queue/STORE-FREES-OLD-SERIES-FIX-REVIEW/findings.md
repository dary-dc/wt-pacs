# STORE-FREES-OLD-SERIES-FIX-REVIEW: findings (2027-01-02)

Reviewed: `claude/store-frees-old-series` at `1b64fc57c` (code `fcab154aa`, PR 1121) against the reviewed `2ab444294`,
blind (this session wrote none of it). Fixtures: node 22 and the repository's OPFS stand-in only; no browser, so every
browser claim is *theory*. Mutants: `mutants.py` beside this file, run from the repository's root at the tip.

## Claims rerun (measured, the stand-in)

* B1's probes as tests: the tip's `cache.test.mjs` against `2ab444294`'s `cache.js` fails 5 checks, P1 ("the new series
  is on disk", "the other series is freed") and P2 (the refused `recent` frees the oldest; the next full write frees the
  older series, not the one opened before it). At the tip: ok.
* The order, re-read: one helper `freeing(root, own, write)` retries a write refused as full after `freeOldest`, until
  it lands or nothing is freed; the frame's write, the manifest's and `recent`'s go through it. `freeOldest` sorts the
  other directories by their index in `recent` (missing: −1, first) and removes one. `recent`'s write re-reads `recent`
  at each try, so after a free it drops the freed name and puts the opened one last. Least recently opened first, as
  planned; `own` is the series' own directory name in both the open and the store.
* The series in use never removed: mutant "`own` among those freed" fails test 6 (2 checks) and P2 (1).
* Mutants, each by hand on the tip: manifest not freeing (2 fail); `recent` not freeing (3); unlisted sorted last (2);
  one free a write (2); `own` freed (3); order of creation (4). The row's five and the earlier review's are caught.
* The spec quote (option (1) was ruled out, not taken): fs.spec.whatwg.org, "Last Updated 21 December 2026", read
  2027-01-02: "Set child’s modification timestamp to the current time." (creation) and the close's "Set stream’s
  [[file]]’s binary data to stream’s [[buffer]]." are verbatim; no other step sets the timestamp, so the ruling holds.
* Node tests `cache`, `consumer`, `downloader`, `dial-link`, `screen`, `strip`, `telemetry` pass; comment budget ok.
  Gate `--quick --brief` stops at its prerequisites (no transport WASM build, not installed): `gate.log`. CI's gate
  does not run on a PR into this base. Merged in a scratch tree onto `claude/ordered-list-only` (already contained):
  cache test ok, line docs within 12 288 bytes (`client.md` 12 273).

## Findings

No blocker. Nothing outside the brief changed: `cache.js` (+19 −12), its test (+75 −1), `cache-plan.md` §11.20
(corrected in place, the correction dated), the client line doc's line.

**m1 — one behaviour untested.** Mutant "`recent` read once, before the retries" survives: after a free, the retry
writes back the freed series' name. Behaviour unchanged (a missing directory's name is never chosen), but `recent`
keeps a stale name (≈ 100 bytes) until it is freed again. A doc-level minor, for the gathering row; no fix row.

## Verdict

Holds: `claude/store-frees-old-series` at `1b64fc57c`. Not merged (the brief: blocked for the owner, or holds).
