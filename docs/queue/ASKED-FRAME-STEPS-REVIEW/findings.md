# ASKED-FRAME-STEPS-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/ring-fewer-notices` at `cd1853763` (PR 940), the row
ASKED-FRAME-STEPS by session `u9uc6tBe`. Read against its brief and the queue's §Reviews. 2026-12-26.

## What holds (checked)

* **Pushed before each run.** Every prediction set is in the commit its run ran on, pushed before the run was created
  (P1–P4 at `77ae2ac99`, run 51878189783 created 01:34:06 for a 01:34:01 commit; Q1–Q5 at `958d6270a`; R1–R3 at
  `c0d51999a`, before run 51887324138 at `e64877a19`; S1–S4 at `65d4c3f40`, run 51896160970). None changed after its run
  (`git diff 65d4c3f40 cd1853763` only adds results).
* **The rows recompute.** `losses.py` at `cd1853763`, rerun on each counted run's `visits.tar.gz` and `path.jsonl.gz`,
  gives `losses.jsonl`, `losses-verdict.json`, `cc-losses.jsonl` and `cc-losses-verdict.json` byte for byte, both runs.
  Every lost-packet sum, drop sum, wait (median of the five visits' medians), asks in a step and visits in steps on the
  page matches them; the per-round claims of both A/Bs hold (decode off the bound sooner in 5 of 5 rounds, both runs;
  decode on 4 of 5 then 5 of 5; 2–7 against 11–17 asks in a step).
* **The server's counts are each ask's own.** Every increment of quinn's `lost_packets` in the counted runs (1 023,
  353, 523, 331 increments) is sampled before its ask's frame was whole (latest 2.5 ms before the receipt); no loss
  falls in a window's idle tail. The carrier's `SO_MEMINFO` count is read from hop 4 to hop 6 inside the window.
* **One runner per judgement.** Each A/B (`bbr` against `bbr-bound`) ran in the same job as its protocol run, the
  visits in the seeded interleaved order (`1-port-bbr-bound-d0 1-port-bbr-d0 …`), none overlapping, the server
  restarted for both arms alike. The verdict's two numbers (43.6 → 14.3, 38.1 → 14.0 ms) are each within one run; the
  journal's corrected verdict (`ring-fewer-notices.md` §Rerun 3) is between arms of run 51896160970; the cross-runner
  comparison (S3's fill) is labelled a direction only. The workflow at `65d4c3f40` sets `CONGESTION: bbr-bound`, at
  `e64877a19` not: each run ran the controller the page says.
* **Code.** `stamps.rs`'s `SO_MEMINFO` index (8, `SK_MEMINFO_DROPS`) and option (55) match Linux's uapi headers. Tests
  rerun: `cargo test -p viewer-shell-carrier --lib stamps` 2 passed; `losses_test.py` 2 passed. Mutants all caught:
  `SK_MEMINFO_DROPS` 7, a stamp storing no drops (Rust); a window past the next post, a server sample after the edge,
  hop 4 from any window, socket drops not differenced, the step threshold 50 ms, a visit in steps at one ask (Python).
  The product's only change is `native_client::transport::client_socket`/`endpoint_on` made public for the lab's
  watch; GRO's `set_gro` is gone as the page says.
* **Gate.** `scripts/gate.sh --quick --no-browser --brief` cannot run here either: `missing
  client/transport/wasm/pkg/transport_wasm_bg.wasm` (log: `gate.log` beside this file); no CI check ran on `cd1853763`.

## B1 (blocker): "sent a byte needed" is a median of medians, and by the sums the bound's saving and S2 change

Every "sent a byte needed" on the page is the median over the five visits of each visit's median per-ask ratio
(recomputed: e.g. A/B `bbr-bound` decode off 1.094 → "1.09"); the tables call their other counts sums over the 100 asks
and do not name it. The owner's rule quotes bytes as sent for each byte needed; the asks' sums (server `sent_bytes`
over the asks' `bytes`, *derived* from the committed rows) are:

| run | arm, decode | page | sums over the asks |
| --- | --- | --- | --- |
| 51887324138 A/B | `bbr` off / `bbr-bound` off | 1.51 / 1.09 | 1.51 / **1.20** |
| 51887324138 A/B | `bbr` on / `bbr-bound` on | 1.51 / 1.07 | 1.41 / **1.17** |
| 51896160970 A/B | `bbr` off / `bbr-bound` off | 1.46 / 1.07 | 1.47 / **1.17** |
| 51896160970 protocol, `bbr-bound` | `ws` `port` `shared` `journal` off | 1.04 1.08 1.04 1.06 | **1.17 1.21 1.16 1.21** |
| 51896160970 protocol, `bbr-bound` | the same, on | 1.06 1.12 1.03 1.05 | 1.19 1.18 1.16 1.13 |
| 51887324138 protocol, `bbr` | `ws` `port` `shared` `journal` off | 1.37 1.52 1.45 1.42 | 1.38 1.46 1.41 1.44 |

So: **S2 ("sends under 1.15× for each byte needed") is refuted by the sums** (every Rust-client arm 1.16–1.21 decode
off); the Verdict's "its sends from 1.51× to 1.09×" is 1.51× to 1.20× (1.47× to 1.17× on the second runner); the plain
words' "4–9 % extra instead of 40–50 %" is 13–21 % extra instead of 35–51 %. The median hides the stepped asks, which
carry the resends: the very asks the page is about. The direction stands (the bound's extra is about 0.4 of `bbr`'s). The same
median is in `docs/native/design.md`'s line ("every arm sends 1.04–1.08×"), `ring-fewer-notices.md` §Rerun 2,
`docs/lines/native.md` via the verdict, and the queue's RUST-CLIENT-DRAIN brief.

## B2 (blocker): the device's per-socket drops are not each ask's own

`android.sh`'s `socket_drops` writes `t $(date +%s%N)` and then `cat /proc/net/udp` (~20 ms on this emulator: the
reads come 70.6 ms apart for a 50 ms sleep), so a read stamped just before an ask's post holds drops of that ask.
`losses.py` then puts them in the previous ask's window: in the counted runs the device's count and the carrier's
`SO_MEMINFO` count disagree in 58 and 41 (run 51887324138, protocol and A/B) and 36 and 11 (run 51896160970) carrier
asks, always as a pair (ask *k* holds *k* and *k+1*'s drops, ask *k+1* none: `1-journal-d0` asks 4 and 5, 36 and 0,
against 25 and 11). The page's "The carrier's `SO_MEMINFO` count and `/proc/net/udp`'s agree in every carrier ask"
(setup run 1) is false: 21 of its 120 carrier asks disagree. The sums per arm and the server's and carrier's per-ask
counts are unaffected, so no verdict number moves; but the relay's and Chromium's per-ask drops (no `SO_MEMINFO` for
them) are the device's read alone, and RUST-CLIENT-DRAIN reuses this read. `losses_test.py` models the read as
instantaneous at its stamp, so it cannot see this.

## Minors (no fix row of their own)

* m1: `ring-fewer-notices.yml` keeps `CONGESTION: bbr-bound` at the tip, so a later rerun of
  `ring-fewer-notices.md`'s protocol "as written" runs on the bound unless someone notices; the default `bbr` belongs
  there, the bound passed for the run that asks it.
* m2: the wait 43.6 ms is the middle visit's 43.55 rounded; fine, noted only because the recompute prints 43.5.

## Ready to merge?

Not merged; not ready: ASKED-FRAME-STEPS-FIX (B1, B2, m1) and its review are appended to
`docs/queue-measure-2026-12-22.md`.

## In plain words, for the owner

The finding stands: the server sent the asked frame faster than the app's network code could take it in, and the
server's existing slower-on-loss mode removes the 30 ms steps and makes the journal win. Two things in how it was
counted need correcting before it is used. The "how much extra the server sent" figures are typical-ask figures, not
totals: in total, with the slower mode, the server still sends about 13–21 % more than needed, not 4–9 %, so one of
the run's own predictions actually failed. And the phone-wide count of thrown-away packets was read about 20 ms late,
so it sometimes credits one ask with the next one's losses; the totals are right, the per-ask split is not always.
Neither changes the conclusion; both change numbers you might quote.
