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

## 7 · Earlier numbers the defect could have touched (2026-12-26, by reading and from their rows)

The defect needs three things together: `lab/switch-client --mode reconnect` (its make-before-break), a real Android
network stack (the route goes before the address, §2), and a loss read as an arrival with another network up. Every
number on file from such a run, and those that look like one:

| where (branch) | the number | touched? | corrected |
| --- | --- | --- | --- |
| `docs/transport/evidence/native-transport-arms.md` §12.6 (`claude/native-transport-arms-change`) | NQR's added wait 23.85 s (23.63–24.05), G 24.50 s, 10 of 10 | **yes**, all three conditions; that file already names the cause | after the fix: A 0.14 s (0.14–0.19), G 1.05 s, 5 of 5 (§6). Its verdict (L-HE3, "ours at its better is NQM") does not move |
| `docs/transport/design.md` (same branch), the line citing §12.6 | NQR not quoted; NQM's −0.04 s | no | — |
| `docs/native/evidence/first-version.md` §3 rule 2 (this branch) | the make-before-break's frame left to the old connection | the rule, not a number | corrected in place by the fix (`659a94330`) |
| `docs/app/evidence/native-gain-android.md` (`claude/native-gain-android`, `claude/app-order-again`), `reconnect` at a loss | 126–245 ms, 24 of 24 counted tries (its `read.jsonl`) | **no**: mobile data was not kept, so no other network stood beside the old one, and no try waited past 0.25 s | — |
| the same file, `reconnect` at Wi-Fi's return | 27–243 ms longer than the page | not the defect (the old path lived), but the rule it ran is gone: the fix asks the frames in flight again on the new connection | remeasured by §8's `back` kind |
| the namespace trials: `first-version-trial.md`, `migration-arms-emulated.md`, `shared-switch-parts.md`, `nearby-depth.md`, `switch-designs.md`'s "190 against 108 ms" | all | **no**: the loss flushes the address before the first route message (§2) | — |
| the app trials' cores, `client/native`'s redial, the lean ring's carrier | — | no: they hold the rule (§5) | — |

So one number was wrong, NQR's at a loss, and it already says why. No file on this branch held it. The correction
belongs in `native-transport-arms.md` §12.6 itself. That branch is another row's, so this row writes the line here:
**"after the fix (`099f0482b`), NQR's A is 0.14 s, `reconnect-after-a-loss.md` §6"**. It goes in when that branch
next moves.

## 8 · Reconnect against move, by kind of change (pre-registered 2026-12-26, before any counted run)

**The decision.** If the reconnect and the move stay within 0.1 s of each other in every kind of change below, on
demand and in a fill, the first version reconnects, and moving waits for a reason. If a kind sets them apart, that
kind is named, with how often a reader meets it (`RECONNECT-CASES-HOW-OFTEN`, `SWITCHES-HOW-OFTEN` in the queue) and
what moving would save there. The page dialling for itself is a third arm for context: the release with
`claude/page-dials-at-change`'s change, so a reader who has only the page is also placed.

**Arms**, one emulator, one server, one series:

* **reconnect**: `lab/switch-client --mode reconnect --trigger os`, this branch's (the fix, `099f0482b`'s code), bound
  to the default network's `netId`, cellular as `--standby` when Wi-Fi is the default.
* **move**: the same binary, `--mode migrate`.
* **page**: `lab/session-survival/index.html?variant=built` in the app shell probe's web view (Chromium snapshot
  1779747), served from `claude/release-v0` at `2c2fc1849` with `lab/reconnect-by-case/page-dials-on-release.patch`
  applied: `a115ef76b`'s `networkChanged()` and its removal of the `networkChange` option, its conflicts with the
  release resolved by taking the release's side and dropping that option. The release's tests are not run on it.
* **server**: the same tree's `series-server --raw-quic`, 60 frames of 607 232 B of random bytes (the web view cell's
  series), the loopback from server to client shaped to 20 Mbit/s (`lab/reconnect-by-case/shape.sh`).

**Cycles.** *On demand* (`read`): frames 0–39, one asked every 1 000 ms, the change 7 900 ms after the arm can ask.
*In a fill* (`fill`): frames 0–59 in one ask, the change 3 000 ms after it can ask (about 7 of 60 frames in).

**Kinds**, mobile data kept up (`mobile_data_always_on` 1), each one shell command run by `lab/reconnect-by-case/cut.c`
on the device, which stamps both device clocks; the page's cut is placed on its own clock by its `clock` pairs:

| kind | starts on | the change | restored |
| --- | --- | --- | --- |
| `lost`: Wi-Fi lost with mobile up | Wi-Fi | `cmd wifi set-wifi-enabled disabled` | after the try |
| `back`: Wi-Fi back | cellular, Wi-Fi off | `cmd wifi set-wifi-enabled enabled` | — |
| `silent`: Wi-Fi silent, no notice from the system | Wi-Fi | `tc` netem loss 100% out of `wlan0`, and `iptables`/`ip6tables` DROP in (as root) | 20 s later |
| `both`: both down 5 s | Wi-Fi | Wi-Fi off and `svc data disable` | 5 s later, both on |
| `port`: the port changed by the network alone | Wi-Fi | a datagram to `lab/reconnect-by-case/relay.py`, which gives every client a new source port toward the server | — |

`port`'s relay is a **stand-in** for a NAT that rebinds: the emulator's own NAT does not rebind on demand. It sits
between the emulator's NAT and the server in that kind only; the clients see no change at all.

**Order.** One CI job per kind, a fresh emulator each. Within a job, 15 rounds, each with the six tries (three arms ×
two cycles) in an order fixed by seed 20261226. Kinds are not compared with each other.

**Metric.** A try's **added wait** is the longest gap between frame arrivals from the change to 25 s after it, less the
longest gap before the change. Its **bytes sent for each byte needed** are counted from the Rust arms' frames whole
twice (`again` rows): a frame begun on an old path and left is not counted, so this is a floor. The page's are not counted.

**Void and failed** (amended 2026-12-26 after the dry run, before any counted run). A try is **void**, a fault of the
harness, when its start was not reached in 90 s, the page was never ready or started on another network than the
kind's, the Rust client exited for any reason but its own 120 s limit, or a cut is missing or failed. A try is
**failed**, an outcome of the change, when its client did not end its frames in 120 s or ended with a frame missing.
A failed try counts as an endless wait: it is longer than any finished try, and two failed tries in one pair are the
same outcome (difference 0). Voids and failures are reported per arm. The dry run's page failed at `silent` (its
re-dial on the silent Wi-Fi failed, "the session was lost and could not be re-dialled"), and so did the move in a
fill. Voiding those would have hidden them: the first draft of this paragraph did.

**Rule**, for each kind and cycle, on the pairs of one round (move less reconnect; page less reconnect, ms): with n
pairs, n ≥ 8, it takes max(6, ⌈3n/4⌉) of them. That many within ±100 ms (exactly 100 is not within) give **within
0.1 s**. That many at −100 ms or less give **shorter**, at +100 ms or more **longer**. Otherwise the cell is **not
decided at this n**. The first version reconnects if the move is *within 0.1 s* in all ten cells, and in a cell *not
decided* if its median difference is within ±100 ms. A cell where the move is *shorter* names that kind.

**Predictions** (theory), and what refutes each:

* `lost`: within 0.1 s, both cycles (§6: 0.06 s apart in a fill at n = 5). The page: about 0.2–0.4 s added
  (`redial-after-a-drop.md`'s 219–403 ms fill, on another runner). Refuted: the move shorter by 100 ms in 12 of 15.
* `back`: within 0.1 s; the old path lives, neither stalls. In a fill the reconnect sends the frame in flight twice,
  up to 1.06× (§3, derived). The page: 18–229 ms longer (the page-dials run's Wi-Fi return).
* `silent`: no arm hears anything, so each waits until the drop ends: about 20 s each, within 0.1 s of each other.
  Refuted: an arm recovering before the drop ends, through Android's own detection of a stalled network (not known on
  the emulator).
* `both`: each waits about 5 s and a dial. The move needs a network to move onto as much as the reconnect does. Saving
  one round trip is worth about 1 ms on this loopback. Within 0.1 s.
* `port`: the server sees a known connection from a new port and validates it. No client acts: added wait under
  0.1 s for every arm, all within 0.1 s.

**What the emulator cannot make** (theory, labelled, never measured here): a radio's round trip (30–100 ms on mobile
data, where a reconnect's handshake costs one round trip more than a move's path check), Wi-Fi fading before it goes,
a phone's own data-stall detection with real traffic, a carrier NAT's rebinding, and iOS. So *within 0.1 s* on the
emulator does not carry to a phone where a round trip is near 100 ms. There, one round trip is the bound on what moving
saves at a change (derived).

**Fixtures and limits.** GitHub `ubuntu-24.04` runners with KVM, one per kind; the Android 36 `google_apis` x86_64
image, rooted for `silent`'s `iptables`; the series and link above; behaviour and the difference between interleaved
arms on one runner only, **no time a phone's**. Workflow `.github/workflows/reconnect-move-by-case.yml`, run when
`lab/reconnect-by-case/mode.json` reads `dry` (2 rounds, not counted) or `counted` (15).

**Dry run** (2 rounds a kind, run 51902293982 at `9490e7c02`, not counted): every kind's change was seen in the rows.
The cuts all succeeded, the relay rebound once a try, and `iptables` worked as root. `both` stopped at its fourth try,
on a page opened before it had a context (fixed: the wait for it). Its `silent` was not silent: dropping outgoing
packets with `iptables` makes each send fail with `EPERM` (`send_error … Operation not permitted` in the rows), a
notice a real dead access point never gives. So the kind now drops outgoing packets in `netem`, where a send succeeds
and vanishes (amended 2026-12-26). A first counted run, 51904747873, was cancelled for this before its first try, and a
second dry run of `silent` alone checks it. The dry run's failures at `silent` above came under the old drop. Rows:
[`reconnect-after-a-loss/by-case-dry-51902293982/`](reconnect-after-a-loss/by-case-dry-51902293982/).
The second dry run (51904903237 at `419da1416`, 2 rounds, not counted) shows no refused send at the drop, and failures
in both directions: [`by-case-dry-51904903237/`](reconnect-after-a-loss/by-case-dry-51904903237/).

## 9 · Results by kind, 2026-12-26 (measured)

Run 51906920666 at `773c7936c`, as §8 registers it (its last amendment, the second dry run, pushed in `773c7936c`'s
parent; the run created 06:06 UTC after that push). 15 rounds a kind, 90 tries a kind. **Fixtures**: five GitHub
`ubuntu-24.04` runners with KVM, one per kind; the Android 16 emulator (`sdk_gphone64_x86_64`,
`BE2A.250530.026.F3`, userdebug, rooted); WebView 162.0.8232.0 (snapshot 1779747) in the app shell probe; wlan0 and
eth0 (cellular) up; `switch-client` sha256 `f57af5e6…`, the cutter `c73a9c50…`; the release's `series-server
--raw-quic` at `2c2fc1849` with the patch; 60 frames of 607 232 B; 20 Mbit/s server to client. Rows:
[`reconnect-after-a-loss/by-case-51906920666-773c7936c/`](reconnect-after-a-loss/by-case-51906920666-773c7936c/),
one folder a kind (`tries.jsonl`, `rows/`, `read.jsonl` from `by_case.py read`). Logcat and the emulator's log are
left in the run's artifacts.

**Voids and failures.** `lost`, `back`, `both`, `port`: none, 360 of 360 tries ended whole. `silent`: 9 void, each a
start not reached in 90 s (Android kept Wi-Fi off the default for a while after the drop it had noticed). 24 failed:
the page 17 (12 of 14 fills, 5 of 14 reads), the reconnect 5 of 13 fills, the move 1 of 13 fills.

Added wait at the change, median s (reconnect · move · page), and the pre-registered verdict of the move and of the
page against the reconnect (n pairs; in brackets how many of them lie within ±0.1 s):

| kind | cycle | reconnect | move | page | move − reconnect | page − reconnect |
| --- | --- | --- | --- | --- | --- | --- |
| `lost` | read | 0.06 | 0.06 | 0.16 | **within 0.1 s** (15 of 15), median −0.004 | not decided (8), +0.09 |
| `lost` | fill | 0.12 | 0.07 | 0.20 | not decided (11 of 15), median −0.07 | not decided (8), +0.08 |
| `back` | read | 0.03 | 0.01 | 0.00 | **within 0.1 s** (12), −0.02 | **within 0.1 s** (13), −0.03 |
| `back` | fill | 0.23 | 0.02 | 0.25 | **move shorter** (0 within), −0.20 | not decided (8), +0.04 |
| `silent` | read | 15.67 | 15.45 | 20.12 | not decided (3 of 13), +0.01 | page longer (3 of 14), +7.96 |
| `silent` | fill | 19.64 | 20.00 | failed | not decided (1 of 13), +0.05 | not decided (5 of 13) |
| `both` | read | 5.00 | 5.04 | 5.16 | **within 0.1 s** (15), +0.03 | page longer (2), +0.14 |
| `both` | fill | 5.04 | 5.44 | 5.23 | **move longer** (1), +0.42 | page longer (0), +0.19 |
| `port` | read | 0.01 | 0.00 | 0.00 | **within 0.1 s** (15), −0.01 | **within 0.1 s** (15), −0.01 |
| `port` | fill | 0.00 | 0.00 | 0.00 | **within 0.1 s** (14), −0.00 | **within 0.1 s** (14), −0.00 |

**What each kind showed** (measured, from the rows; the why is theory where marked):

* `lost`: as §6, and on demand as well. The reconnect re-dialled once and the move moved once in every try.
* `back`: in a fill the reconnect waited one frame more, 0.23 s against 0.02 s in every one of 15 pairs. That is
  the fix's cost (§3), now measured. The frame begun on the old connection is asked again whole on the new one, and
  it lands after the frame's own time: X(F) = 607 232 B × 8 / 20 Mbit/s = 0.24 s (*derived*). Frames whole twice
  came to at most 1.017× the bytes for each byte needed. More was sent and left unfinished on the old path, which
  this count does not see (§8). On demand, no frame is in flight at most changes, and the two tie.
* `silent`: no arm heard the drop itself. Android noticed in some tries: about 10–12 s in, it took Wi-Fi off the
  default (rule messages on rtnetlink), and both Rust arms then re-dialled or moved onto cellular. Otherwise each waited
  for the drop to end at 20 s. The spread between arms (−7.6 to +6.9 s) is that system's timing, so no cell decides.
  **Two defects showed here:**
  * In a fill, both Rust arms failed in 6 tries with the same rows: the drop ends, the connection never resumes, quinn's
    idle timeout closes it 30 s after its last packet (`closed conn=0 timed out` at 33 s), and the client neither
    re-dials nor ends. Its frames stay owed until the 120 s limit. *Theory*: in a fill the client has nothing to send,
    and the server's probes were backed off past the 10 s left. On demand, each new ask gets the connection going again.
  * The page failed its frames. Six re-dials about a second apart went to the silent Wi-Fi, still the web view's
    default ("Opening handshake failed"), and then the frames owed were failed: "the session was lost and could not be
    re-dialled". 17–21 of 40 frames in 5 reads, and 12 of 14 fills not done in 120 s. A reader with mobile data up
    loses those frames for good.
* `both`: on demand all three waited the 5 s and a dial. In a fill the move waited 0.42 s more than the reconnect in
  14 of 15 pairs. After the move, its next frame landed 0.45–1.19 s after the client saw cellular, in 14 of 15 tries
  (0.19 s in one). After the reconnect, its next frame landed 0.23–0.28 s after the change, about one frame's time. *Theory, not checked*: the moved connection carries its loss state across the
  5 s outage, and quinn's estimate for the new path starts at its 333 ms default. A new connection measures its round
  trip at once.
* `port`: the server took each rebind as a known connection on a new address (the relay's log: one rebind a try).
  No client acted, and no arm waited.

**Where the host saturates.** Not read: the runners' CPU was not sampled. The shaped link binds every fill (60 frames,
36.4 MB at 20 Mbit/s = 14.6 s, *derived*). Nothing here is claimed past it, nor for a link that is not one shared
bottleneck: Wi-Fi and cellular here both reach the server through the emulator's one NAT.

**By the rule: a kind sets them apart, Wi-Fi back in a fill** (the move shorter by 0.20 s). Both down 5 s in a fill
sets them apart the other way (the reconnect shorter by 0.42 s). Every other cell is within 0.1 s, or not decided with
its median within ±0.1 s: `lost` in a fill (−0.07 s) and `silent` (+0.01, +0.05 s, set by the system's own timing).

**What moving would save there** (derived). One frame's time at each Wi-Fi return that comes during a fill: 0.20 s
measured here, X(F) in general (0.24 s for this series at 20 Mbit/s). `SWITCHES-HOW-OFTEN` (`switches-how-often.md`
on `claude/switch-cases`) finds 0.74–2.53 switches an hour between Wi-Fi and mobile, at all hours, not reading hours,
and none of them timed against a transfer. About half are returns. So the move saves at most 1.3 × 0.20 ≈ 0.25 s an
hour, and only if every return lands in a fill. The move loses 0.42 s each time both networks drop together during
a fill. How often that happens has no source (`RECONNECT-CASES-HOW-OFTEN` does not count it). **Recommendation**: the
first version reconnects, and moving waits for a reason. What the move gains, at most a quarter of a second an hour,
is smaller than one loss in a fill after both networks drop, on this rig. On a phone, where a round trip is near
0.1 s, the move saves up to one more round trip at each change (theory, §8), which this emulator cannot show.

**The page, for context.** It waited 0.1–0.2 s longer than the reconnect at a loss and after both down, and it tied
at Wi-Fi's return and the port change. At a silent Wi-Fi it failed: 17 of 28 tries lost frames or did not finish,
against 6 of 53 for the Rust arms. Those 6 come from the defect above and are fixed there too.

**Scope.** One Android 16 emulator a kind, one shared bottleneck at 20 Mbit/s, a ~1 ms path, frames of 607 kB, five
kinds of change, mobile data kept up. Not covered: a phone's radio and its time, Wi-Fi that fades, a carrier's NAT,
iOS. **No time here is a phone's.**

**For the owner, in plain words.** We compared two ways of surviving a network change: opening a new connection
(reconnect) and moving the old one to the new network (move). We tried them on an Android emulator through five
kinds of change, while browsing and while downloading a series. In most kinds they came within a tenth of a second.
There were two exceptions, both during a download. When Wi-Fi comes back, reconnecting downloads the current picture
again, which cost about 0.2 s. When both networks drop for 5 s, moving was 0.4 s slower. Wi-Fi comes back about once
an hour, so moving would save at most a quarter of a second an hour. That is not worth building moving first. The
test also found two real faults when Wi-Fi goes silent without the phone noticing. Our test client gives up its
download if the old connection times out. Worse, the shipped web page gives up the pictures it was fetching after
about ten seconds, even though mobile data was there all along. Both are now queued for a fix.

## 10 · The test client after a silent drop outlasts its connection (pre-registered 2026-12-26, before any counted run)

**Found** (§9, measured): in `silent` in a fill, both Rust arms failed 6 tries with the same rows. The drop ends at
20 s, the connection does not resume, quinn's idle timeout closes it 30 s after its last packet, and the client
neither re-dials nor ends until its 120 s limit. Under the system's word (`--trigger os`) a close changed nothing.

**Two remedies, by reading** (quinn-proto 0.11.19, `connection/mod.rs`, read 2026-12-26):

* *Why 10 s with a live path did not resume it* (theory, not checked: no try logged its round-trip estimate). A probe
  is sent `pto_base · 2^k` after the last one, `pto_base` being `srtt + max(4·rttvar, 1 ms)` plus the peer's 25 ms
  ack delay (`pto_time_and_space`, `MAX_BACKOFF_EXPONENT = 16`). In a fill only the server has packets in flight;
  the client sends acks alone, which arm no probe, so nothing leaves it. The server's probes fall at P·(1, 3, 7, 15,
  31, 63, 127…) after the drop starts. None falls between the drop's end (20 s) and the idle close (30 s) when P is in
  0.24–0.32 s, 0.48–0.65 s or 0.97–1.33 s, a few round trips of a queued 20 Mbit/s link: the next probe comes after
  the close. Outside those P a probe lands in the window and the connection resumes, which would explain why only
  some tries failed.
* *(1) A close with frames owed is a loss whatever the network says*: re-dial on the default network and ask every
  owed frame there. A closed connection has nothing to move or to finish beside a new one, so the move re-dials too.
  This is `client/native/src/redial.rs`'s rule at the session's end. Built: `lab/switch-client/src/run.rs`, about 20 lines
  changed, and a loopback test (the path dark until the client's 1 s idle timeout closes it, no network word) that
  fails today and with the rule taken out.
* *(2) A client keep-alive under the idle timeout*: two lines (`TransportConfig::keep_alive_interval`). It saves the
  connection when the drop ends before the close, and does nothing for one that outlasts it, so (1) is needed either
  way. Cost (derived): at an interval K a connection with nothing to send sends one PING and draws one ACK each K,
  2 × 3600 / K packets an hour, 720 at K = 10 s (needed to be heard within 10 s of the drop's end), about 36 kB an
  hour at ~50 B a packet, on every idle connection, and it keeps the server's session alive for as long as the reader
  stays. Not built: (1) is the fix.

**The decision.** If after a close with frames owed the client re-dials and ends the fill, the fix merges and the
phone sitting's `D1` runs on it. If it does not, the rows name the line that stops it.

**Protocol.** §8 and its void and failed rules as written, kind `silent` only, all three arms (the page unchanged,
a control), 15 rounds, seed 20261226, the client this branch's. Its own workflow,
`.github/workflows/quiet-wifi-switch-client-redial.yml`, on the same CI image, server, series and shaping as §9.

**Predictions** (theory). In a fill, no Rust try fails. Each Rust try whose rows close the current connection
(`closed conn=N timed out`) with frames owed has, after it, a `change closed`, a dial and `end done`, every frame
whole; such a try's added wait is near 30 s (the close, then one dial), not the 120 s limit. On demand nothing
changes from §9. **Refuted** by any Rust fill failed with a close of the current connection and no dial after it, or
with a dial after it and frames still missing: either names the line. Tries that close nothing are counted and are
not evidence either way. The §8 cell verdicts are reported and decide nothing here (§9: the system's timing sets them).

## 11 · Results of §10, 2026-12-26 (measured)

**Fixtures.** CI run 51921315210 at `265ff8a09` (pre-registered at `2bef6b464`), one Android 16 emulator
(`system-images;android-36;google_apis;x86_64`, GitHub's `ubuntu-24.04` runner), the switch client this branch's
for `x86_64-linux-android`; the server, page and series as §9 (`series-server --raw-quic` at `2c2fc1849` with the
patch, 60 frames of 607 232 B, 20 Mbit/s server to client); kind `silent`, 15 rounds, seed 20261226, three arms × two
cycles. Rows: [`reconnect-after-a-loss/redial-51921315210-265ff8a09/silent/`](reconnect-after-a-loss/redial-51921315210-265ff8a09/silent/).

**Voids and failures.** Void, a harness fault (the try did not start on Wi-Fi in 90 s): reconnect 4 read and 6 fill,
move 4 read and 3 fill. Failed: no Rust try, 0 of 43 counted (reconnect 11 read and 9 fill, move 11 read and 12
fill). The page failed 5 of 10 reads and 9 of 9 fills, as in §9: its fix is its own.

**The prediction holds.** Six Rust fills closed their connection at the idle timeout (`closed conn=0 timed out` at
33.0–33.1 s, three of each arm: the same count as §9's six failures). In each the `change closed` came in the same
millisecond, a new connection was dialled and asked the fill from its first owed frame within 3 ms (1-RTT, the
loopback hop), and the run ended `done` at 45.5–45.6 s, every frame whole. Their added wait was 30.21–30.26 s, the
close and one dial, against the 120 s limit before. Bytes received twice in those tries: 0.55–0.58 MB, the part of the
frame begun on the dead connection, about 1.016× the 36.4 MB needed (derived). The 31 other Rust tries closed nothing,
as §10 said they would not count. No Rust try's close went without a dial.

**Cells** (§8's rule, deciding nothing here): move against reconnect, read: not decided (n 10, median +0.71 s);
fill: not decided (n 9, median +0.003 s). Page against reconnect, both: longer.

**Verdict, its scope.** After a close with frames owed the switch client re-dials and ends the fill, in both arms, on
one emulator at one shaped bottleneck. **The fix merges** and the phone sitting's `D1` can run on it. What the 30 s
costs a reader is the idle timeout, which this client does not shorten: §10's keep-alive (2) is the lever if a phone
shows silent drops shorter than the timeout often enough, at about 720 packets an hour for each idle connection.

**For the owner, in plain words.** When Wi-Fi went silent for 20 seconds and the phone did not notice, our test
client sometimes waited out its whole two-minute limit: its connection had timed out, and nothing told it to open a
new one. It now treats a connection that closes while pictures are still owed as lost, and opens a new one at once.
In the rerun, the same thing happened six times out of 43 counted tries, and all six now finished: the download picked up again 30 seconds after the
drop started, instead of never. This is the rule the product's native client already follows. A keep-alive ping
could cut those 30 seconds when the silence ends early, but it costs traffic on every idle connection, so it is left
until a phone shows it matters.
