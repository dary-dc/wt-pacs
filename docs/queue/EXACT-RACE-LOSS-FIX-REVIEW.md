state: done
started: 2026-12-06 11:06 UTC
heartbeat: 2026-12-06 11:07 UTC
by: QTzK9eRM
outputs: findings in this file (read at claude/exact-race-run 6941f78f6 against a48c76c15); nothing merged, nothing pushed to the run's branch; no row appended (no blocker)
## Resume

Done 2026-12-06 11:07 UTC. No blocker, so the fix loop ends here. Nothing owed by this row.

## Findings (by a session that wrote none of EXACT-RACE-LOSS, its review or its fix)

Fixtures and limits are the run's own: `lab/exact-race/rows/race-{18m,103m}-46-20{,-loss1}-1206.jsonl` (the 240 loss rows and
the loss-free contrast), `dbts_b1` with its view at Q 8 G 1, one 4-core cloud host, headless Chromium, the userspace link with iid
loss. Nothing re-run but `owed.py`; text checked only.

**Scope held.** `git diff a48c76c15 6941f78f6` touches two files, `lab/exact-race/README.md` and `docs/lines/client.md`; no row,
summary, rule or verdict outcome changed. The commit's author and committer are the project's; no trailer.

**owed.py reproduced.** `docs/queue/EXACT-RACE-LOSS-REVIEW/owed.py` run on the four row files at `6941f78f6` gives `owed.txt` byte
for byte.

**B1 closed.** `server/src/transport/restart.rs` at `6941f78f6`, `on_sent`, line 66, verbatim: "Nothing was owed before this send:
an idle spell is no outage." The README quotes it exactly; candidate (1) is marked excluded by the code, the first text kept as
*Was* (the `docs/adr/disk-access.md` §2 model); the plain words no longer give the idle restart as the reason.

**M1 closed** (*derived*, owed.txt): owed at the rest press 10/10 for `base` at both rates and for `pauseIw` but 8/10 on its first
rest press at 103 Mbit/s; `Cpause` 2, 1, 1, 0 of 10, the README's "0 to 2 of 10"; loss-free 0/10 everywhere. A's refill on the
rest loads 13.1 to 20.9 s, the README's "13–21 s".
**M2 closed**: Cpause's refill 9.58 and 9.58 s against a press at 10.03 s, 15.96 and 15.75 s against 16.90 and 16.46 s: the
README's "9.6 and 9.6 s against 10.0 s; 16.0 and 15.8 s against 16.9 and 16.5 s". *Was* kept.
**M3 closed**: the new column's eight C / A pairs are owed.txt's `Cpause` / `pauseIw` medians exactly (18 Mbit/s 4/7, 9/11.5,
6.5/10.5, 12/14.5; 103 Mbit/s 4/7.5, 9/12, 7/9.5, 12.5/15); A is `pauseIw`, the table's *A best* column, consistent; 15 in every
arm loss-free. The unequal work is stated under the table.
**M4 closed**: 1.22 · 1200 B · 8 / 0.046 s / √0.01 = 2.55 Mbit/s, 2.15 MB in 6.75 s (*derived*, recomputed); A best 2.7 to 4.8 s
and `base` at most 5.9 s, under it on every press, so "not a bound" is true; the old "*Confirmed*" kept as *Was*.

**n1 (nit)**: "the press comes about 10 s (first) and 16–17 s (second) after the jump": owed.txt's medians for the second rest
press are 15.6 to 16.9 s. No conclusion moves.
**n2 (nit)**: the plain words call the relay hop "the likeliest cause left"; §Why leaves two candidates, the lab C's hop and an
unnamed window-state difference, both untested. The plain words could say "one of two untested causes". The review's own plain
words said the same; not a blocker.

## Result

EXACT-RACE-LOSS-FIX-REVIEW, done, no blocker: the fix loop closes. B1 is closed against `restart.rs` (the quote is verbatim);
M1 to M4 match `owed.py`'s output, which reproduces byte for byte on the rows; the plain words are true to the rows; only the
README and the line doc changed, nothing else. Two nits (a 15.6 s rounded into "16–17 s"; the relay hop called likeliest where
two untested causes remain). The verdict stands: under 1 % random loss the lab's C is a trade-off for the owner, provisional,
reading B. Fixtures: `dbts_b1` only, one cloud host, headless Chromium, the userspace link; nothing re-run.

In plain words, for the owner: I checked the corrections to the lossy-link race write-up and they are right. The quoted line of
server code says what the write-up now says it does (a quiet line is not treated as a lost one), and every count the write-up
added (how often the view was still downloading when the button was pressed, how many view frames each version got) comes out the
same when I rerun the counting script on the raw rows. The race's verdict did not change: on a link losing one packet in a
hundred, the test version of the shared line was slower than today's separate line, so it is a trade-off for you to weigh, not a
winner. Why it is slower is still unknown; the test build's extra relay hop is one of two untested suspects.
