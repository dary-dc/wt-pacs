# REDIAL-FILL-ONCE-REVIEW: findings

Reviewed: `claude/redial-fill-once` at `108296801` (draft PR 822) against `claude/release-v0` at `c5089e005`, blind (this
session wrote none of it), 2026-12-24.

## The code

* **The test reruns as claimed** (measured, this container, Node 22): `aRunWaitingOnADialIsIssuedOnce` passes on
  `108296801`; with the release's `downloader.js` it fails 4 checks: run 48-63 issued 13 times, groups of 8, behind the
  first dial and behind a re-dial; frames alone, no duplicate.
* **Mutants redone.** Deleting `if (!opening) issueFill();`: 2 checks fail (the steps' run never issued). The release's
  hunk: fails as above. My own, the guard dropped (`issueFill()` unconditional): **survives the whole suite**, see m1.
* **The hunk read.** The fill now runs inside the shared dial, right after `adopt`, once; every waiter only awaits. The
  creator's order is unchanged (adopt, fill, then the caller's `reaskOwed` or ask), a failed dial still issues nothing,
  and `issueFill` does not read `dialling`, so issuing it before `dialling` is cleared changes nothing. Net 2 lines added,
  4 removed, one variable fewer. No simpler form found.
* **Nothing outside the brief**: the downloader, its test, the evidence page, one `design.md` line, the client line doc,
  `lab/redial-fill-once/`.

## The measurement

* Protocol `462e0f0d6` (16:00:11) precedes the rows `932aaa36a` (16:08:16); `dfabd2a27` adds a failure reason to the rows
  and nothing else (read in its diff).
* Recomputed from `rows-1224.jsonl`: 20 tries, all kept by the page's rule (24 frames posted each, 1 and 48-63 among them,
  no VOID relay, one dial after the ask); REL 1.292x [1.125, 1.750], FIX 1.062x [1.000, 1.292]; frames' worth past the
  24: REL 7 [3, 18], FIX 1.5 [0, 7], 0 in 5 of 10. Arms interleaved, the order from the seed. The page's table holds.
* `diagnostic-99.jsonl` read: REL repeats frames in 4 of 4 tries (40-42; 40, 41; 40, 48-51; 40, 48-54 on the wire), FIX
  in 0 of 4; FIX's one extra frame (40, try 2) crossed once and was never posted. The page's reading holds.
* Both arms run the same page, harness and server; only the downloader file differs (`worker-rel.js` / `worker-fix.js`).
  No arm below its best found. Not rerun here (no server release build in this review).

## Gate

* Local, on the merged tree (`06c42fd83`): `scripts/gate.sh --brief` stops at its prerequisites (the WASM pkg needs
  `wasm-pack`, not installed; not installed by this row). By hand there: comment budget, line-doc sizes, the downloader
  test three times, consumer, cache and controller tests green; `check_links.py` 3 unresolved, the same 3 on
  `c5089e005` alone (not this change).
* CI: the merged tree pushed to `claude/release-redial-fill-once-review` (`06c42fd83`), gate run `51623536206`
  green, all five jobs (product, lab, native, parts, deploy), 2026-12-24 16:45 UTC.

## Minors (none blocks)

* **m1.** `if (!opening)` is not held by any test: the unconditional mutant survives the suite, and a probe (a want, then
  the dial) issued no second fill on either form. Whether the guard is needed is unshown; a test that a run riding the
  dial is not issued again would settle it, or the guard goes.
* **m2.** The test file gains a stray blank line after `aRedialHeldPastTheWaitIsFollowedAtOnce` (two blank lines).
* **m3.** `design.md`'s new line gives "a frame read twice in 0 of 4 tries against 4 of 4" as measured; it comes from
  the uncounted diagnostic run, and by the pre-registered table the outcome was the third ("the fix is held and the rows
  read"). The evidence page says both; the line could say "diagnostic, 4 rounds".
