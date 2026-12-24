state: done
started: 2026-12-24 09:47 UTC
heartbeat: 2026-12-24 10:07 UTC
by: 793yQs1T
outputs: review of claude/native-shared-switch-parts f35462251, PR 788; ready to merge; findings docs/queue/SWITCH-CLIENT-SLOW-LINK-DROPS-REVIEW/findings.md

## Plan

Decided: whether `claude/native-shared-switch-parts` at `f35462251` (PR 788) is ready to merge after SWITCH-CLIENT-SLOW-LINK-DROPS.
1. The diff `49d5e43e4..f35462251`: only `lab/switch-client/src/run.rs`'s test relay, §7/§7.2 and the line doc change (nothing else).
2. The dropping socket shown again with a per-socket drop poller of this review's own (`/proc/net/udp` drops column), test alone.
3. Counts rerun interleaved in a seeded order, before `49d5e43e4` (relay mutated back) and after `f35462251`: the test alone
   (relay socket drops, pass/fail), and a smaller whole-suite pass (failures, kernel RcvbufErrors); the author's tsv recomputed.
4. Simpler form looked for (e.g. a larger SO_RCVBUF on the relay's socket instead of a thread).
Ends "ready to merge: branch, commit" or fix rows. No phone, no lab host.

## Resume

2026-12-24 10:00 UTC: alone rows at ledger 6b2acb6fe (after 0 drops 15/15, before 31-96 15/15, all pass); suite 20 rounds running in /tmp/claude-0/rev (runs.py); then suite.tsv to ledger, findings, result
2026-12-24 09:52 UTC: author tsv recomputed (matches §7.2); running review rerun: cd /tmp/claude-0/rev && python3 -I runs.py 15 20 (alone.tsv, suite.tsv; builds /tmp/tgt-a f35462251, /tmp/tgt-b 49d5e43e4 in worktrees /tmp/wt-a /tmp/wt-b)
2026-12-24 09:47 UTC: plan pushed; next: worktrees /tmp/wt-b (49d5e43e4) /tmp/wt-a (f35462251), build switch-client tests, recompute author tsv
2026-12-24 09:47 UTC: claimed. Next: the brief.

## Result

No blocker. Ready to merge: claude/native-shared-switch-parts, f35462251 (PR 788); not merged (§Merges).
Nothing else changed: the diff from 49d5e43e4 is the test relay inside run.rs's mod tests, shared-switch-parts.md §7/§7.2, the line doc; CI gate run 51555370133 on f35462251 green.
Dropping socket shown by this review's own poller (/proc/net/udp each ms): before, 31-96 drops a run all on the relay's connected socket to the server, 0 on the others; after, 0.
Rerun interleaved (seed 20261225, one cloud container, 4 CPUs, debug, loopback): test alone 15 each, drops 31-96 every run before / 0 every run after, failed 0/15 both; whole suite 20 each, failed 0/20 both, kernel RcvbufErrors median 201 093 before / 57 433 after. The author's tsvs recompute to §7.2's numbers; their 1 of 18 after is not reproduced (0 of 20).
Simpler form: a larger SO_RCVBUF is clamped by the host's rmem_max without privilege; the reading thread is host-independent. Kept.
Minors m1 (the reader thread never ends after its test), m2 (four-line doc comment in mod tests): docs/queue/SWITCH-CLIENT-SLOW-LINK-DROPS-REVIEW/findings.md.
In plain words: the test's stand-in slow network was losing packets because it read them too late; it now reads them on its own thread and loses none, checked again independently. No product code changed, nothing for a reader.
