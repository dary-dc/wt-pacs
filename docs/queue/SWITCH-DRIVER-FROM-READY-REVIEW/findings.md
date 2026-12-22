# SWITCH-DRIVER-FROM-READY-REVIEW: findings

This is a blind review of PR 614, `claude/switch-driver-from-ready` `e1d28c350` over `claude/lab-tools` `20fbb0c42`, done
2026-12-22 by a session that wrote none of the work. It checks the work against SWITCH-DRIVER-FROM-READY's brief
(`docs/queue-measure-2026-12-22.md`) and `docs/transport/evidence/network-change.md` §7 at `e1d28c350`.

## Claims rerun

* `switches_test.py`: 34 pass (container, Python 3.13).
* §7's offsets: `random.Random(20261221).randrange(937)` × 12 gives `[48, 694, 72, 698, 457, 574, 68, 239, 241, 134, 767, 55]`,
  which is §7's table and the test's.
* Mutants (`mutants.py` here; the code is restored after each): all six of the author's are killed (timed from the tab,
  timed from the driver's sight, one offset for every round, the same draw every round, the offset dropped, the setting
  never written). Six more of mine are killed too: no read-back stop, no read at each try, the stamp's sign flipped, the
  offset scaled wrongly, the row's offset wrong, `ready_from` always `page`. Two survive, and both are equivalent in
  practice: `randrange(pace + 1)` draws the same 12 values on this seed, and dropping the `max(0, …)` clamp only matters
  if the page's stamp came after the driver saw ready, which cannot happen on one clock (m1).
* Headless dry run (`switches_dry.sh`, three arms, `--rounds 2 --pace 200 --seed 20261221`, wifi-off@3, wifi-on@6;
  rows in `dry/rows-e1d28c350.jsonl`). The offsets were 12 and 173 ms, `Random(20261221).randrange(200)`, shared by each
  round's arms. Every row says `ready_from: page`. The page was ready 219–273 ms before the driver found its tab. Each
  switch's `at` minus the first `askedAt` was 0.9–2.0 ms past its `from_ready_s` (*measured*). Fixture: one host,
  loopback, desktop headless Chromium, switches simulated in the page, 6 tries × 2 switches. This checks behaviour only
  and is not phone time. It agrees with the author's 1–4 ms.

## Against the brief

All of the brief is met. Timing is from ready, and each round's offset comes from the seed as §7 fixes it; the rows carry
`time_base`, `offset_ms`, `ready_at` and `from_ready_s`. §7 names `t_ip`'s clock (`ip -timestamp`'s `Timestamp:` line)
and the page's build. `mobile_data_always_on` is fixed at 0 in §7: the driver writes it and reads it back before the
cell, reads it at each try, and §7 voids a try that reads anything else.

One change goes past the brief: `page.js` stamps `__wtpacsReadyAt` (one line). It is justified. Without it, the dry run
put every switch about 0.25 s late, by an amount that varied. The stamp is set in the same tick as the first ask, which
is what §7 calls ready. No other file changed beyond the brief's.

## Blocker

**B1: the driver cannot run §7's void re-run.** §7, *What voids a try*, reads verbatim: "it is run again once, in the next
round, just before its arm's own slot and with the void round's `o_r`". `switches.py` gives every try of round r the
r-th draw (`round_offsets_ms`). No flag sets an offset, and no flag starts the draw at a given round. So no invocation
can run a try at an earlier round's `o_r`. The author named this gap and left it to the run. But the phone is used in a
single sitting (§The phone: one sitting). A void there would force either a step off the protocol or a driver edit
mid-sitting, and the edit would change the build that §7's *The page's build* names. Voids are expected: the
2026-12-21 repeat had pages that were never ready.

*Smallest fix:* an explicit per-round offset, `--offsets MS[,MS…]` (one per round of `--order`, not allowed with
`--seed`, recorded as `offset_ms` the same way). A void is then re-run as its own invocation,
`--order <arm> --offsets <o_r>`, before round r+1. Add one test, kill one mutant, and give the command in the README
and in §7's void paragraph.

## Minor (none blocks)

* m1: the `max(0, …)` clamp in `page_ready` is untested, and no state of one page's clock can reach it. The simpler
  form drops it.
* m2: `--mobile-data-always-on` defaults to unset. A phone run that leaves it out records nothing per try, so §7's
  void rule cannot be applied. §7 names the flag, so this matters only to an operator who misses it. Making the flag
  required when `--simulate` is absent would close it.
* m3: when the page was ready more than a switch's `from_ready_s` before the driver found it, the switch fires at once
  and nothing marks it late. The row's `at` minus ready still shows it.
* m4: the `page.js` stamp has no JS test. Only the dry run covers it. Its rows show `ready_from: page` on every try.

## Verdict

PR 614 is not ready to merge until B1 is fixed. The fix row and its review are appended to the queue file:
SWITCH-DRIVER-FROM-READY-FIX and SWITCH-DRIVER-FROM-READY-FIX-REVIEW.
