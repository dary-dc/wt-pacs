# On Android, what does our own transport still gain at a network change over the page as shipped?

*Pre-registered 2026-12-25, before the first counted run, by the row that built the joining. Emulation only:
behaviour, order, and differences between arms interleaved on one runner; no time here is a phone's. Labels:
**source** (quoted from the file named), **measured** (a run, named with its fixture), **derived** (arithmetic on
those), **theory** (reasoned, not checked).*

## 1. The decision

Since PR 873 (`851d5130c`) the page as shipped ends its re-dial's wait when a network arrives
(`docs/transport/evidence/redial-after-a-drop.md` §5). `docs/app/decision.md` §1 (on `claude/app-docs-gather`) prices
our own transport against the page *before* that change. **Decides:** what is left for our own transport on Android at
a network change, in a reader's words: the wait for the frame, and frames late at a reading pace.

| outcome, per moment (§4) | leads to |
| --- | --- |
| **tie**: every Rust arm within 100 ms of the page in at least 6 of 8 paired rounds | on what an emulator shows, Android's own gain at a network change is nil: an Android app is built as the place to build and try the network part's Rust for the iPhone, and for the choice of network, not for Android's wait (`decision.md`'s "if it is fast" branch) |
| **native shorter**: a Rust arm 100 ms or more shorter in at least 6 of 8 | that arm's mechanism is a gain an Android app keeps; its size is a phone's question, the arm the one to time there |
| **page shorter**: a Rust arm 100 ms or more longer in at least 6 of 8 | the mechanism is found before the verdict is written (the brief): the Rust client as run here, not the idea, is first suspect |
| **not decided at this n** | no claim on that moment |

## 2. Arms, one emulator, one server, one series

* **page**: the page as shipped, `built`, this branch's client (the release's tip `851d5130c`; only
  `lab/session-survival/page.js` gains `jump=`), in the app shell probe's web view: the web view cell of
  `docs/transport/evidence/frames-over-http3.md` §The phone cell in the app's web view, its tools at
  `claude/webview-fetch-fill-cell` `87936ec45` checked out pinned in the job, not copied. Its `built` arm is the
  shipped page at its best: in the wake's rerun the `change=redial` and `change=recycle` options were not shorter than
  `built` at the drop (§5's table: 0–249 and 188–253 ms against 208–290).
* **native**: `switch-client --mode native --trigger os`: the native client's plain reconnect
  (`native_client::redial`, `docs/native/design.md` §First version) on the kernel's word (rtnetlink).
* **reconnect**: `--mode reconnect --trigger os`: the new connection made before the old one breaks while the old
  address stays (at Wi-Fi's return); at a loss the old path is gone and it is a reconnect.
* **migrate**: `--mode migrate --trigger os`: the same connection moved to a socket on the new network.

The Rust arms are `lab/switch-client` at `claude/native-keep-alive-late-route` `2448c66c7`, built for
`x86_64-linux-android` with NDK 27, run from `adb shell` (the shell user, not an app: the kernel's word stands in for
`ConnectivityManager`'s). All four dial the release tip's `series-server` with `--raw-quic` beside WebTransport on one
port; **`bbr-min-rtt-from-start` is in no arm** (the release's server does not carry it). The series: 60 frames of
607 232 random bytes (`dbts_a1`'s per-frame size).

## 3. Order

Eight rounds; each round holds the eight tries (four arms by two cycles) once, in an order drawn by
`random.Random(20261225)` (`native_gain.py` `orders`). Before each try, cellular is waited down (at most 90 s, the
web view cell's rule) and `mobile_data_always_on` is 0, the holders of cellular disabled, as that cell sets them;
10 s settle after each.

## 4. Moments and measures

* **read**: one frame a second, one ahead (frame *i* asked at *i* s, due a second later); Wi-Fi lost at 7.9 s (about
  0.1 s before frame 8's ask); once frame 8 is whole the reader jumps to frame 40, asked at once; Wi-Fi back at
  19.9 s. The page's clock starts when it can ask, the client's at its start (its dial included).
* **fill**: the 60 frames as one ask; Wi-Fi lost at 0.3 s, back 12 s later.

For each try, by one rule for every arm (`native_gain.py` `moments`, handover.py's `extra`): **loss** (read, fill) and
**back** (read), the longest gap between frames' arrivals over the moment less the longest gap before the loss;
**jump**, frame 40's arrival less its ask; **late**, frames other than 40 whole after their due time, and by how much
in all (`late_ms`). Each Rust arm is paired with the page in its round: Rust less page.

Void: a try with cellular up before the drop, a page started off Wi-Fi or not done in 120 s, a client that did not
exit 0. Voids are listed, not rerun.

## 5. Predictions (*theory*, before any counted run)

* **loss, read.** The page: about 0.2–0.4 s (§5's rerun measured 208–290 ms with 100 KiB frames; here frame 8 is
  larger). Every Rust arm needs a route to the server before it can dial or move, which comes with cellular (the page
  saw cellular 0.26–0.35 s after the drop, §5), and the page now dials on that same arrival: **a tie**. A Rust arm
  shorter by 100 ms or more would mean the kernel's route reaches the client earlier than the web view's `change`
  reaches the page; the rows' `netlink` times against the page's `change` would show it.
* **jump.** Frame 40 is asked on a connection a second old in every arm (migrate's on a path a second old), each with
  its window started again: **a tie**.
* **back.** With mobile data not kept, cellular lingers and goes; the page's session dies with it and is re-dialled
  at 22–30 ms (§5); reconnect dials on Wi-Fi while the old finishes; migrate moves: **a tie**, every arm under 0.1 s.
* **late.** About one frame (frame 8) in every arm: **a tie**.
* **loss, fill.** Each reconnect asks again from its first missing frame; migrate keeps the half frame, worth a few
  milliseconds at the emulator's speed: **a tie**.

Refuted, per moment, by any outcome of §1 other than *tie*. What theory would not explain is the page shorter.

## 6. Fixtures and limits

One GitHub-hosted `ubuntu-24.04` runner; the `android-36` `google_apis` x86_64 emulator, its Wi-Fi and cellular both
the emulator's own NAT to the runner (`emulator_networks.py` reads them); the Chromium snapshot `1779747`'s
`SystemWebView.apk` (162.0.8232.0) made the provider; the probe's `cleartextAllowed` debug build. The server on the
runner's loopback, reached as `10.0.2.2`. Not a radio, not a phone, no loss, no shaping; the emulator's NAT hides
which network a packet came by. The page paints nothing (`decode: false`) and neither does the client: the frame
**whole at the client** stands for the frame on screen in every arm. The workflow is
`.github/workflows/native-gain-android.yml`; `ROUNDS: 1` is the dry run (the tools' check, not counted), 8 the counted
run.

## The dry run (2026-12-25, the tools' check, not counted)

Run 51803807421 at `0af154c22` (this page and §5 as pushed there), `ROUNDS: 1`: eight tries, none void; rows in
[`native-gain-android/dry-1/`](native-gain-android/dry-1/). What it showed of the tools:

* the switch client runs from `adb shell` on the emulator, binds to the default network by its probe's mark
  (`src=10.0.2.16@net107`), hears rtnetlink and reconnects or moves on it; the page's tries ran as the web view cell's;
* a Rust fill ends within about a second, before Wi-Fi's return, so its rows hold one switch: the reading now takes a
  fill with one switch (`moments`), tested and mutated;
* added to the reading, for the mechanism: `seen`, when each arm first had a network after the loss (the page's `change`
  to a type not `none`; the client's `change` row), and `ready`, when its new connection or path was up (the page's
  `dial-ready`; the client's `handshake` or `answered`).

One round, so no verdict; §1, §4 and §5 unchanged. Raw times of that round (*measured*, behaviour): at the loss in a
read the page added 320 ms and the Rust arms 148–156 ms; the page saw cellular 319 ms after the loss, the clients'
route changed 258–274 ms after it. At Wi-Fi's return the page kept its session on cellular (the emulator's cellular
stays up: the emulator pilot of 2026-12-22 found its cellular network never torn down) while every Rust arm went to Wi-Fi when the route did, about 4 s after
the return.

## Results

Not yet run.
