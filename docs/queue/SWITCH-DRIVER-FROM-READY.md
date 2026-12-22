state: done
started: 2026-12-22 01:12 UTC
heartbeat: 2026-12-22 01:42 UTC
by: GcjqrqTt
outputs: claude/switch-driver-from-ready e1d28c350 (also claude/release-switch-driver-from-ready), draft PR 614

## Resume

2026-12-22 01:31 UTC: Draft PR 614 open. Still waiting on CI gate run 50943760417; then done.
2026-12-22 01:21 UTC: Draft PR 614 (claude/switch-driver-from-ready e1d28c350 into claude/lab-tools). Waiting on CI gate run 50943760417 (claude/release-switch-driver-from-ready); then line doc PR row, done.
2026-12-22 01:21 UTC: e1d28c350 pushed, also as claude/release-switch-driver-from-ready for CI's gate; dry rows + gate log on the ledger (container gate stops at prerequisites: no WASM build). Next: draft PR into claude/lab-tools, read CI's gate, done.
2026-12-22 01:19 UTC: ready now from the page's own stamp (27bd8f591); rerunning the headless dry run, then §7/README wording, gate, draft PR into claude/lab-tools, done.
2026-12-22 01:16 UTC: §7, README, line doc pushed (75aaa4085). Running the headless-Chromium dry run (switches_dry.sh with --seed 20261221); then the gate, draft PR into claude/lab-tools, done.
2026-12-22 01:14 UTC: 2026-12-22 01:14 UTC: driver change + tests pushed (5ffcf00a7), mutants killed. Next: switches_dry.sh in headless Chromium, then network-change.md §7 (t_ip clock, page build, mobile_data_always_on 0), README, line doc, draft PR into claude/lab-tools.
2026-12-22 01:12 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: `claude/switch-driver-from-ready` `e1d28c350` (from `claude/lab-tools` `20fbb0c42`), draft PR 614 into `claude/lab-tools`, not merged.
Driver (`lab/session-survival/switches.py`): each switch now counts from the page's ready plus its round's offset. Ready is the page's own stamp `__wtpacsReadyAt`, which `page.js` sets in the tick of the first ask (one line added); a page without the stamp counts from when the driver first sees `--ready`, and the row says which. `--seed 20261221 --pace 937` reproduces §7's offsets 48…55, shared by every arm of a round. Every row records `time_base`, `offset_ms`, `ready_at` and each switch's `from_ready_s`. `--mobile-data-always-on 0|1` writes the setting and reads it back before the cell (a mismatch stops the run), then reads it again at each try.
§7 (`docs/transport/evidence/network-change.md`): `t_ip` is read from `ip -timestamp monitor`'s `Timestamp:` line, which is on the phone's clock; the row's `host_ms` is only a marked fallback. The page's build is named: PR 601's reviewed commit plus PR 614 and PR 602, hash recorded before the first round. `mobile_data_always_on` is fixed at 0 (*theory*, reason given), and a try that reads any other value is void.
Beyond the brief: the page's ready stamp. The brief's own dry run showed it was needed. Timing from the driver's first sight of ready put switches 236–265 ms late, because the page was ready before the driver found the tab. With the stamp, each switch landed 1–4 ms after its plan (*measured* on headless Chromium, 6 tries, behaviour only, not phone time).
Checked: `switches_test.py` 34 tests pass, including a fake page that is ready late with and without its stamp. Six mutants killed: timed from the tab, timed from the driver's sight, one offset for all rounds, the same draw every round, the offset dropped, the setting never written. CI gate run 50943760417 at `e1d28c350` (`claude/release-switch-driver-from-ready`) is green, deploy included. The container's gate stops at prerequisites (no WASM build); log and dry rows are in `docs/queue/SWITCH-DRIVER-FROM-READY/`.
Not covered: a void try re-run "with the void round's o_r" needs `--order` plus an offset for that round; the driver has no way to start the draw at round r. That is left to the run, and to the review if it judges otherwise. Nothing was run on a phone.
For the owner: the phone driver now flips Wi-Fi at the moments the protocol fixes, measured from when the page starts reading, shifted differently each round, and it pins the "keep mobile data on" setting. Before this, every switch would have landed a quarter second or more later than planned, by an amount that varied. Next is this branch's blind review; no decision is needed from you.
