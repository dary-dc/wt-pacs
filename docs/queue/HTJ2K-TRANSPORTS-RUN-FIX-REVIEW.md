state: done
started: 2026-12-22 06:29 UTC
heartbeat: 2026-12-22 06:32 UTC
by: 85GDC7Nz
outputs: claude/work-ledger 5c36e5417 docs/queue/HTJ2K-TRANSPORTS-RUN-FIX-REVIEW/; reviewed claude/htj2k-transports 3f1c108eb, PR 603 (draft, not merged)

## Plan

Decides: whether PR 603 at the fix's commit closes B1 and m1-m7 and is ready to merge (into `claude/htj2k-transports`, not main).
Options: ready to merge / fix rows (first round) / blocked for the owner (a second round past).
1. Diff the fix commit(s) against the run's tip: only the three files (evidence page, `docs/transport/design.md`, `docs/lines/transport.md`).
2. Each finding in `HTJ2K-TRANSPORTS-RUN-REVIEW/findings.md` against the diff: closed or not.
3. Every changed figure recomputed from the committed rows: the review's `recompute.py` and an own overflow recount from `relay`'s `overflowed`, independent of the fixer's `overflow.py`.
4. Outcome C unchanged; theory/measured labels; no row names in `docs/`; links checked.
Checked by: recompute mismatches 0, the diff's file list, `check_links.py`.

## Resume

2026-12-22 06:29 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: blind review of PR 603 at `3f1c108eb` (`claude/htj2k-transports`, draft). **Ready to merge: `claude/htj2k-transports`, `3f1c108eb`.** Nothing merged, nothing pushed to the branch.
B1 and m1-m7 closed; the diff touches only the evidence page (§11, line 3, §10 moved before §11 with its last sentence changed), `docs/transport/design.md` and `docs/lines/transport.md`.
Every changed figure recomputed from the 2 000 counted rows by this review's own `recompute.py` and `overflow.py` (here, outputs beside them), apart from the fixer's: 0 mismatches; the overflow table per arm and form, the WT J with/without overflow, the `c150` gaps, every ratio range and §7 miss count agree (TCP "0-2 %" is 1 visit of 40, 2.5 %: not a finding).
Outcome C unchanged: the run's review's `recompute.py` on `3f1c108eb` gives 0 metric mismatches and §11's table, every verdict letter, exactly.
Checks: `check_links.py` the same 3 pre-existing unresolved links; the rest of `gate.sh` not rerun (docs only); CI on `3f1c108eb` ran `plan` only, the gate matrix skipped. The line doc still says the amendment's review is owed: left for the merge.
For the owner: the corrected page now says plainly that, at the long round trip, our server's sender (and the HTTP/3 contender sharing it) had about half its packets dropped at the test link's queue while the ordinary servers lost about 3 %, so some of the differences there may be the senders and not the protocols; whether that is our sender or the test's link model is a new open question in the design. Every corrected number checks out against the raw rows, and the overall answer (no protocol wins outright; nothing changes yet) is the same. The page can be merged.
