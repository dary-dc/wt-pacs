state: done
started: 2026-12-27 23:17 UTC
heartbeat: 2026-12-27 23:23 UTC
by: 2eurMH5Z
outputs: claude/work-ledger 1f2dbd8298 (findings, tools), 21b5ca321a (fix rows); reviewed claude/controllers-same-start b030766a5b (PR 1081), not merged

## Resume

2026-12-27 23:22 UTC: recompute done: order 48/48 rounds from seed, banners 240/arm, 64 cells' winners and medians equal summary.py, counts 8/11/24/28, phone BB,B; CI gate (product) red on check_links (lab README:3); next: findings.md + recompute.py to ledger, fix rows appended, done
2026-12-27 23:18 UTC: claimed 23:18; reading claude/controllers-same-start b030766a5b (rows, run.mjs, summary.py) and ledger protocol/page; next: independent recompute in scratch (order from seed, banners, medians, pairs, losses), then findings
2026-12-27 23:17 UTC: claimed. Next: the brief.

## Result

Done. Blind review of `claude/controllers-same-start` `b030766a5b` (PR 1081): `docs/queue/CONTROLLERS-SAME-START-REVIEW/findings.md`, with its own `order.mjs` and `recompute.py` (ledger `1f2dbd8298`).
Held (measured, from the rows): protocol committed 20:04:11 UTC, first counted visit 20:04:38Z; all 48 rounds' order redrawn from the seed exactly; every arm proved by its banner (240 rows each; C12's unset start is quinn's 12 000 B at `edf816bd5`); 25 voids each a relay p99 over 1 ms, 0 errors, every frame exact; all 64 cells' winners and medians, and the losses BB 8, B 11, C 24, C12 28, equal to the summary; the phone's two, `bbr-bound` then `bbr`, follow from the rule as written. Counting the voids too: B 12, BB 8, C 25, C12 28, the same two.
Blocker B1: CI's `gate (product)` is red on the PR (run 52186614758): `check_links.py` cannot resolve the ledger path on `lab/controllers-same-start/README.md` line 3.
Minors m1–m5: arms listed as winners where voids left under 5 pairs (B on `w4d`'s fast-scroll stop, median 2 752 against 1 536); voids lean to B (10 of 25); the run's start time; prediction 1's "C ahead of BB" is by median only; `design.html`'s server box and the transport line doc's T1 owed run are stale.
Fix row CONTROLLERS-SAME-START-FIX and its review appended (ledger `21b5ca321a`). Not ready to merge until B1 is fixed. The line doc was not touched here: it sits at 12 273 of 12 288 bytes and is another row's branch, so the fix row updates it.
Fixtures: one 4-core cloud container, a userspace relay at or under 35 Mbit/s, headless Chromium, one 16-frame synthetic series; no phone; no rerun.
In plain words: a session that did not run the comparison redid it from the raw rows, and it comes out the same. `bbr-bound` loses least and plain `bbr` comes next, so both go to the phone. One broken path reference turns the automatic check red, and a few table cells call an arm a winner where too few visits were left to judge. Neither changes the result.
