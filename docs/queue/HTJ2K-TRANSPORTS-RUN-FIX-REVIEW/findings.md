# HTJ2K-TRANSPORTS-RUN-FIX-REVIEW: findings

Blind review (queue-measure-2026-12-22.md §Reviews) of `claude/htj2k-transports` at `3f1c108eb` (PR 603, draft), the fix of
`1c5d953ea` against `HTJ2K-TRANSPORTS-RUN-REVIEW/findings.md`. 2026-12-22, by a session that wrote neither the run, its review
nor the fix. Nothing merged, nothing pushed to the branch.

**Verdict: B1 and m1-m7 closed, nothing else changed. Ready to merge: `claude/htj2k-transports`, `3f1c108eb`.**

## What was checked

* **Scope.** `git diff 1c5d953ea 3f1c108eb`: three files only (the evidence page, `docs/transport/design.md`,
  `docs/lines/transport.md`). On the page, lines 1-252 are unchanged but line 3; §10 is moved before §11 verbatim but its
  last sentence (m3); every other change is inside §11.
* **Every changed figure, recomputed from the counted rows** by this review's own code (`recompute.py`, `overflow.py`,
  here; ratios paired by round as `summary.py` does; their outputs `*.out`), apart from the fixer's `overflow.py`:
  - B1's table, per arm and form: QUIC at 150 ms 97.5-100 % of visits > 5 000 overflowed (page 98-100), median share
    0.479-0.521 (0.48-0.52), a plain visit 23.2-27.2 k overflowed, 24.2-24.5 k sent; TCP at 150 ms 0-2.5 % (page 0-2:
    1 visit of 40, rounded down), share 0.022-0.029, 624-946 a plain visit (620-950); QUIC at 40 ms 15-60 %, share
    0.000-0.314; TCP at 40 ms none; client->server 0 on every row.
  - J: WT's 40 ms jumps with overflow 2.21-2.59 s, without 1.80-2.11 s; `c40` 1.80 s against H2 0.95 s; every WT jump at
    150 ms overflows. G: H3 1.93-2.42 s and WT 1.50-1.96 s at 150 ms; TCP arms ×0.66-0.94; `c150` per-gap medians WT
    0.16-1.26 s, H2 0.83-0.90 s and one 1.28 s.
  - m1 and §7's lines: H2 F ×1.01-1.06 / ×1.05-1.23 (`r3-150` 1.19-1.23), WS F ×1.12-1.14 at `r3-150`, H3 F ×0.996-1.029;
    J H2 ×0.30-0.53, H3 ×0.32-0.55, WS ×0.47-0.98 (`better` at `r3-40` too); JF ×0.78-0.94 (H2 `r3-150` run 1 ×0.935);
    H3 G holds at `b3-150` run 1 (×1.026), `b3-40` run 1 (×0.978), `c40`, `r1-40`, misses elsewhere, up to ×1.50;
    H2 G misses in 15 of 20 cells against §7's bands, `r1-40` run 1 ×1.109; H2 F's per-cell misses as the page lists.
    0 mismatches.
  - design.md's HTTP/2 F ×1.01-1.23 and `fetch` J ×0.30-0.55; the plain words' 1-6 % and 5-23 %, "about half", "about 3 %".
* **Outcome C unchanged.** The run's review's `recompute.py` rerun on `3f1c108eb`: 0 metric mismatches, every median and
  every verdict letter of §11's table equal (`review-recompute.out`).
* **Each finding against the diff.** B1: the table with its fixture (the relay's 100 ms tail-drop queue, 20 Mbit/s); F, G
  and J each say which cells the two senders may explain, labelled theory, WT against H3 one sender; *What it does not
  say*, the plain words and `design.md`'s line carry it; `design.md` *Open* gains "quinn's `bbr` or the relay" with its
  options (theory), what decides it and its evidence's scope. m2: the jump's cause labelled theory, "not a weakness of
  WebTransport" removed, the one-frame gap at `c40` stated. m3: head, §10's last sentence, §10 before §11. m4: the row
  name gone from `docs/lines/transport.md` (the file's older row names predate this change). m5, m6, m7 as worded.
* **Links.** `check_links.py` on `3f1c108eb`: the same 3 unresolved links as on `claude/release-v0` (not this branch's).
  The rest of `gate.sh` not rerun (docs only); CI on `3f1c108eb` ran `plan` only (success), the gate matrix skipped.

## Not findings

* TCP's "0-2 %" at 150 ms is 1 visit in 40 at `r3-150` (2.5 %); the review wrote 0-3 %. Either reads the same.
* `docs/lines/transport.md` ends "Owed: the amendment's blind review"; this review is it. Left for the merge, as the run's
  review left the branch untouched.
