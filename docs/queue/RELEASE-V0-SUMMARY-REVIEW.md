# RELEASE-V0-SUMMARY-REVIEW

state: done
started: 2026-12-09 01:26 UTC
heartbeat: 2026-12-09 01:28 UTC
by: EvsKzUas
outputs: findings in this file; nothing pushed to claude/release-v0, nothing merged, no PR; no blocker
## Resume
Done. Next: none for this row (no blocker, so nothing appended). The five minors are a few words each in `docs/lines/release.md` §V0; the next row that pushes to `claude/release-v0` (a gather) can carry them.

## Result

Blind review of `docs/lines/release.md` §V0 on `claude/release-v0` at `78c0175e9` (RELEASE-V0-SUMMARY, `by: 2WhSfNhH`; this session
wrote none of it). Labels: *read* (git, status files, evidence files at the named commit), *measured* (run here).

1. **No blocker.** Checked and holding (*read* unless marked): `main` `ab2cc0fb0` an ancestor of `4c07d34da`, 334 commits ahead, 0 behind;
   the 26 first-parent merges since `main` match the table's pieces; the three gathers each re-read blind (RELEASE-V0-GATHER-, -2-, -3-REVIEW,
   no blocker); every number in *Measured* found in its source: admission tie and +0.2 ms crowded, 0.97 round trips to frame 0's last byte,
   about 3 and 434 383 B for the warm list, +82 ms median on 107 407 602 B, 18 of 18 exact in about 3 to 4 s, 54 of 54 exact, 1.2 to 1.8 s
   and 9 of 9 with the corrupted fingerprint refused 9 of 9; the waiting branches' reviews (V0-TEST-GAPS-CLIENT-2-, HOST-FIRST-RUN-FIX-,
   HOST-T7-PUBLISH-, HOST-EXACT-4434-, PAINT-EDGE-ROW-, SNAPPED-QUAD-REVIEW) all done with no blocker, and no gather row queued for them;
   the idle-downloader leak (V0-TEST-GAPS-CLIENT-2-REVIEW m2) has no row; PR 509 open, draft, `claude/release-v0` into `main`, head
   `78c0175e9`, not merged. `scripts/check_links.py`: 0 unresolved (*measured*). No gate run: the commit changes one line doc only.
2. **m1, the gate column overstates three rows.** "whole, at `1e041ffce`": at `1e041ffce` the whole gate *failed* at the dependency audit
   (RELEASE-V0-GATHER-REVIEW item 3; CI 47847313699); the gather's OK was at `f3c2dced2` with the audit skipped. The first whole gate with
   the audit is `60dc748e1` (DEP-SERDE-JSON-REVIEW). Suggested: "whole but the audit at `f3c2dced2`; whole at `60dc748e1`". Later whole
   gates (`4c45b8e42`, `4c07d34da`) cover every piece, so nothing is untested.
3. **m2, T7's tie needs its scope.** "a tie (2.77 s, 54 of 54 exact)": 54 of 54 holds for all six blocks, but the tie is the one matched
   pair (blocks 1 and 6, one region, 2 768 against 2 770 ms); the other blocks follow the runner's RTT and HOST-T7-PUBLISH reads them "by
   the rule's spirit" as no cost detectable. Suggested: "a tie in the one matched pair".
4. **m3, "Not measured: T1 to T6, T8, T9, T11"** is too strong: `docs/queue/V0-INVENTORY.md` gives T1 to T5 relay or emulated
   measurements and T1 one phone on home Wi-Fi. What is missing is the deciding run (a phone, real links, the host's ceiling). Suggested:
   "Not decided".
5. **m4, stale at its commit**: "TELEMETRY-ONE-STEP-REBASE running": it was done at 00:48 (`89cc2aad0`), before `78c0175e9` (00:50); its
   review is now due.
6. **m5, for the coordinator**: the page names the lab host's link rate ("one ~50 Mbit/s host") on the branch bound for `main`;
   `docs/lines/coordination.md` keeps the host's values out of the repository. The work ledger already says it, so not a blocker;
   "one small host, its ceiling not measured" says what the reader needs (the precedent: RELEASE-V0-GATHER-3-REVIEW m1).
7. **n1**: DEP-SERDE-JSON's merge (`60dc748e1`) entered through its own review row, not a gather, so "each gather was then re-read
   blind" does not cover it; its review ran the whole gate on the merged tree, as the rule allows.
8. **Fixtures and limits**: a reading review; nothing timed, no gate (docs only), no host, no phone. The release's line doc was not edited:
   only gather rows push to `claude/release-v0`.

**For the owner, in plain words.** I re-checked the one-screen summary of the V0 branch against the record, without relying on the
session that wrote it. It is right on everything that matters: the branch contains only reviewed pieces, nothing in it is behind
`main`, every number it quotes is the number in its source, and the list of what waits is complete. Five small wordings should be
tightened when the branch is next touched: one early test run it calls whole had actually failed the library security check (fixed the
next day and passed in every run since); the "tie" between the two ways of networking the server held only in the one fair pair of
runs; several transport questions have lab measurements but no deciding run, rather than none; one row it calls running had finished;
and the page states the lab host's link speed, which we keep out of the repository. None changes what you would decide: "merge #509"
is still the one word, now or after the waiting pieces join.
