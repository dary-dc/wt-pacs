# A reconnect beside a listed old address, when that address's network is already lost

*Opened 2026-12-25 by the session that changes the code and runs the cell; its review is blind. Labels: **sources**
(quoted), **theory**, **derived**, **measured**. Emulator only: behaviour and the added wait between arms on one
runner, **no time here is a phone's**.*

## 1 · The decision

The phone sitting's native arm `D1` is `lab/switch-client`'s make-before-break (`docs/native/evidence/first-version.md`
§3, the phone plan's B3). If, after Wi-Fi is lost with mobile data up, the reconnect ends the fill within the time of a
dial and the frames owed, B3 runs on this branch's commit. If it does not, the line that stops it is named, and B3 runs
without `D1`.

## 2 · What was found

`docs/transport/evidence/native-transport-arms.md` §12.6 (on `claude/native-transport-arms-change`, `e18b94876`, run
51855914214), measured: "in 10 of 10 switches its `change` came from the route while Wi-Fi's address was still listed,
so it made before it broke, kept frame 8 on the old connection (`keep conn=0 frames=[8]`), and that connection only gave
it up at quinn's 30 s idle timeout (`closed … timed out`), 10 of 10." The added wait was 23.85 s (median).

**Why the emulated trials did not show it** (measured, from that run's rows, and by reading the drivers). On the Android
emulator the client hears the default route go first: its `change` row is the `del_route` message, and wlan0's address
goes 0.1–2.5 ms later, in each of the 10 counted switches. `still_assigned` then still finds the address, so the change
reads as Wi-Fi appearing. The namespace trials (`lab/switch-client/emulated.py` and `first_version.py`) lose Wi-Fi with
one step, `addr flush dev wifi`, then `route flush`, then `route del default`: the address is gone before the first
route message arrives, every loss read as a loss, and no trial reached make-before-break with a dead old path. Their
"appears" cells kept the old path alive, as they should.

## 3 · The rule, and what it costs

Two forms were open (the brief): **(a)** once the new connection opens, every frame still owed is asked on it, whatever
the change was called; **(b)** the old connection gets a short time limit, then what it owes is asked again.

**Chosen: (a).** It is less code: it removes code, adds none. `on_dialled` asks every owed frame on the new connection,
not only those the old one had not begun. `retire_old` no longer asks again, since nothing it owed is left un-asked.
The old connection stays open only until what it owed at the dial is whole on either connection, so a live old path
may still finish a frame first. (b) needs a timer in the run's loop, and the limit is lost wait after every loss. Its
ask again would also be a `request_frame` in the middle of the new connection's fill, and the product server ends a
fill at any ask (`server/src/transport/planner.rs`, `next`: `self.fill = None` unless the lab-only `fill_resumes` is
set). The removed re-ask in `retire_old` had that same flaw.

**The cost of (a) when Wi-Fi merely appears** (derived). Each frame begun on the old connection is sent whole again
on the new one, and the frames after it wait behind it there:

* **Bytes sent twice**: a fill has one frame begun at a time, so one frame. At §12's switch point (frame 8 of
  `dbts_b1` 0–15, 2 145 563 B of 34 277 351 B) that is **1.06× the bytes sent for each byte needed**, 2.1 MB. A pace
  has as many frames twice as it has asks in flight at the dial.
* **Time**: the new path carries frame 8 again before frame 9, about X(F) = 2.15 MB × 8 / 20 Mbit/s = 0.86 s at §12's
  rate. Before this change the old path finished frame 8 while the new one carried frame 9. That overlap is what
  `first-version.md` §5's P4 credits make-before-break with in B-jump. On one shared bottleneck (the emulator) the two
  ran at the same total rate, so the difference there is the bytes, not the wait (theory).

**The test** (`lab/switch-client/src/run.rs`,
`a_reconnect_beside_a_dead_old_path_asks_again_what_the_old_one_owed`). The test reproduces the emulator's order: the
`Appears` change (old address listed) with the old socket's relay path dark from that moment. It checks a pace and a
fill. Each frame the old connection owed is asked on `conn=1`, the old connection is closed by the client (`close`)
within 10 s of the dial, and the run ends `done`. Before the change it fails: the run times out at 20 s with the frame
on the dead connection. **Mutant**: `on_dialled` asking only the frames the old one had not begun (the rule taken out)
fails it the same way. The live-path test (`a_reconnect_beside_a_live_old_path_lets_the_old_connection_finish`) now
also requires the frames asked again. Both tests ran the pace at 1 ms, not 20 ms: at 20 ms, a load could make the
dial come before any ask was owed ("nothing owed at the dial", seen once in 3 full runs). Fixtures: loopback, 40
frames of 1 MiB (the live test) or 256 KiB (the dead one), the crate's suite run 10 times in a row, all green.

## 4 · The cell: §12's reconnect against the migration, five rounds (pre-registered)

**Protocol**: §12.3–12.5 of `native-transport-arms.md` at `e18b94876`, run as written. The only differences are the
arms, `NQR` and `NQM`, and 5 counted rounds instead of 10. The workflow checks the harness out at that commit
(`lab/native-transport-change`'s `run.py`, `wire.py`, `summary.py`, `shape.sh` and their tests). The switch
client is this branch's. The server is this branch's `series-server --raw-quic`, built without `lab-get`: no arm here
uses it. A round is each arm's `plain` and `switch` in an order fixed by the seed. The switch is Wi-Fi off at frame 8's
first byte, with cellular up. The workflow is `.github/workflows/reconnect-keeps-dead-wifi.yml`, on this branch only, run when
`lab/switch-client/after-loss.json` reads `counted`.

**Checks**:

1. Each `NQR` switch's `change` row comes before wlan0's address message. This is the emulator's order, and the
   case under test.
2. Every frame of every visit is whole at the right length.
3. No `closed … timed out` row for `conn=0` in an `NQR` switch.

**Prediction** (derived): `NQR`'s added wait A is about 0.3 s, and every switch is under the bar. The sum: the dial,
5–98 ms in §12's rows; the part of frame 8 sent before the change, 142–198 ms of a 20 Mbit/s link; and up to 0.1 s of
the link's queue lost on the old path. `NQM` stays near §12's −0.04 s median.

**Rule**: the reconnect ends the fill within a dial and the frames owed when every counted `NQR` switch ends whole and
checks 1–3 hold, with **A ≤ 1.46 s**. The bar is derived: a dial of at most 0.1 s, plus frame 8 sent whole again,
X(F) = 0.86 s, plus §12's bar of 0.5 s. That outcome lets B3 run `D1` on this commit. Any switch over the bar, or a
check that fails, refutes it. Check 1 failing means the cell did not test the case and decides nothing.

**Fixtures and limits**: one GitHub `ubuntu-24.04` runner with KVM; the Android 36 `google_apis` x86_64 image; the
loopback shaped to 20 Mbit/s; `dbts_b1` frames 0–15. Wi-Fi lost only, never Wi-Fi's return or a change with no other
network up, and no iPhone.

## 5 · Native sessions elsewhere, by reading (not run)

* **`client/native/src/redial.rs`**, the first version's plain reconnect, holds the rule. It closes the old connection
  before the rebind and asks "every ask still owed" on the new one (its module doc). It has no make-before-break.
* **The app trials' cores** (`lab/compose-app`, `lab/flutter-app`, `lab/rn-app`, each `core/src/lib.rs` `sessions`)
  hold it. At the system's network word they dial a new session, and its `view::download` starts a fresh `Asking` from
  the wanted frames. That asks everything still wanted, so frames in flight on the old session are asked again. The old
  downloader is aborted 2 s later whatever its path, so a dead Wi-Fi holds nothing past 2 s.
* **The lean ring's carrier** (`lab/viewer-shell/android/carrier` on `claude/link-ring-lean`, `fa0e58fd8`) keeps one
  session per page dial and tells the page its `close`. Any reconnect is the page's, so the defect cannot occur in it.
  Its dead old session lasts until quinn's idle timeout unless the page closes it.

## 6 · Results, 2026-12-26 (measured)

Run by the session that wrote §4 (no other at hand), as registered: the protocol was pushed at `659a94330`, then run
51867649904 at `093af25fa` made 5 counted rounds, 20 visits, 0 `void`. **Fixtures**: one GitHub `ubuntu-24.04` runner
with KVM; the Android 16 emulator (`sdk_gphone64_x86_64`, `BE2A.250530.026.F3`, API 36); wlan0 and eth0 (cellular)
up, `mobile_data_always_on` 1; `series-server --raw-quic` (BBR) and `switch-client` at `093af25fa`; `dbts_b1`
frames 0–15; the loopback at 20 Mbit/s. Rows: [`reconnect-after-a-loss/run-51867649904-093af25fa/`](reconnect-after-a-loss/run-51867649904-093af25fa/)
(`visits-counted.jsonl`, and `read-counted.jsonl` and `summary.md` from §12's `summary.py`, which can recompute them).
The pcaps and logcat are left in the run's artifact.

**Checks.**

1. Holds, 5 of 5: each `NQR` `change` row comes 0.02–0.72 ms before wlan0's address message, and each still logs
   `keep conn=0 frames=[8]`. This is §12.6's case.
2. Holds: every frame of every visit is whole at its length.
3. Holds: no `conn=0` timed out. In each switch the client sent `fill 8` on `conn=1` once the new connection opened,
   5–23 ms after the change. It closed `conn=0` 0.89–0.93 s after the change, once frame 8 was whole on the new one,
   and every run ended `done`.

| arm | plain F, median s | switch: carried · recovered · failed | A, median (range) s | G at the switch, median s | the wire |
| --- | --- | --- | --- | --- | --- |
| NQM (migrate) | 14.41 | 5 · 0 · 0 | 0.08 (0.05 to 0.13) | 0.99 | moved 5 |
| NQR (reconnect, this fix) | 14.41 | 0 · 5 · 0 | **0.14 (0.14 to 0.19)** | 1.05 | re-dialled 5 |

**By the rule: it holds.** Every `NQR` switch ended whole with A ≤ 0.19 s, well under 1.46 s, against 23.85 s before
the fix (§12.6). B3 may run `D1` on this commit. A came in under the 0.3 s predicted. The part of frame 8 received
before the change was 207–224 kB, 0.08–0.09 s at 20 Mbit/s (derived), less than the 142–198 ms guessed from §12's
timing. Beside the migration, the reconnect cost 0.06 s more at the median (measured, interleaved on one runner). On
this rig the move's edge is that part of a frame, and the dial.

**Bytes at a loss** (measured): an `NQR` switch received 35.29–35.30 MB over UDP against 35.07 MB for a plain fill.
The old connection's part of frame 8, sent again whole, comes to **1.006× the bytes for each byte needed**. When Wi-Fi
merely appears the old path lives and finishes frame 8 too, so the cost is §3's derived bound, one frame: 1.06× at this
switch point. That case is not run here. The Wi-Fi-appears cells of `first-version-trial.md` would show it.

**Scope.** Wi-Fi lost with cellular up, on an emulator with one shared bottleneck. Not covered: a phone's time, its
radio, Wi-Fi's return, a pace, and iOS.

**For the owner, in plain words.** When Wi-Fi dropped on an Android emulator, our reconnecting client was sometimes
fooled. Android removes Wi-Fi's route a moment before its address, so the client took the loss for Wi-Fi appearing. It
left the frame it was downloading on the dead connection, and that frame came only after a 30-second timeout. The
fix: once the new connection is up, the client asks it again for everything still missing, whatever it thinks
happened, and drops the old one when the frame arrives. On the emulator the download then finished 0.14 s later than
without a switch, against 24 s before, and only 0.06 s behind our connection-moving variant. The price is a part of one
frame downloaded twice, about half a percent here. When Wi-Fi merely appears it is at most one frame, about 6%, and
that frame no longer overlaps the next one. The phone sitting's native arm can now run on this build.
