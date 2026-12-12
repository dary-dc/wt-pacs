state: done
started: 2026-12-12 07:48 UTC
heartbeat: 2026-12-12 07:49 UTC
by: 8tYBUivY
outputs: this file; claude/bbr-host-three f7fa8e446 (docs/lines/transport.md, one line). Reviewed: claude/bbr-host-three 182cd046c (the fix, against e8ccc256d), docs/queue/BBR-HOST-THREE.md at c4555393a (against 1050c740d), against docs/queue/BBR-HOST-THREE-REVIEW.md and BBR-HOST-THREE-REVIEW/unclosed.txt, rederived.txt (2fd5d6294). Nothing run against the host; no PR (none named); nothing merged.

## Resume

2026-12-12 07:49 UTC: **done.** Nothing to resume. No fix row appended (no blocker).
2026-12-12 07:48 UTC: claimed.

## Findings

**No blocker. One minor (m1), not a fix row.** I wrote none of BBR-HOST-THREE, its review or its fix.

**How it was checked.**
1. *B1, every C ÷ B cell against the review's reader* (`rederived.txt`, **measured** by the review): `loss1-40` J1 0.87 [0.45,1.08]
   noisy, J3 0.56 noisy, F 0.93 noisy, FT 1.32 [1.07,1.56] worse; `burst1-40` J1 1.36 [1.01,1.54] worse, J3 0.82 noisy, F 1.16
   [0.94,1.22] not decided, FT 1.26 noisy. The fix words all eight so, in bbr-cost.md §BBR-HOST-THREE's Verdict and plain words,
   BBR-HOST-THREE.md Result item 6 and plain words, and transport.md's line; none calls a cell a tie. The time table above
   the Verdict already said so and is unchanged.
2. *B2, the open-session table against `unclosed.txt`*: all 20 cells (sessions without a closing row; blown range of total)
   equal; per-profile sums 42, 25, 34, 32, 14 = 147. The derived sums: random loss B 24-26 + 18-22 = 42-48 of 29 + 28 = 57,
   C 0-7 + 0-7 = 0-14 of 51; closed B 17 + 12 = 29 of 38, C 0 of 37: equal. C's open sessions at 0.00-0.05 MB: equal.
   AR against B on `burst1-40` now **not read** (18-28 of 31, 18-22 of 28); "15 of 18" scoped to closed sessions in the
   Verdict and Result item 4.
3. *m1* (window named, 2.6-3.7 s, B 2.6 R 3.3 AR 3.7 C 3.1; figures labelled derived), *m2* (read against all of B's visits,
   3 of 20 and 6 of 18 calm; 0.93 noisy), *n1* ("visits" called sessions in the correction lines): equal to the review.
4. *Nothing else changed*: the branch diff is the two files; outside the corrections only the review's commit `2fd5d6294`
   added beside its path in transport.md, which `check_links.py` needs (it passes: 0 unresolved, on 182cd046c and f7fa8e446).
   The ledger diff is BBR-HOST-THREE.md's two correction lines and the fix's status file.

**m1. The old sentences stand unmarked above their corrections.** The brief asked both "the wire table's header says
sessions with a closing row" and "each a dated correction line, the old text kept"; the fix kept the header
("**Wire, every session over 1 MB**") and the Verdict's "within the guard" as written and put each correction directly
under them. A reader of the header or the Verdict's first sentence alone still reads the old claim. Not a blocker: each
correction is adjacent and dated. If the page is touched again, a "(corrected below, 2026-12-12)" after the header and the
Verdict's first sentence would close it, `disk-access.md` §2's retracted table being the fuller model.

## Result

1. **B1 closed**: all eight C ÷ B cells worded as the rule's verdict (2 worse, 5 noisy, 1 not decided, none a tie) in the
   four places the brief names.
2. **B2 closed**: the open-session table equals `unclosed.txt` in all 20 cells (147 sessions); AR against B on
   `burst1-40` not read; "15 of 18", "0 of 37", "29 of 38" scoped to closed sessions.
3. **m1, m2, n1 closed** as the review asked. Nothing else changed but a commit beside a path for the link check.
4. **Minor (this review's m1)**: the header and the Verdict's first sentence keep the old wording, corrected in the line
   below; no fix row.
5. **Fixtures and limits**: as BBR-HOST-THREE's: `dbts_b1-q8-g8` only; the lab host (~53 Mbit/s, 2 CPUs; each profile
   the bound); one GitHub-hosted runner a profile, 4 vCPU, headless Chromium, software decode; n 1-8 per arm and cell; no
   A/A; `deep-18` void; no phone. This review compared the fix's text with the review's files; it re-ran nothing.
6. **Owner**: nothing to decide.

**For the owner, in plain words.** I checked that the corrections to the BBR-versus-modified-Cubic write-up say what the
first review found. They do: the write-up no longer claims the modified Cubic was as fast as the release on lossy links.
It now says it was slower in two of eight timings, and that the other six could not be called. The waste table now
includes the transfers cut off between test slots, number for number. One small thing: the old sentences are still there,
each with its correction on the next line, so a reader who stops at the first line still sees the old claim. That is how
the brief asked for it, so it needs no new row.
