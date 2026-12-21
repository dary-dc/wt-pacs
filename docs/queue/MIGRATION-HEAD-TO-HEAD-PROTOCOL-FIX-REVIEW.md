state: done
started: 2026-12-21 18:30 UTC
heartbeat: 2026-12-21 18:32 UTC
by: Xj4tQfb4
outputs: findings in docs/queue/MIGRATION-HEAD-TO-HEAD-PROTOCOL-FIX-REVIEW.md (46899c367); claude/migrating-client-design d8c27147e (docs/lines/native.md), PR 587 not merged

## Plan

Decided by the brief: a blind read of `docs/native/evidence/migrating-client.md` §5 on `claude/migrating-client-design`
(PR 587 at `572f2afac`; the fix is `e17735bbe`..`22e19dcf7`) by a session that wrote none of §5, its review or its fix.
Each of the review's findings (`docs/queue/MIGRATION-HEAD-TO-HEAD-PROTOCOL-REVIEW.md` §Findings) checked for closure at its
line; §5 re-read against `CLAUDE.md` §Measurement, asking of each arm whether it can lose, or win, only on its merits. Read
beside it only *NM* §3–§5 (`claude/native-migration-theory`) for Q's signal and I5's fallback. Nothing edited in §5, nothing
run, not merged; blockers would append a fix row and its review.

## Closures (against `572f2afac`)

* **B1 closed.** §5.2 B's pace state asks the frames one GET per ask and holds beside them a response carrying no frame on
  the same origin; H1 checks it open and on the frames' connection (`$connection`) and that no frame lands before its ask,
  with a void-then-no-verdict path. B is no longer given a buffer the others lack. Residual in m2 below.
* **B2 closed, with M1 below.** H7 times Q's rtnetlink notice against the OS's default-network event per switch and ranks Q
  on its wait plus that lag; the untimed event-to-callback step is named for the verdict. Q's loser re-check now swaps its
  mode, sound since the signal is no longer what Q could lose on.
* **M1 (review's) closed.** Every arm runs at both settings; with the default 0 the ranked pair is the setting-1 and setting-0
  rounds of the same block and state; same-setting contrasts and each arm's 0 − 1 reported beside, the lead split.
* **m1 closed in effect, n1 below.** The check's asks, bytes and false re-dials reported per round; a 12-round no-switch dry
  run gates it.
* **m2 closed.** A refuting line now exists for every ranked cell (B's against D-today and 0.25 s; Q on appears 0.30 s; D on
  lost against D-today); counts are shares.
* **m3 closed** (0.17 s; three quarters of the pairs). **m4 closed** (commanded switch in §5.7's scope). **n1 closed**
  (D-today the anchor). **n2 closed** (the check's go/no-go is its own dry run).
* Plain-words paragraph and `docs/lines/native.md` match §5. `docs/native/design.md` §Open 1 rightly unmoved ("a request held
  open" still true). §2 B l. 131 still offers "the rest of the series asked as one ranged GET" as B's stock-server hold; §5
  supersedes it for the run and the fix was barred from §1–§4, so no finding, but the next edit of §2 should align it.

## Findings (2026-12-21, against `572f2afac`)

No blocker.

**M1. H7's fallback counts the poll period twice, so Q can lose on it.** If the events cannot be matched, "Q runs on a polled
`dumpsys connectivity` signal, its poll period added to its wait" (§5.3 H7). A Q driven by a poll already notices up to one
period after the OS does, and that delay is inside its measured wait; adding the period again puts Q behind an app (told
without polling, *NM* §3 row "what the app would do better") by up to two periods. *NM* I5 adds the period to the *derived*
`D`, where it is not yet in the number; carried to a measured wait it is double. With any period above 0.17 s, the lead
threshold, Q loses a cell by construction. *Fix:* on the fallback, rank Q on its measured wait as is (it then trails an app by
0 to one period, *theory*), and say a Q loss by less than one period is not decided in that cell; or keep rtnetlink as Q's
signal and take the lag from the `dumpsys` change's own timestamp if it carries one.

**m1. Where Q's lag enters is said in H7 only.** §5.2 points to "§5.7" for H7's lag, but §5.7 (Leads, cells) and §5.6's
refuters ("Q's median above D-today's") never say Q's wait includes it, nor at which setting D-today is paired with Q.
*Fix:* one clause in §5.7's Leads and in the refuters' header: Q's waits are with H7's lag (or the fallback); Q's refuters at
the setting 1 against D-today at the default, paired as the ranked contrast. Also say H7's choice (matched events or the
fallback) is made once, from the dry run, before the timed rounds, not per switch.

**m2. B's held response is unsized.** It shares the frames' connection (H1 requires it), so its bytes share their congestion
window; `limit_rate` has no value, and H4's warm comparison does not say B's warm frames run with it open. Too fast a body
lengthens B's frame waits (B loses on the harness); none at the switch voids. *Fix:* fix the rate low (a few hundred bytes
a second, enough for "bytes still to come" across the 20 s of a cycle), and run H4's B frames with it open, so its cost
shows in the warm median every switch wait is netted against.

**n1.** "`P_h` and `T_h` are written here before any timed round" (§5.1) leaves them unwritten now; say who writes them, from
what (e.g. D's build, from the split's round trips) and that they are fixed before D's dry run, not after it.

**n2.** A negative H7 lag (the OS's event before Q's notice) refutes H7's theory; say it is added as measured (it credits Q
with an app's earlier notice) and reported.

Held as written: interleaving (seeded permutation per round, conditions in blocks), waits only, saturation thresholds on both
hosts, dry runs for arms short of their best, H2–H6, the tie order D, B, Q, the scope. Each arm can now lose only on its
merits but for M1 (Q, fallback only) and m2 (B, if the rate is high). Not checked: the evidence files' own claims; nothing
run. `scripts/gate.sh` not run: documents only, nothing changed in §5.

## Resume

2026-12-21 18:32 UTC: findings pushed (46899c367): no blocker; M1, m1-m2, n1-n2; next: docs/lines/native.md on claude/migrating-client-design, then done
2026-12-21 18:30 UTC: claimed. Next: the brief.

## Result

Done: blind review of the head-to-head protocol's fixes (`docs/native/evidence/migrating-client.md` §5, PR 587 at `572f2afac`). Every finding of the review (B1, B2, M1, m1-m4, n1-n2) is closed at its line; no blocker, so no fix row. Findings in this file's §Findings; `docs/lines/native.md` updated (`d8c27147e`); nothing run, nothing merged.
Owed before any run: M1, H7's polled fallback adds the poll period to a measured wait that already holds it, so Q could lose a cell by construction; m1, §5.7 and the refuters should say Q's waits include H7's lag and how Q at setting 1 pairs with D-today; m2, the held response's rate unfixed (it shares the frames' connection) and absent from H4. Nits n1-n2.
Held as written: interleaving, waits only, saturation thresholds, dry runs, H2-H6, tie order, scope.

For the owner, in plain words: the two unfair advantages found earlier are gone. The HTTP/3 page option no longer gets pictures downloaded ahead, and the app's network piece is now timed from when Android tells apps, not from the earlier kernel signal. One fallback is unfair the other way. If the Android log lines can't be matched, the app piece would be charged its polling delay twice and could lose by that alone. The fix is one sentence, needed before the test runs, and nothing has run yet.
