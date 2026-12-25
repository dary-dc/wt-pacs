# NATIVE-CHANGE-ON-APPLE-REVIEW: findings (2026-12-25)

Blind review of draft PR 907, `claude/native-change-on-apple` at `4c498a1b2`, against its brief, its `## Plan` and
§Reviews of `docs/queue-measure-2026-12-22.md`. The reviewer wrote none of the work. Labels: **measured** (recomputed
here from the committed rows), **derived**, **theory**.

## Checked

* **Pre-registration.** The page landed at `38099f44e` (16:54 UTC) before every run of the job (first at 16:55,
  cancelled; the counted one, 51825213115, at 17:55 on `5896dd0f5`). The amendment after the void run changes the
  fixture (server address, round-trip check, three monitors) and no outcome or prediction (diff `38099f44e..5896dd0f5`).
* **Rows are the run's.** `rows/macos-15/` and `rows/macos-26/` are byte-identical to run 51825213115's two artifacts
  (downloaded and `diff -r`'d). 28 rounds a runner, 6 a cell an arm plus 2 checks an arm, in `drive.py`'s seed-1225 order.
* **Numbers recomputed** (*measured*, from the per-round TSVs): controls 12/12 `done` 64/64, 1 connection,
  `sent_per_needed` 1.024 on both runners; every `loss` round and check `timeout`, 17/64 (macos-15 round 0: 18/64),
  1.026, 1 connection; send errors 61, 65 or 92 a round; no monitor line after the cut in any of the 24 `loss`
  rounds that ran the monitor (12 a runner) nor, of course, the 8 checks. The page's "0 of 48" matches no count (m6).
* **Code.** `cargo test` in `lab/switch-client/` on Linux: 28 passed. Mutant `first_held` taking the first source
  unchecked: killed by both new tests. Mutant dropping `on_os_word` from `Signal::Monitor`: **survives** (m1).
  The macOS-only parts (`monitor.swift`, the `cfg` split) are not buildable here; CI's job built them.
* **Nothing outside the brief changed** beyond the release merge and the line doc's trim to its size (owed items
  kept, abbreviated). CI's `gate` ran green on `4c498a1b2` (run 51829149299).

## The monitor's times against the interface's own

*Measured.* The monitor never timed anything about `feth`: its only lines are the three at each client's start
(~24 ms in), each listing `en0:wiredEthernet` alone, while `where.txt` shows `feth0` and `feth1` UP, RUNNING,
`status: active` with their addresses at that moment. So its silence is not late: Network.framework does not report
these interfaces at any time, up or down. The interface's own moment of loss is **not recorded** by the run: the
rows stamp the `ifconfig` command's start (`switch`) and its exit (`switch_exit`, 41–182 ms later). Read from the
rows, the delete takes effect somewhere in that window: in macos-26 round 3 the first failed send (92.6 ms) precedes
the command's exit (120 ms); in macos-15 round 0 the ask for frame 17 at 98.4 ms still left and its frame arrived
whole, the first failed send at 113.2 ms. The first failed send is 0.1–0.8 ms after the client's next send in 31
of 32 rounds; its 92.6–113.2 ms from the cut is the 100 ms pace, not the OS's delay (M1).

## Findings

* **M1 (major, carried into the follow-up's brief).** No kernel stamp of the address's loss: the cut's instant is
  known only within the command's 41–182 ms. No time in this row's verdict hangs on it (the verdict is the third
  outcome, qualitative), but NATIVE-CHANGE-ON-APPLE-SEND-ERROR reads waits "from the cut to the act" on this
  fixture. Action: its brief now asks for the routing socket's own lines (`route -n monitor`, `RTM_DELADDR` /
  `RTM_IFINFO`, stamped by the client as the monitor's are) as the cut's clock, and the page's "93–113 ms" read as
  the pace. Simplest form: one more `--monitor`-style child whose lines are logged and not acted on.
* **m1 (minor, carried with M1).** No test shows a monitor word whose first held source changed making one change:
  the mutant that drops the monitor's `on_os_word` survives. Unexercised in this run (no word came), but it is the
  path a rerun with a speaking monitor depends on. Action: one test in `run.rs` beside the existing one.
* **m2 (doc wording).** The page names a queue row (`NATIVE-CHANGE-ON-APPLE-SEND-ERROR`) and "the measure queue"
  in `docs/` (CLAUDE.md §Names); say "a follow-up measurement" instead. For the end-of-file gathering row.
* **m3 (doc).** A second run of the job (51828979322 at `ba25409f9`, the results commit) is not named; it gives the
  same counts on every cell of both runners (*measured* here). One line under Results.
* **m4 (result).** The row's Result says CI did not run beyond the row's job; `gate` ran green on `4c498a1b2`.
* **m6 (doc).** Results' "(0 of 48 `loss` rounds)" is 24 rounds with the monitor, 72 monitor-rounds; the cells'
  "0 of 6" are right. One word to correct.
* **m5 (noted on the page already).** The check (monitor dropped) is vacuous when no monitor speaks; the amendment
  foresaw that the counted run would land on the third outcome once the void run showed the monitor blind to `feth`.

## What an iPhone could do that the runner cannot show (*theory*)

1. **A monitor that speaks.** On a phone the lost interface is `en0` (Wi-Fi) or the cellular one, both reported by
   Network.framework; the runner's fake interfaces are not. Whether, and how long after the radio's loss, the path
   monitor speaks there is the open timing, and only a device shows it.
2. **A real second route.** With Wi-Fi and cellular up together, the route lookup itself changes source; here every
   route is `lo0` and `--sources` decides which address, never when.
3. **`.handover`.** Network.framework QUIC can move to cellular by itself; it needs the expensive interface the
   runner lacks, and whether it needs the Multipath entitlement stays unknown (§1 of the page).
4. **A loss with no failed send.** A weak or captive Wi-Fi keeps its address: sends succeed into nothing, and the
   failed-send word (`EADDRNOTAVAIL`) never comes; only the monitor, quinn's loss detection or its idle timeout
   speak. The runner's cut (address deleted) is the cleanest case and the one where a failed send is certain.
5. **What a real path costs.** A round trip in tens of ms, NAT rebinding on cellular, path validation: reconnect's
   handshake and migrate's validation then differ by real time; on loopback both are near zero.
6. **iOS's own rules.** A backgrounded app suspended mid-change; the shared XNU socket layer makes the
   `EADDRNOTAVAIL` itself likely the same on iOS.

## Verdict

No blocker. The page was pushed before its first counted run, the rows are the run's, the numbers recompute, and
the claim (the third outcome: nothing decided between reconnect and migrate on the monitor's word; the loss heard at
the next send) stays inside its fixtures. Not merged (the brief). Ready to merge: `claude/native-change-on-apple`, `4c498a1b2`.
