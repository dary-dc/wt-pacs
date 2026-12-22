# FINDINGS-WITHOUT-ACTION-FIX-REVIEW: findings (2026-12-22)

Blind review of FINDINGS-WITHOUT-ACTION-FIX: `claude/work-ledger` `f26609e3f` (four briefs), `db7008d33` and `f42300462`
(the page, MENDED-FRAME-TEST), and `claude/findings-docs-fix` `f9844830f` (draft PR 635). Sources read at `claude/release-v0`
`55da266aa` (the commit the fix read) and `claude/exact-behind-fill` `050087d5b`. Read, plus one mutant rerun (below).

## Each finding of `FINDINGS-WITHOUT-ACTION-REVIEW/findings.md`

| finding | verdict | read |
| --- | --- | --- |
| B1 | closed | EXACT-PAUSES-FILL's arms, cells, Williams order, 10 rounds and rule match `exact-behind-fill.md` §5 word for word in substance (`050087d5b` lines 121-151); §4 "P alone may gain little of the excess" quoted right; R's client route is §8's call of 12-12, not yet built (STREAM-STOP-BUILD built the server's stop and a reader cancel on a bad envelope, no pause); server half `600b96832` is in `55da266aa`, `docs/WIRE.md:31` "A stop on a media stream ends that stream only"; host cell left out and said. But see B1 below. |
| B2 | closed | `decode/README.md:3055-3056` at `55da266aa` is P-EMSDK's rule verbatim; `:3281` "the cells, for the owner"; `codecs/README.md:163` "not adopted by its every-set rule". The A/A arm adopts nothing. |
| M1 | closed | `docs/ARCHITECTURE.md:1665-1666`, `:1683` (the `bytes` column: "a false re-dial in 3 of 7, all completed"), `:1753`, `:1758-1760` quoted right; `lab/session-survival/cells.sh` has `radio` and `slow`, 7 rounds by default, loopback relay (not the lab host). |
| M2 | closed | `av1/README.md:1722-1726` and `:1730` quoted right; 4× is the round's throttle (`:1705`, `:1716`); `av1-webcodecs.js:47` `STALL_MS = 2000`, `:100` the race. |
| m1 | closed | `gh api` PR 41: closed 2026-11-18T01:02Z, not merged, head `3054d01b`; `7b4519c5` exists. |
| m2 | closed | PR 635 (draft, into `claude/release-v0`): four lines corrected in place, first wording kept struck or quoted. Each read: `frozenMs` at `downloader.js:29`; `docs/reviews/hidden-page-decode.md` exists; PR 502 open, "CODE-FRESH (PR 502) dropped" in the owner's 12-15 decisions (`docs/lines/coordination.md:308`); `controller.js` `refused` and `a-frame-lost-in-an-outage.md` exist. |
| m3 | closed | rows 1 and 6 relabelled "a code-read defect kept by the code", first wording kept. |
| m4 | closed | the seven rows read at `55da266aa`: `screen.js:29` `VIEW = "AV1 view"`, `controller.js:252` `paint(null)`, `viewer.js:179` `shown?.i`, `:414` `unshown`, no `coding_error.py`. Finding 2 **rerun here**: base 28 of 28 client test files pass; the mutant (`decoder.js:39` → `return { ...r, exact: true }`) 28 of 28 pass; the control (`:34` → `exact: false`) fails `decoder.test.mjs`. Node on this container, nothing timed. |

Nothing else changed: `f26609e3f` adds lines inside the four briefs only; `db7008d33` and `f42300462` touch the page and
the MENDED-FRAME-TEST rows and brief only; PR 635 touches four doc files, docs only.

## Blocker

* **B1. EXACT-PAUSES-FILL lets the session that runs it write its own predictions, against the protocol it runs as written.**
  The corrected brief: "The per-cell predictions are on the page, pushed before the first counted run (§5 asks them of a
  session that does not run the row: a worker that writes them itself says so as a limit)". `exact-behind-fill.md` §5
  (`050087d5b`): "**The per-cell predictions are not written here**: they are the protocol row's, written by a session that
  will not run it"; `CLAUDE.md` §Measurement: "a session that builds nothing pre-registers the protocol". The row both
  builds (P, R on the client) and runs. Labelling the breach a limit is the rewrite the first B1 was about ("An existing
  protocol is run as written, not rewritten"). *Fix:* EXACT-PAUSES-PREDICT, a session that builds and runs nothing, writes
  the per-cell predictions from §2 and §4 and what refutes each, and corrects the brief's sentence in place;
  EXACT-PAUSES-FILL now needs EXACT-PAUSES-PREDICT-REVIEW done. Both rows appended.

## Minor

* **m1.** STALL-FROM-OLDEST-ASK's correction cites `ARCHITECTURE.md:…`; the file is `docs/ARCHITECTURE.md` (the review used
  the same short form). The worker finds it; no row.

## Verdict

Every finding of the first review closed as stated; one new blocker in B1's correction, its fix row and review appended.
DECODER-REPIN, STALL-FROM-OLDEST-ASK and REPLACED-DECODER-GROUP go as written. Nothing to merge: the briefs and page are on
`claude/work-ledger`; PR 635 is right as it stands, into `claude/release-v0`, left to the release's merges (not merged here).
