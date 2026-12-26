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

## Results

None yet.
