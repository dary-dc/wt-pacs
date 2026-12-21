state: done
started: 2026-12-21 17:46 UTC
heartbeat: 2026-12-21 17:49 UTC
by: XybrYkaV
outputs: claude/network-change-theory 9bded668d (PR 576)

## Checked: CLAUDE.md §Measurement, point by point

* **Interleave the variants.** The reading cell rotates its five arms by round (each arm twice in each position over 10
  rounds); the fill cell runs its two arms in ABBA order. One warm-up round per cell (C7) so no arm meets a cold store.
* **Mutate every new test.** No test is written here (a protocol); the driver's tests are the driver row's, mutated there.
* **Page-cache eviction is not a test lever.** Nothing is evicted; C7 warms the store for every arm alike.
* **Latency or throughput, not both.** Every quantity is a wait; the fill cell's rate is recorded only to say whether
  the host binds.
* **Where the host saturates.** The path's ~53 Mbit/s UDP cap (measured from runners, not the phone) named; the
  reading cell sits far under it; the fill cell claims nothing on rate past 45 Mbit/s.
* **Choose so none loses to its build.** The arms are one page and one client, differing by query only (PR 583's
  options, under their own review); a change arm with no `change` row is void, not a loss; each loser re-checked once
  for an option that did not fire or fired late. This session builds and runs nothing.
* **Fixtures and limits** in §7's head: one phone, Chrome, carrier, home Wi-Fi, one host; `usb_cine` lossy-sourced
  (timing only); `dbts_a1` for the fill if served, else 4's verdict scoped to frames ≤ 262 144 B.
* **§6 unchanged**: every prediction and refutation quoted verbatim in §7's verdict rules; tolerances only where §6
  names none (3's partial fall, reported, not a refutation; 2's miss above 3R).

## Resume

2026-12-21 17:49 UTC: 18:10 §7 pushed at 9bded668d on claude/network-change-theory (PR 576); next: the §Measurement walk in this file, then done
2026-12-21 17:47 UTC: 17:55 claimed; read §6, PR 583's options, the 12-21 repeat; next: write §7 of docs/transport/evidence/network-change.md on claude/network-change-theory
2026-12-21 17:46 UTC: claimed. Next: the brief.

## Result

Protocol for network-change.md §6 measurements 1 to 4 written before any run: §7 on claude/network-change-theory at 9bded668d (draft PR 576). Nothing measured.
Setup checks C1-C8, each by an intervention (the OS's switch line and `change` seen on the phone, the transport file untouched, only the driver's tab, two server addresses, clocks, a warm-up, the fill long enough).
The reading cell (1, 2, 3): arms off, change=redial, follow=failure, follow=always, change=recycle; 10 rounds each, rotated; usb_cine at 937 ms; Wi-Fi off at 8 s, on at 20 s. The fill cell (4): off and change=redial, 10 each, ABBA, the switch at 0.4 of the Wi-Fi fill time, dbts_a1 if served.
Voids from the 2026-12-21 repeat's faults; one rerun each, three in an arm stop the cell. Verdict rules quote §6's predictions and refutations verbatim; the status file walks CLAUDE.md §Measurement.
Fixtures and limits: one phone, one Chrome, one carrier, home Wi-Fi, one host; usb_cine lossy-sourced (timing only); the path cap ~53 Mbit/s measured from runners, not the phone.
Open: whether the viewer page itself joins measurement 2 depends on the driver reading its waits; whether 4's resent-bytes clause is scored depends on the rows carrying a frame's bytes.
For the owner: the next phone evening's plan is fixed in advance, so the result cannot be bent to fit later; a few checks come first, and any that fails drops only the part that depends on it. SPLIT-RUN-PROTOCOL-REVIEW (blind) is next.
