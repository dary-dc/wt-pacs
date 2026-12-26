# RECONNECT-MOVE-BY-CASE-REVIEW: findings (2026-12-26)

Blind review of `claude/reconnect-move-by-case` at `e7ea56ac5` (PR 968, draft, into `claude/reconnect-keeps-dead-wifi`),
`docs/native/evidence/reconnect-after-a-loss.md` §7–§9 and `lab/reconnect-by-case/`. No blocker.

## Checked

* **Page before the counted run.** §8's protocol is at `85b270efd` (05:22 UTC), amended at `929c1bea2` (05:45) and
  `cde130b46` (05:46); `0b8a6cb1a` only adds the second dry run's rows and two lines. The run, 51906920666, has head
  `773c7936c` and was created 06:06:05Z, after the 06:06:01 push that carried both. `773c7936c` changes the reader's
  median to `median_low` and sets mode counted; the rule (§8 *Rule*) is unchanged by it.
* **The page arm holds the change.** The patch's product hunks (`client/transport/downloader.js`, 11 lines;
  `consumer.js`, the `networkChange` key) are identical, line for line, to `claude/page-dials-at-change`'s change
  (`969e91bcf`, under `a115ef76b`) against its merge base. Only the lab page's `jump=` option is left out, which this cell does not use.
  The job log of `kind (back)` shows `git apply` changing those three files ("3 files changed, 6 insertions(+), 10
  deletions(-)"), and the page loads the patched `/client/transport/consumer.js` from that tree (`page.js` line 9).
  The switch client is built at `773c7936c`, which holds the fix `099f0482b`.
* **Interleaved.** In each of the five kinds, `tries.jsonl`'s plan equals `random.Random(20261226).sample` of the six
  tries, round by round, and the 90 rows run in exactly that order. The same order is used in every kind, as §8 says.
* **Recomputed.** `by_case.py read` reproduces each kind's committed `read.jsonl` byte for byte. An independent
  reader takes the change from the client's own `switch` row rather than the cutter's clock. It recomputes the
  added wait of all 287 finished Rust tries, and none is off by more than 15 ms. From the pairs: every n, every
  within/shorter/longer count and every verdict in §9's table match. So do the medians and the failure counts (page
  17 = 12 fills + 5 reads; Rust 6 of 53, 6 of 26 fills). The both-fill move's next frame comes 0.45–1.19 s after its
  first `change`, and 0.19 s in one try. The reconnect's comes 0.23–0.28 s after. The derived figures recompute:
  X(F) 0.243 s, 14.57 s a fill, 1.27 × 0.20 ≈ 0.25 s an hour.
* **§7.** Its cited numbers are at their lines. `native-transport-arms.md` line 446 holds NQR's 23.85 (23.63 to 24.05)
  and G 24.50. `native-gain-android.md` line 120 holds reconnect's 126–245. This page's §6 holds NQR's 0.14 (0.14 to 0.19) and G 1.05.
* **Code.** `by_case_test.py`: 13 tests pass. Seven mutants were redone and each fails a test: the failed-pair 0
  removed; `<=` made `<` at the bar; the seed dropped; the page's unfinished never taken; the usual gap 0; the
  frame-missing check off; the ⌈3n/4⌉ made n/2.
* **Nothing outside the brief.** Merged in a scratch tree onto `claude/reconnect-keeps-dead-wifi` (clean, no conflict).
  Outside the harness, its rows and the evidence file, it changes only `docs/lines/native.md` (12 166 B, within
  12 288) and one line of `docs/native/design.md`. The gate on that merged tree is in `gate.log` beside this file.

## Findings

* **M1 (not blocking): §9's theory for `both` in a fill names a cause the code rules out.** It says "quinn's estimate for
  the new path starts at its 333 ms default". On this rig the server sees one address before and after the change:
  both networks reach it through the emulator's one NAT, as §9 itself says. Quinn keeps the RTT and congestion state
  for such a change: "Reset rtt/congestion state for new path unless it looks like a NAT rebinding"
  (quinn-proto 0.11.19 `connection/mod.rs`, quoted verbatim in the context of `patches/quinn-proto-0.11.19-port-only-mapped.patch`
  on `claude/release-v0`; `docs/app/decision.md` line 119: "**kept** for an IPv4 client"). So the 0.42 s has no
  cause on file. Its other half (state carried across the 5 s outage, such as a backed-off PTO) stays theory. The move arm
  may be below its best in that one cell. The decision does not move: the rule's named kind is Wi-Fi's return in a fill,
  and the recommendation stands on what moving saves there, at most 0.25 s an hour. But the sentence "What the move gains
  ... is smaller than one loss in a fill after both networks drop, on this rig" weighs a loss that may belong to this
  implementation. Fix in wording: drop the 333 ms clause, say the cause is not found, and let the recommendation rest on
  the saving alone. No reader pays for it, since the first version does not move, so no fix row.
* **m1: the paired medians are `median_low`, not labelled.** It differs in one cell: `silent` read, page less
  reconnect, n = 14: +7.96 s quoted, median +8.43 s.
* **m2: §Names.** `RECONNECT-CASES-HOW-OFTEN` and `SWITCHES-HOW-OFTEN`, queue rows, appear twice each in §8–§9 under
  `docs/` (the base held none there). Name the evidence files instead (`switches-how-often.md` is already named).
* **m3: §9 `silent`: "so no cell decides".** The table's `silent` read, page against reconnect, is decided (page
  longer, 11 of 14). Read: "no move-against-reconnect cell decides".

These are wording only, for the row that gathers minors (§Rules of this file).

ready to merge: claude/reconnect-move-by-case, e7ea56ac5
