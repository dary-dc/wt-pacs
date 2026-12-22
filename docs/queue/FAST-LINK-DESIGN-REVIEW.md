state: done
started: 2026-12-22 14:43 UTC
heartbeat: 2026-12-22 14:48 UTC
by: uZUs5JHG
outputs: docs/queue/FAST-LINK-DESIGN-REVIEW/findings.md at 468f7c1ca; PR 625 not merged

## Plan

Decides: whether PR 625 (`claude/fast-link-design` 667a42e17) is ready to merge or needs fix rows; blind (by uZUs5JHG, not vgNCJRix).
1. Code: rerun `lab/fast-link/floors.py` and its tests; check the page's every number against its output; redo the 6 mutants and look for a surviving one; look for the simpler form.
2. Sources: check each quoted source (Chromium windows, quinn's send window, `STREAM_RWND`, rig-limits §1, PR 603 medians) against the repo or the cited source, verbatim.
3. Theory: is each binding limit right per arm x rate x RTT; are theory/sourced/measured/assumed labelled; does any arm sit below its best; does the proposed run (§4) settle the claims it names, with host/client/bytes checks.
4. Scope: nothing outside the brief changed (diff vs claude/release-v0), no host named, CLAUDE.md docs rules (design.md one line, line doc), comment budget.
Checked by: findings file `docs/queue/FAST-LINK-DESIGN-REVIEW/findings.md`; end "ready to merge: branch, commit" or the fix rows appended.

## Resume

2026-12-22 14:46 UTC: 15:05 UTC: sources verified (Chromium 141/158 windows, quinn 0.11.19 send window, PR 603 medians), script reproduces floors.txt, 15 mutants run (5 survive). Next: findings.md in docs/queue/FAST-LINK-DESIGN-REVIEW/, then the fix rows and ledger.py done.
2026-12-22 14:43 UTC: claimed. Next: the brief.

## Result

Done: blind review of `claude/fast-link-design` 667a42e17 (draft PR 625). Not ready to merge: one blocker; FAST-LINK-DESIGN-FIX and its review appended. Findings: `docs/queue/FAST-LINK-DESIGN-REVIEW/findings.md`.
Held: `floors.py` regenerates `floors.txt` and every number on the page; Chromium's 6 MiB / 15 MiB windows (tags 141 and 158), quinn 0.11.19's 10 MB send window and PR 603's medians quoted as cited; the client's QUIC windows do not auto-tune (quiche source, main); nothing names a host; scope as briefed.
B1: P2 and P3 are not what the model predicts. At 1000 Mbit/s · 40 ms with the receive path at 816 Mbit/s the model itself gives H2 ×1.00 and WS ×1.06 of WT, so P2's refutation (≥ ×0.95) fires while the theory holds, and §4 would then drop the case; P3's ×1.05 line runs through its own range (×1.04–1.09). Fix: predict F per cell from the measured receive cost per MB.
M1: "our test box near 90 %" divides one machine's QUIC rate by another's TCP rate. M2: the exact series' decode (~470–660 Mbit/s, unmeasured, `link-profiles.md` §2) is left out, so the 1 Gbit/s "40 % sooner" is to the last byte, not a picture. M3: 5 of 15 mutants survive the tests, including the headline receive-path and quinn-window limits. m1–m4 minor.
Not run: gate stops at prerequisites (no WASM build), as the author's did; the new test and comment budget pass.
Plain words: the page's sums and sources are right, but the run it proposes judges the result with lines drawn inside its own predictions, so a run on an ordinary 4-core machine could say "nothing changes" when the theory says it should tie. The fix ties the verdict to the browser speed the run measures.
