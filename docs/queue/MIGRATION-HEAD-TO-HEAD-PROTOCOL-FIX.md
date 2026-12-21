state: started
started: 2026-12-21 18:25 UTC
heartbeat: 2026-12-21 18:27 UTC
by: xwpcucsu
outputs: claude/migrating-client-design 035506452, PR 587 not merged

## Closures (2026-12-21, `docs/native/evidence/migrating-client.md` on `claude/migrating-client-design` at `572f2afac`)

Plan as the brief's; lines below are the file's at `572f2afac`. Nothing outside §5 of that file and `docs/lines/native.md` changed;
`docs/native/design.md` §Open 1 not moved (B there is still "a request held open").

* **B1** closed, l. 288 and l. 301: B at the pace asks the frames one GET per ask, as Q and D, and holds beside them a response
  that carries no frame, on the same origin (stock nginx: a large unrelated body under `limit_rate`, *theory*). H1 now checks at
  every switch that it is open and on the frames' connection (nginx's `$connection`, *theory*) and that no frame byte lands
  before its ask; a failure voids the round once, then B's pace cells get no verdict; a frame before its ask voids B's pace rows.
* **B2** closed, l. 287, l. 306 (new H7), l. 375: the lag from Q's rtnetlink notice to the OS's default-network event in
  `adb logcat -b events`, per switch; Q is ranked on its wait plus it, or on *NM* I5's polled `dumpsys connectivity` fallback
  with its period added if the events cannot be matched. The lag from that event to an app's callback is untimed and the
  verdict must say so. Q's loser re-check swapped from its signal (now the ranked signal's lag) to the mode *NM* §5.3 did not choose.
* **M1** closed, l. 322 and l. 366-370: every arm runs at both settings; with the default 0, a pair is the setting-1 and
  setting-0 rounds of the same block and state; Q against B and D at the same setting (1 and 0) and each arm's 0 − 1 are
  reported beside, splitting the lead into the setting's share and Q's.
* **m1** closed, l. 279, l. 289, l. 340: `P_h`, `T_h` written in the file before any timed round; per round the check's asks,
  bytes and false re-dials reported beside D's waits.
* **m2** closed, l. 346, l. 348, l. 350-356: B's two pace cells carry bounds against D-today (Wi-Fi lost: below D-today; appears:
  below 0.25 s, *theory*), and refuters added for B and D on Wi-Fi lost and Q and B on Wi-Fi appears; counts as shares.
* **m3** closed, l. 361-364: 0.17 s, the top of *NC* §4's 0.05-0.17 s; "at least three quarters of the cell's pairs"; the
  lead above it named as the setting's share plus the noticing term, split per M1.
* **m4** closed, l. 383-385: the scope says the switch is commanded; Wi-Fi fading untested.
* **n1** closed, l. 371: D-today the anchor, not a candidate.
* **n2** closed, l. 279-281: the liveness check's go/no-go is its own no-switch dry run (12 rounds, no false re-dial), not an *NC* item.
* Plain words (l. 409-413) and `docs/lines/native.md` §Owed runs updated. `scripts/gate.sh` not run: documents only.

## Resume

2026-12-21 18:27 UTC: B2, M1 closed (035506452); next: m1-m4, n1-n2, plain words, docs/lines/native.md
2026-12-21 18:26 UTC: B1 closed (e17735bbe on claude/migrating-client-design); next: B2 (H7, Q ranked with the lag to the OS event), M1, m1-m4, n1-n2 in docs/native/evidence/migrating-client.md §5
2026-12-21 18:25 UTC: claimed. Next: the brief.

## Result
