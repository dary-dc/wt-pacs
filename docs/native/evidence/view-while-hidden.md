# What the app's view sends and tries while the app is hidden

Pre-registered 2026-12-26 by the row's worker, before the first counted run. The view: the release's viewer over the native
client on Android ([`under-page-whole.md`](under-page-whole.md)), with the fixes joined on `claude/under-page-whole-together`
and its 1 s keep-alive ([`../../transport/evidence/server-restart.md`](../../transport/evidence/server-restart.md)).

## Decision

From the moment the app leaves the screen, what does the view send or try, and until when? It decides whether the view
needs a rule for being hidden before the owner picks the keep-alive's interval.

* **Nothing after the session ends, or the process frozen soon:** no change; one line in the transport design's *Open*
  item on the interval.
* **Dials that go on while hidden:** a fix row and its review, the simplest form first: no dial while hidden, one at the
  return.

## Reading (*theory*, read 2026-12-26)

* **The view dials only while it owes frames.** `lab/app-painter/src/whole.rs` `serve`: a new view session is dialled when
  there is none and a frame of a filled view is missing or an asked frame has not landed; after a session that landed
  nothing, a second later (`REDIAL_WAIT`). A view whose fill is whole and that asks nothing dials nothing, its session ended
  or not. So "it dials again each second" holds only for a view that owes frames.
* **The open session pings each second** (`KEEP_ALIVE`, `client/native/src/transport.rs`) and ends at quinn's idle timeout,
  30 s after the last packet read (quinn-proto 0.11.19, `config/transport.rs`: `max_idle_timeout: Some(VarInt(30_000))`).
* **The network is cut 5 s after leaving** for a uid at or past `PROCESS_STATE_TOP_SLEEPING` (AOSP android-16.0.0_r1,
  `NetworkPolicyManagerService`, quoted and measured on this emulator in `page-whole-android.md` §The return's dial on
  `claude/page-whole-android`, PR 966).
* **Home: the process is frozen 10 s after it is cached.** AOSP android-16.0.0_r1, `CachedAppOptimizer.java`:
  `static final boolean DEFAULT_USE_FREEZER = true;` and `static final long DEFAULT_FREEZER_DEBOUNCE_TIMEOUT = 10_000L;`;
  `OomAdjuster.java`: `if (proc.mState.getCurAdj() >= mConstants.FREEZER_CUTOFF_ADJ) { // Oomscore is in a high enough
  state, it is safe to freeze.`; `ActivityManagerConstants.java`: `DEFAULT_FREEZER_CUTOFF_ADJ = Flags.prototypeAggressiveFreezing()
  ? ProcessList.HOME_APP_ADJ : ProcessList.CACHED_APP_MIN_ADJ;`. At home the app was measured cached (`procState=LAST`,
  PR 966).
* **Screen off: the process is not frozen.** `OomAdjuster.java`, the top app with the screen asleep: `} else if (app ==
  topApp) { adj = FOREGROUND_APP_ADJ; schedGroup = SCHED_GROUP_BACKGROUND; state.setAdjType("top-sleeping");`. Adj 0 is
  under the freezer's cutoff, so the process runs on with its network cut.
* **iOS, documents only.** Apple, *Preparing your UI to run in the background*: "When the user exits a foreground app,
  that app moves to the background state briefly before UIKit suspends it." *Managing your app's life cycle*: "UIKit
  moves the associated scene to the background state and eventually to the suspended state." Not run.

## Prediction

Four visits, each sent away for 180 s: by the home key (`home`) or the screen's sleep (`screen-off`), the view's fill whole
when it leaves, or owing frames (`-owed`: the view's server stopped, `SIGSTOP`, at the fill's first frame, continued at
the return).

| | home | screen-off | home-owed | screen-off-owed |
|---|---|---|---|---|
| frozen | within 25 s, to the return | never | within 25 s | never |
| datagrams at the server's port from 8 s on | none | none | none | none |
| dials while hidden | none | none | none | at least 3: the stalled session ends about 30 s after the stop, then a dial that fails at 30 s, again each 31 s |
| the session's end | not while hidden | once, 25–45 s after leaving (5 s + 30 s) | — | — |
| at the return | no dial | no dial | a dial within 30 s, the fill whole after it | a dial within 30 s |

*Refuted by:* a datagram reaching the server's port after 8 s (the cut is not what PR 966 measured); a home visit not frozen
by 25 s (dials could run on hidden); any dial while hidden in the whole visits (the reading of `serve` is wrong); no dial,
or fewer than 3, in `screen-off-owed` (a dial does not run hidden as read). Only `screen-off-owed`'s dials, if they come as
predicted, lead to the fix row.

## Protocol

`HIDDEN=180 lab/viewer-shell/android/whole.sh`, run by `.github/workflows/view-dials-while-hidden.yml` on a push to
`claude/view-dials-while-hidden`: 3 rounds, the four visits in a seeded order each round (`hidden-<round>`), a fresh view
server each visit. Counted:

* **The app's own notes** (`whole.rs`, ms from its connect): each dial, failed dial and session end, and the view
  session's UDP datagrams at leaving and at its end (quinn's counts of datagrams built for the socket and read; one the
  system drops counts as sent; a failed dial's datagrams are not counted).
* **The host's capture** at the view server's port (`tcpdump -i lo`, the emulator's sockets reach the host's loopback):
  what arrives and what leaves, by the host's clock.
* **The process's state** each 5 s (`dumpsys activity processes`: `curAdj`, `isFrozen`).

`lab/viewer-shell/whole/hidden.py OUT` gives each visit's counts and the prediction's checks (`OUT/hidden.json`).

*Fixtures and limits:* the demo's `dbts_a1` view series, one Android 36 x86_64 emulator (`google_apis`, swiftshader), one
`ubuntu-24.04` runner, the servers on its loopback. Behaviour and order only: no radio, no battery, no phone's time; the
emulator's freezer and network rules are AOSP's, a phone maker's may differ. The owed visits stand in for a fill that
outlasts the app's leaving: a stopped server, not a slow network. iOS by its documents only (*theory*).

## Results (2026-12-26, *measured*)

Counted run: CI 51980770255 at `481ca70c8`, the page pushed first at `e420424a9`. Rows, the host's capture, the process's
polls and `hidden.json`: [`view-while-hidden/run-51980770255-481ca70c8/`](view-while-hidden/run-51980770255-481ca70c8/)
(the screenshots and logcats are left in the run's artifact). Behaviour and order only.

| | home | screen-off | home-owed | screen-off-owed |
|---|---|---|---|---|
| adj while away | 201, then 701 from 5.1–5.5 s, then 910 from 60.8–65.9 s | 1, throughout | as home | as screen-off |
| frozen | from 70.9–76.0 s, to the return, 3 of 3 | never, 3 of 3 | from 70.9–76.0 s, 3 of 3 | never, 3 of 3 |
| datagrams reaching the server's port, first 5 s / from 8 s | 6–7 / 0 | 4–7 / 0 | 4–5 / 0 | 5–6 / 0 |
| the view session's end | 35.9–36.3 s, hidden, 3 of 3 | 35.1–35.2 s, 3 of 3 | 27.3 s (the server stopped 3.6–3.8 s before leaving) | 25.9–28.5 s |
| datagrams the session built while hidden, none of them arriving | 43–45 | 41–44 | 27–28 | 26–28 |
| dials while hidden | 0 | 0 | 1 failed at 57.3 s, a second in flight at the freeze, failed at the return | 5, failed at 55.9, 86.9, 117.9, 148.9, 179.9 s (2 of 2 owed) |
| at the return | no dial, 3 of 3 | no dial, 3 of 3 | a dial at 1.0 s, the fill whole 2.6–3.0 s after the return | a dial at 0.3 and 0.9 s, the fill whole 1.7–1.8 s after the return |

*Against the prediction:* the network was cut as predicted (no datagram from the client reached the port after 8 s in any
visit). Screen off came out as predicted, dials included. **Home did not**: the process was frozen 71–76 s after leaving,
not within 25 s. The reading missed a state. A process that has just left is the previous app (adj 700) for 60 s, and is
cached and frozen only after that: AOSP android-16.0.0_r1 `ActivityManagerConstants.java`:
`private static final long DEFAULT_MAX_PREVIOUS_TIME = 60 * 1000; // 60s` and `ProcessList.java`:
`public static final int PREVIOUS_APP_ADJ = 700;`. That matches the measured adj (*derived*: 60 s plus the 10 s debounce).
So at home the session ends hidden as it does with the screen off, and an owed view dials hidden until the freeze.

*Misses and artifacts:* `hidden.py` marks the owed visits "networkCut" false for one datagram *from* the server. In each
case it is the stopped server's queued reply, sent at its `SIGCONT` 1–2 ms before the return's time is taken. It is the
protocol's order, not a datagram during the cut. Round 1's `screen-off-owed` is not an owed visit: the fill outran the
stop and was whole before the app left (56 of 56 landed; `held` 53 in the record taken before). Its "no dial" is that.

*Verdict (scope: one Android 36 emulator, AOSP's rules, behaviour only):* **the view dials while hidden** whenever it owes
frames. That is one dial each 31 s (a 30 s handshake timeout on the cut network, then the 1 s wait), for as long as the
screen is off, and at home until the freeze about 70 s in. None of those datagrams leaves the device here (the cut is the
kernel's, *theory* for a phone). Each dial still wakes the process for its handshake's retransmissions. A view that owes
nothing does not dial hidden. Its keep-alive is answered for the first 5 s, and then about 43 more datagrams are built and
dropped until the idle timeout ends the session at about 35 s. By the brief this is a fix row: no dial while hidden, one
at the return.

*For the owner, in plain words:* when the app goes to the background, Android cuts its network after 5 seconds, and at
the home screen it freezes the app only after about 70 seconds, not 10 as we read. If the view is still waiting for
images then, it keeps trying to reconnect about every 30 seconds, all of which the phone throws away. A view that has
everything does not reconnect; its connection just ends after about 35 seconds. The fix is to stop reconnecting while the
app is hidden and reconnect once it comes back. It is queued with its review. Nothing to decide here. The keep-alive's
cost while hidden is about 5 seconds of pings, then nothing reaches the network.

## The fix: no dial while hidden (pre-registered 2026-12-27, before its first counted run)

*The change.* `lab/app-painter/src/whole.rs` `serve` keeps the `Ask::Shown` it already gets and dials the view's and the
exact series' sessions only while the app is shown. Leaving aborts the dials in flight; the return dials with no wait. An
open session is left to its idle timeout. The view notes each dial as it is begun (`view dial after <wait> ms`), and an
aborted one (`view dial aborted: hidden`). `hidden.py` counts a dial by its start, the note's time plus its wait, so a dial
begun before the freeze is no longer read as the return's.

*Decision.* As predicted below, the fix stands and goes to its review. Closing the open session on leaving as well is not
built unless this run shows a client datagram reaching the server's port after the cut: the open session's last 30 s
would then cost the network, and they did not in the run above.

*Arms.* The protocol above, five visits a round in a seeded order (`hidden-<round>`), 3 rounds, 180 s away: the four visits
on the fix, and the mutant `screen-off-unchecked-owed`, a build with the view's dial condition stripped of the shown check
(`lab/viewer-shell/whole/shown-unchecked.patch`), sent away with the screen's sleep while owing frames.

| | home | screen-off | home-owed | screen-off-owed | screen-off-unchecked-owed |
|---|---|---|---|---|---|
| client datagrams at the server's port from 8 s | none | none | none | none | none |
| frozen | within 90 s, to the return | never | within 90 s | never | never |
| dials begun while hidden | none | none | none | none | at least 3 |
| dials begun in the 30 s after the return | none | none | one within 1 s | one within 1 s | — |
| the session's end | once while hidden, 25–45 s | once while hidden, 25–45 s | — | — | — |
| the fill at the return's record | whole | whole | whole | whole | — |

90 s is the measured freeze (71–76 s) with a poll and slack (*derived*). In the run above the screen-off visits note a
hide and a show again 0.7–0.8 s after the return (the keyguard's dismissal, *not checked*): on the fix it may abort the
return's first dial and begin another at once; both count as begun after the return.

*Refuted by:* any dial begun while hidden on the fix; an owed visit on the fix with no dial begun within 1 s of the return
or its fill not whole; fewer than 3 dials begun hidden in the mutant (the check would not see the fault). `hidden.py`'s
`fix` checks are these; the run above still gives its own `predicted` checks byte for byte.

*Fixtures and limits:* as the protocol above. Behaviour and order only.

### The fix's results (2026-12-27, *measured*)

Counted run: CI 52050157120 at `41ca5098a`, its prediction pushed first at `3b9d62f2b`. Rows, the host's capture, the
process's polls and `hidden.json`: [`view-while-hidden/run-52050157120-41ca5098a/`](view-while-hidden/run-52050157120-41ca5098a/)
(the screenshots and logcats are left in the run's artifact). `hidden.py` reruns on them byte for byte. Each of the 15 visits
came out as predicted, 3 of 3 for each arm.

| | home | screen-off | home-owed | screen-off-owed | screen-off-unchecked-owed |
|---|---|---|---|---|---|
| frames held at leaving, of 56 | 56 | 56 | 20–41 | 33–42 | 25–51 |
| client datagrams at the server's port, first 5 s / from 8 s | 6–8 / 0 | 4–5 / 0 | 5–6 / 0 | 5 / 0 | 5 / 0 |
| frozen | from 70.6–76.0 s | never | from 70.7–75.5 s | never | never |
| the view session's end, hidden | 36.0–37.1 s | 35.4–35.9 s | 27.4–27.5 s | 26.8 s | 26.8 s |
| dials begun while hidden | 0 | 0 | 0 | 0 | 5, at 26.8, 57.8, 88.8, 119.8, 150.8 s |
| dials begun after the return | 0 | 0 | one at 0.44–0.59 s, dialled 8–24 ms later | one at 0.05–0.08 s, dialled 7–14 ms later | the hidden loop's, then one at 0.55–0.68 s |
| the fill at the return's record | whole | whole | whole, 0.2–1.1 s on | whole, 0.1–0.2 s on | whole, 0.1–0.7 s on |

The mutant's return shows the keyguard's hide and show again (0.55–0.68 s after the return): its dial then waiting is
aborted and another begun at once (`view dial aborted: hidden`). The fix's owed visits had dialled by then, so none was
aborted.

*Verdict (scope: one Android 36 emulator, AOSP's rules, behaviour only):* **the fix holds.** A view owing frames begins no
dial while hidden, and begins one at the return: within 0.1 s with the screen off, within 0.6 s at home, where the process
thaws first. The mutant without the shown check dials hidden every 31 s again, so the check is what stops it. The whole
visits are as before. No client datagram reached the server's port after the cut in any visit, so closing the open
session on leaving is not built (*Decision* above).

*For the owner, in plain words:* the app no longer keeps trying to reconnect while it is in the background. When it comes
back it reconnects at once and the missing images arrive within about a second. Turning the fix off brings the background
retries straight back, so the test catches it. Nothing to decide.
