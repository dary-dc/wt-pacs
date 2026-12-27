# VIEWER-PAGE-CACHE-TEST-REVIEW: findings (blind, 2026-12-27)

Reviewed: PR 1049, `claude/viewer-page-cache-test` at `562a1f7e45`, from `claude/test-gaps-2` `41966600f`, against the
brief and the plan in `docs/queue-measure-2026-12-22.md`. The reviewer wrote none of it.

## Read

* **The diff** (*measured*, `git diff`): `client/viewer/check.mjs` (+18/-2), `client/README.md`, `docs/lines/release.md`,
  `docs/transport/evidence/admission.md`. `client/viewer/viewer.js` is unchanged from `9294846345^` to `562a1f7e45`;
  nothing in `server/`. Tests and docs only, as the brief asks.
* **The mutants** (*measured*): `64dca31961` removes exactly C14's line and `678e6021f4` exactly C15's
  (`docs/queue/TEST-GAPS-2/mutants.py`, its `old` strings); `f9c2b72c02` and `a8b6e57bec` restore them.
* **CI's gate (product), Chromium 141** (*measured*, job logs read): `f19bdf0092` green (job 160939004963); `64dca31961`
  red, one `FAIL`, at the new assertion "no new page filled 15 s after its pageshow" (160945818725); `678e6021f4` red at
  all three ways, "Opening handshake failed" (160949185695); `562a1f7e45` green (160952718843), `run_check.sh` line 33
  runs `--leave`. The real-cache runs: `9294846345` green, `ff1dde40ea` red "did not restore it", `6b322ff4e6` red at the
  place and the restore: `ci.tsv` matches each job's conclusion and `FAIL` lines.
* **The rows recomputed** (*derived*, from `docs/queue/VIEWER-PAGE-CACHE-TEST/*.tsv`): real cache on 159 base 8/8 green,
  C14 0/8, C15 8/8 green; stand-in base 6/6, C14 0/6, C15 0/6: the page's table and the Result's counts hold.
* **The stand-in, as the page names it** (admission.md §2026-12-27): a `persisted` `pagehide` and `pageshow` sent by
  `dispatchEvent`; its lack (the browser's own keep or restore, the workers' freeze) is said. The brief's fallback
  was "if headless Chromium never restores it"; CI's 141 restored it 1 of 3, and the row took the stand-in with that
  reason written and the real-cache question queued (VIEWER-PAGE-CACHE-HOLD): within the brief's intent.
* **The 12-22 correction** is in place, as `disk-access.md` §2 corrects (the old claim kept, *corrected 2026-12-27*).
* **Merged onto `claude/release-v0`** in a scratch tree: no conflict; every line doc within 12 288 bytes;
  `scripts/comment_budget.sh` ok.

## Rerun (*measured*)

`rerun.sh` here: `check.mjs --leave` at `562a1f7e45`, 9 runs interleaved (base c14 c15 c15 base c14 c14 c15 base),
Chromium 159.0.8154.112, playwright 1.63.0: base 3/3 green; C14 3/3 red at the new assertion only; C15 3/3 red at the
stand-in only (on 159 the two older ways pass without the close, as the page says). Rows: `rerun.tsv`.
Fixtures and limits: the gate's 3-frame `grey-16` series, TS client only (no WASM build here), loopback, no GPU, no
phone; one 4-core container; behaviour only, no time quoted.

## Findings

No blocker.

* **m1** (*theory*, not seen in 13 green runs here and 2 on CI): the stand-in's reload is dialled 1 s after the fresh
  page's `close()`; a place not back by then fails as "no new page filled", a false red under load. The two older ways
  carry the same 1 s, so it is the check's own rule, not new risk in kind.
* **m2** (doc): the plain-page probes ("1 run each", full binary against headless shell, with and without the switch)
  have no rows in `docs/queue/VIEWER-PAGE-CACHE-TEST/`; its README lists only three files.
* **m3** (wording): `client/README.md` "and that page no new one filled within 15 s of a `persisted` `pageshow`" does not
  parse; "and, after a `persisted` `pageshow`, no new page filled within 15 s".
* **n1** (simpler): `refilled` repeats `filled()`'s `fill` regex; one constant at `onLeaving`'s head serves both.

None asks a fix row (§Rules of this file: wording and doc minors are gathered at the end).

ready to merge: claude/viewer-page-cache-test, 562a1f7e45
