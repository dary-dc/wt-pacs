state: done
started: 2026-12-21 17:51 UTC
heartbeat: 2026-12-21 17:54 UTC
by: bJ7PWNoW
outputs: findings in docs/queue/MIGRATION-HEAD-TO-HEAD-PROTOCOL-REVIEW.md (claude/work-ledger 6c3152bef); fix rows appended 30699ce75; claude/migrating-client-design 6bbd12f37 (docs/lines/native.md), PR 587 not merged

## Plan

Decided by the brief: a blind read of `docs/native/evidence/migrating-client.md` §5 on `claude/migrating-client-design`
(PR 587, `bfb53fcb6`..`c982ea411`; the tip `6b570e4db` changes only `docs/lines/native.md`) against `CLAUDE.md`
§Measurement and `docs/native/design.md` §Open 1, asking of each arm whether it can lose, or win, only on its merits.
Read beside it only what §5 leans on: *NM* §3–§5 (`claude/native-migration-theory` `18a08d1a4`) for Q's signal and setting.
Findings here, blockers appended as a fix row and its review; nothing edited on PR 587, nothing run, not merged.

## Findings (2026-12-21, against `c982ea411`)

**B1. B's pace cells time read-ahead, not migration.** §5.2 fields B at the pace as "the rest of the series as one ranged
GET read at the reading pace". The page's slow read does not hold the server back: the QUIC stream's receive window is the
network stack's buffer, not the page's `ReadableStream`, so the server sends up to that window ahead of the page's reads
(*theory*: §2 B itself leaves "whether Chromium's receive window lets the server finish that body" unread). Then either the
body completes before the switch (H1 catches it: no request held), or frames already buffered at the switch are read with no
wait, so §5.5's *ask → last byte* is zero or negative for them while Q and D, asking one frame per 937 ms, carry nothing ahead.
B can then win the first-ranked cell on a buffer the other arms are not given. H1 tests only "bytes still to come > 0", which
read-ahead passes. *Fix:* keep the frames' GETs one per ask, as for the other arms, and hold the request apart from them: a
held response on the same origin that carries no frame (on stock nginx, e.g. a large unrelated body under `limit_rate`, *theory*),
open at every switch; H1 then checks it is open and on the frames' connection (one connection per origin, §2 B's own open point),
and the rows record no frame byte landing before its ask.

**B2. Q can win on a notice no app has.** Q's signal is rtnetlink (§5.2), which *NM* §3 sources as closed to apps: "Apps cannot
use the bind() function on NETLINK_ROUTE sockets." (Android 11 and higher, quoted there). *NM* §4 says its formulas read `D_rt`
for `D_os` in the CLI. The rule ranks Q on `D_rt`; the 0.15 s lead it requires is meant to be "the noticing term" (§5.7), but
the part of it that is `D_os − D_rt` (the kernel's rule change ahead of ConnectivityService's callback to an app) is a lead an
installed A or C would not have. §5.7's loser re-check swaps Q's signal only if Q *loses*. *Fix:* an intervention before the
timed rounds, from the rows §5.5 already keeps (the rtnetlink events with their kernel order and `adb logcat -b events`'s
default-network lines): the lag from Q's notice to the OS's default-network event, per switch. Q is ranked on its wait plus
that lag (or on a polled `dumpsys connectivity` signal, its period added, as *NM* I5's fallback), and the verdict says so.

**M1. The deciding contrast crosses the setting, unpaired and mislabelled.** Q is read with `mobile_data_always_on` 1, B and D
"at the phone's default" (§5.4, §5.7). A round holds one condition, so if the default is 0, Q's rows and B's and D's come from
different rounds, and "paired by round" names no pairing (which round of which block). And the setting shortens `S` for every
arm on the phone (*NM* §1: "for fast network switching"), so a Q lead read across settings is the setting's share plus the
client's, not "the noticing term". *Fix:* pair within a block (the setting-1 and setting-0 rounds of the same block, same
switch and state); report beside it the same-setting contrasts (Q against B and D at 1, and at 0), so the lead splits into
what the setting gives every arm and what Q adds; state the phone's default before the run decides which contrast ranks.

**m1. D at its best has an uncounted cost.** D's liveness check is tuned by `P_h`, `T_h` "set by the split's rows" (§5.2), but
nothing in the split's rows times a false re-dial, and §5.5 counts neither the check's bytes nor its false re-dials. A small
`P_h` wins D the wait for free. Fix `P_h`, `T_h` before the run, and report per round the check's asks and false re-dials
(a re-dial with no switch in the window).

**m2. Not every cell can be refuted.** §5.6's B column gives terms, not bands, on both pace cells, and "Chromium probes back"
is not a number; Q on Wi-Fi appears and D on Wi-Fi lost have no refuting line in "What refutes each". Each cell the rule ranks
needs a value that, if seen, says the theory was wrong (or a line saying the cell is descriptive and why).

**m3. The rule's constants.** The 0.15 s lead is called "the top of" *NC* §4's 0.05–0.17 s, whose top is 0.17 s; and "positive
in at least 9 of 12 rounds" has no reading for a cell of 6–11 rounds, which §5.4 allows. Say 0.17 s or why 0.15 s, and give the
count as a share (at least three quarters).

**m4. The switch is commanded.** `svc wifi disable` tells the OS at once; a reader walking out of range fades, where `change` and
rtnetlink may lag and D's liveness check is the arm built for it (§2 D). The scope (§5.7) should say the verdict holds for a
commanded loss only, Wi-Fi fading untested.

**n1.** §5.7's choice runs over "the arm that no other arm leads": say D-today is the anchor, not a candidate.

**n2.** §5.1 reads *NC* §6 items 1–3 for D's three changes, while §5.2 also waits on the liveness check, which no *NC* item
tests: say where its go/no-go comes from.

Held as written (no finding): every arm once per round in a seeded permutation and blocked conditions (interleaving); waits only;
both hosts' saturation with thresholds; a dry run for any arm short of its best; H3–H6 as stated; the scope's Android-only line;
the order D, B, Q at a tie (least built first). Not checked: the evidence files' own claims (reviewed elsewhere); nothing run.
`scripts/gate.sh` not run: documents only, nothing changed on PR 587.

## Resume

2026-12-21 17:53 UTC: findings pushed (6c3152bef): B1, B2, M1, m1-m4, n1-n2; next: append MIGRATION-HEAD-TO-HEAD-PROTOCOL-FIX and its review to docs/queue-network-change-2026-12-20.md, then done
2026-12-21 17:51 UTC: claimed 17:52; reading §5 of docs/native/evidence/migrating-client.md on claude/migrating-client-design (c982ea411) and docs/native/design.md §Open; next: findings in status file
2026-12-21 17:51 UTC: claimed. Next: the brief.

## Result

Done: blind review of the head-to-head protocol (`docs/native/evidence/migrating-client.md` §5, PR 587 at `c982ea411`); findings in this file's §Findings; nothing run, nothing merged; `docs/lines/native.md` updated (`6bbd12f37`). Fix row and its review appended (MIGRATION-HEAD-TO-HEAD-PROTOCOL-FIX, -FIX-REVIEW).
Blockers: B1, B's pace cells time read-ahead (the held ranged GET buffers frames ahead of the reader's ask, which Q and D are not given); B2, Q is ranked on rtnetlink, a notice apps cannot bind (Android 11+, quoted in NM §3), with no intervention netting it out. Major M1: the deciding contrast crosses `mobile_data_always_on`, unpaired, and its lead is not only "the noticing term". Minors m1-m4 (D's liveness cost uncounted; cells without refuters; 0.15 vs 0.17 s and 9-of-12 on short cells; commanded switch only), nits n1-n2.
Held as written: interleaving, waits only, saturation thresholds, dry runs for short arms, H3-H6, Android-only scope, the tie order.

For the owner, in plain words: the final test is well shaped (every option takes turns through the same network switches, on one phone, with the rule fixed in advance), but two options could win it unfairly as written. The "page fetching over HTTP/3" option would read pictures the phone had already downloaded ahead, so it would look like it never waits when the others must; it needs a request held open that carries no picture. And the app's network piece is told of the switch by a kernel signal that a real app is not allowed to use, so it could look faster than an app would be; its time should be counted from the moment Android tells apps. Both are fixes to the written protocol, queued; nothing has run.
