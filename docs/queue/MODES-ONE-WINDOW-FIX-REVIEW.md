state: done
started: 2026-12-10 18:03 UTC
heartbeat: 2026-12-10 18:05 UTC
by: ftjuQdVb
outputs: this file; claude/modes-one-window ab2f7fe1e (docs/lines/client.md); nothing built, nothing run, no fix row (the loop's second round)
## Resume
2026-12-10 18:03 UTC: claimed (queue-2026-12-09.md: HOST-OUTAGE and RANKED-DEEP-CAUSE running, the rest not yet due or waiting on needs). Next: read claude/modes-one-window 7c32d8529 against docs/queue/MODES-ONE-WINDOW-REVIEW.md.
2026-12-10 18:05 UTC: done. Read `12d118c70..7c32d8529` (word diff) against MODES-ONE-WINDOW-REVIEW, `claude/release-v0:lab/window-v0/jump-1202-summary.txt` and `jump.mjs` (lines 34, 108-114), `claude/modes-one:lab/modes/summary-1206.txt` and `docs/client/evidence/one-mode.md`, the code at `71a3c6d7e` by `git grep`. On the tip: `scripts/check_links.py` (0 unresolved), `check_personal_paths.sh`; the rest of the gate not run (docs only). Nothing to resume.
## Findings

Read by a session that wrote none of MODES-ONE-WINDOW (`iQbFugXe`), its review (`wGYWtvWH`) or its fix (`A7axCX1A`).

**Nothing else changed**: the diff `12d118c70..7c32d8529` touches `docs/client/evidence/ask-model.md` §13 (every hunk from line 949) and
the client line's entry; each correction dated in place, the old text quoted.

**B1 closed.** No line now says V runs P's path on `dbts_c1-q8-g8-cut`; §13.1 names only `dbts_a1` and the clips (as §12.13's table:
"`dbts_a1` and the clips run today's path"). Every V ratio on `dbts_c1` in the summary is carried: J1 ×1.574 LTE, ×2.144 LOSS; J2 ×1.886
LTE, ×1.082 LOSS (WORSE, ±7.7 %); S LTE a tie (forward ×1.071, back ×0.960). §13.2's J2 row flags `dbts_b1` LTE ×1.061 past ±5.4 %. "Every
jump it was timed on" holds: `dbts_c1` ran J1, J2 and S only.

**B2: O3 closed, O1's X closed, O1's clock opens B3.** O3's list equals every cell where F beat P (summary-1206 and §12.14): `g1` LOSS R
×0.84, T ×0.89, B ×0.63; `g1` CLEAN B ×0.74; `g8` R LTE ×0.88, CLEAN ×0.92; J2 ×0.744, ×0.723, ×0.664; J3 LTE ×0.821, CLEAN ×0.724; CLEAN's
first picture (J1 ×0.917, `g1` RT −77 ms); the long clip's cine on CLEAN (+2 on time). Its rule now keeps the switch on any regression. O1
leaves X out until the pause is built and keeps `?fill=0` for the exact press until then: it no longer fails by construction.

**B3 (blocker, opened by the fix): O1's aligned clock moves the jumps before the fill, so its J cells stop timing what V is refused for.**
O1 now issues "every arm's jump at the same time after frame 0 is shown", with the cells' offsets unchanged (J1 at 0.5 s, J3 at 2 s).
`jump.mjs` 34 and 112 time P and V from the decode part's fill, and the summary puts that fill well after frame 0 shown (medians,
fillMs − firstShown): `dbts_b1` LTE 2 586 − 1 414 = 1.17 s, LOSS 12 011 − 2 348 = 9.7 s, CLEAN 1 940 − 507 = 1.4 s; `dbts_c1` LTE
1 980 − 1 182 = 0.8 s, LOSS 6 643 − 1 402 = 5.2 s (derived). So J1 at 0.5 s lands before the fill on every form of both series, where the
keep part has not started (§12.13: it runs "once the decode part owes nothing"), and `dbts_c1` is not held yet; J3 at 2 s lands before
LOSS's fill, so it cannot jump into what V keeps. The ×3.51 / ×4.59 and the `dbts_c1` ×1.57-2.14 come from jumps behind the keep part or
into the held series; O1 as written would not reproduce either, and a pass would license "V replaces P and F" on the far jump without
timing it where V lost. The review asked for F on P's and V's clock (or F out of the J cells); the fix moved P and V onto F's.
*Fix sketched* (a clause of O1): keep each J offset after the decode part's fill (§12.14's clock) for P and V, and issue F's jump at the same
time after navigation as the interleaved P visit's fill plus the offset (F has no fill); or keep frame 0 shown as the clock and set each
offset past the slowest arm's fill per form, said with the medians above. The rule as it stands.

**m3 (minor).** §13.8 ("because it read the frame back from its own cache") and §13.4 ("V's cache read cost the jump") state a cause;
§12.14 says the cache's way was slower, "measured, not diagnosed: OPFS read, the decode's start, or the order", and §13.2's read-across
keeps that. One clause each: "it read the frame back from its own cache, and that was slower (why is not known)".

**m1, m2 closed.** The 20 product lines naming `fillMode` reproduced (`controller.js` 9, `viewer.js` 7, `view.js` 2, `view-worker.js` 2 at
`71a3c6d7e`); every place m1 names exists there (`downloader.test.mjs` 11 `keepAhead`, `crafted.mjs` 81/143/147 run by `gate.sh` 163,
`check.mjs` 5/91's flags, `levers.js` 33, `levers.test.mjs`'s on-demand test (gate 245), `hooks.js`, `check-page.js` 23, `viewer.js`
204-205, the two summaries, README 3, `client.md` 4, ARCHITECTURE 2). m2's four readings equal their sources (CLEAN J3 first picture ×0.933;
F `g8` CLEAN T +316 ms ×1.23; LOSS back ×1.089; the clock caveat in §13.1).

## Result

1. **B1 closed**: `dbts_c1`'s V ratios all carried (J1 ×1.57/×2.14, J2 ×1.89/×1.08, S a tie); V runs P's path only on `dbts_a1` and the clips.
2. **B2**: O3 closed (every one of F's wins listed, a regression on any keeps the switch); O1's X closed (left out until the pause is built).
3. **B3, opened by the fix**: O1 times every jump from frame 0 shown with the old offsets, which puts J1 (and LOSS's J3) before the decode
   part's fill on every form (0.8-9.7 s later, derived from the summary's medians): the keep part and the held series are not reached, so
   O1 could pass V on the far jump without timing it where V lost. Fix sketched above (one clause of O1).
4. **m3**: §13.4 and §13.8 state the cache read as the cause; §12.14 says not diagnosed. m1, m2 closed. Nothing else changed.
5. This is the loop's second round: **MODES-ONE-WINDOW is `blocked` for the owner on B3** (no fix row appended). The answer, no, stands.
6. **Fixtures and limits** (the cited runs', unchanged): `dbts_b1-q8-g1`, `-g8` and exact, `dbts_c1-q8-g8-cut` (8-9 runs a side, P and V only),
   `usb_cine_long-q8-g8` (lossy-sourced), `uscine_crc1-q8-g8`; one 4-vCPU cloud container, software decode, headless Chromium, a userspace
   relay (CLEAN decode-bound). This review ran nothing.

**For the owner, in plain words**: the fix corrected the page well: it now says the window also slows a far jump on a small volume held
whole, its numbers match the runs, the deletion list is complete, and the on-demand comparison now covers every place on demand was
better. One new problem came with it. To compare the three behaviours fairly, the fix starts every jump's clock when the first picture
appears; but the default and the window used to jump only after their first download finished, and that finish comes 1 to 10 seconds
after the first picture. With the old delays kept, the proposed run would jump before the window starts sending ahead, the very moment
where it lost, so the window could pass a test that never looked at its weakness. The fix is one clause (keep the jumps after the first
download, and give on demand the same moment). It is the second round, so it is yours to decide; also, two sentences say the cache read
caused the slowdown, where the run only measured that it was slower.
