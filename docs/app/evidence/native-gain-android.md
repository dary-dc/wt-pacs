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

## Results (2026-12-25, *measured*, behaviour; times only between arms on the same runner)

Run 51806019245 at `bc98044c4` (the tools as the dry run left them; this page's §1–§5 at `0af154c22`, pushed before
it), `ROUNDS: 8`: 64 tries, **none void**; every page read asked frames 0–8 (and 9 in round 3) then 40–59, frame 40 asked as frame 8 landed, cellular down before every drop. Rows and the reading:
[`native-gain-android/counted-51806019245/`](native-gain-android/counted-51806019245/) (`read.jsonl` is
`native_gain.py read` of them). The fixtures are §6's; the switch client's sha256 is in `switch-client.sha256`.

| moment | page | native | reconnect | migrate | verdict (§1), native / reconnect / migrate |
| --- | --- | --- | --- | --- | --- |
| loss, read | 30–981 ms | 150–203 | 126–245 | 136–183 | not decided / not decided / not decided |
| jump | 13–429 ms | 16–54 | 22–65 | 4–7 | tie / tie / not decided |
| back | −6–27 ms | 28–231 | 30–246 | 21–223 | not decided / **page shorter** / tie |
| late | 0–26 ms, one frame once | 0 | 0 | 0 | tie / tie / tie |
| loss, fill | 216–3084 ms | 108–260 | 136–231 | 110–196 | not decided / **native shorter** / **native shorter** |

Paired differences (Rust less page, ms, rounds 0–7), from `read.jsonl`: loss in a read, native −119 −132 −97 −809 89
−29 173 −106, reconnect −63 −122 −53 −790 49 15 110 −96, migrate −152 −104 −117 −817 59 −78 113 −79; loss in a fill,
native −2824 −2815 −72 −62 −88 −145 −13 −190, reconnect −2853 −2818 −113 −143 −76 −105 −33 −187, migrate −2888 −2842
−109 −123 −77 −143 −93 −134; back, reconnect 148 200 178 58 243 190 27 181.

**Where the page's wait comes from** (*measured*, the page's own events beside the client's rows):

* **The web view kept a dead session in 3 of 16 losses.** In 13 the session closed 0.2 s after the drop and the page
  dialled on cellular's arrival, as §5 of the wake's page found. In rounds 0 and 1 of the fill and round 3 of the read it
  did not: the page saw cellular 310–358 ms after the drop, dialled nothing, and waited for its session to end, by its
  own 3 s silence (fills: closed at 3101 and 3129 ms, the fill asked again from frame 9 and 10) or by the web view's
  close at 1059 ms (the read, where frame 9 was asked on the pace before frame 8 landed). As shipped, `built` dials at a network change only once its session has ended. Every Rust
  arm acts on the route's change, so none waited so (0 of 48).
* **Otherwise the clients are a little earlier at each step.** The kernel's route reached the clients 256–379 ms after
  the drop (medians 281–321); the web view's `change` reached the page at 283–366 (medians 321 and 355): about 35 ms
  later (*corrected 2026-12-25*: from stamps the adb call separated, §7; 15–31 ms at the medians from one stamp, §8). A Rust connection or move was up 1–3 ms after that; the page's dial 13–28 ms after it when it dialled at once.
  In the five reads where the session closed promptly and frame 8 rode the new one, the page's loss was 222–308 ms
  against 126–245 for the clients.
* **Where frame 8 fell.** The page's pace drifts (its loss came 906–974 ms after frame 7's ask, the clients' at
  899–901), and in rounds 4 and 6 frame 8 was asked late enough to land on the old path's last packets: the wait moved
  to frame 40 (429 and 375 ms). Summed, the loss and the jump (*derived*, not a pre-registered measure): page 235–1004
  ms, native 166–250, reconnect 153–291, migrate 140–190; the clients shorter by 100 ms or more in 6, 6 and 7 of 8
  rounds.
* **Wi-Fi's return.** The page never re-dialled at the return (one re-dial a try, at the loss, 8 of 8): its session
  stayed on cellular, which the emulator keeps up. The clients followed the route to Wi-Fi about 4 s after the return;
  native and reconnect paid a new connection's first frame, 105–256 ms from its first byte in 12 of 16 (35–81 in the
  other four) against 26–49 for the next (on cellular after the loss frame 40 took 16–65 ms from its ask: why Wi-Fi's
  first frame is slower is **not explained**); migrate's first frame took 30–37 ms in 6 of 8, 127 and 227 in two. On a phone with mobile data not kept, cellular goes after Wi-Fi
  returns and the page would change network then too; that was not run.

## 7. The read rerun: one cut in every arm (pre-registered 2026-12-25, before its counted run)

*Why* (the review of 2026-12-25, `docs/queue/NATIVE-GAIN-ANDROID-REVIEW/findings.md` B1 at `50ec32014` on `claude/work-ledger`): the
cut was not the same act in every arm. The client stamped `switch` and ran `cmd wifi` itself on the device; the page's
driver stamped the page over DevTools and then ran `adb shell cmd wifi` from the runner. By its own stamps the page's
cut came 906–974 ms after its frame 7's ask, the clients' 899–901 ms (*measured*, `read.jsonl` `loss_after_ask`), and
the adb call's delay after the page's stamp is not in the rows. Both offsets lengthen the page's loss.

**Decides:** whether a gain of our own transport over the page is left at a Wi-Fi loss in a read once the cut is one
act on one clock, placed alike, which is the residual §Results' rows called about 0.1 s.

**Changed, nothing else:**

* **One cutter** (`lab/native-gain/cut.c`, built in the job with the NDK's clang): it stamps `CLOCK_MONOTONIC` and
  `CLOCK_REALTIME` just before and after `cmd wifi set-wifi-enabled ...` and appends both to a log on the device. The
  client runs it as its `--switch` command; the page's driver runs it by `adb shell` with a realtime target, and the
  cutter sleeps on the device until then, so the adb call's delay falls before the target, not after it.
* **On each arm's clock:** the client's stamps by its rows' `clock` row (`monotonic_ns`); the page's by its `clock`
  pairs (wall less page, their mean). The loss and the return are the cutter's before-stamps, not the driver's or the
  client's `switch` rows (`native_gain.py` `cuts_text`, `from_rust`, `from_page`).
* **Placed alike:** the loss at each arm's own frame 7's ask + 900 ms. The client's pace already asks frame 7 at
  7.00 s of its clock and cuts at 7.9 s (899–901 ms after it, above); the page publishes each ask
  (`globalThis.__wtpacsAsks`) and its driver aims the cutter at that ask + 900 ms. The return 12 s after the loss.
* **A new void:** a read whose loss is more than 50 ms from its frame 7's ask + 900 ms, or a cut that did not exit 0
  (`misplaced`). Tested, and every test mutated: 9 mutants, all caught.
* **Only the read cycle**, 8 rounds by 4 arms, seed `20261226`, interleaved as §3 (`--cycles read`). The fill's rows of
  run 51806019245 stand: its loss is not biased this way (the review: arrivals are continuous up to the cut).

§1's rule, §4's measures and §6's fixtures hold. PAGE-DIALS-AT-CHANGE's page is not done at this push, so there is no
fifth arm.

**The dry run** (run 51847198336 at `dd85ef535`, `ROUNDS: 1`, the tools' check, not counted; rows in
[`native-gain-android/dry-rerun-51847198336/`](native-gain-android/dry-rerun-51847198336/)): four tries, none void,
eight cuts, each exiting 0, `cmd wifi` 7–9 ms between the stamps. The page's loss was placed 900 ms after its frame 7's
ask and the clients' 910–911 ms (the cutter's exec under the client's `sh -c`): 10 ms against the clients, inside the
50 ms rule. The tools stand as pushed; the counted run is `ROUNDS: 8` at the next commit.

**Predictions** (*theory*): the page's cut moves 6–74 ms earlier after its ask, plus the adb delay it no longer
pays after its stamp; the clients' a few ms later (the cutter's exec). The page's loss in a read falls by about
that much, and every Rust arm against it is **a tie** in at least 6 of 8 rounds, the web view's kept dead session (1 of
8 reads in run 51806019245) the exception. Refuted by **native shorter** on any Rust arm: then a gain is left at the
same cut, and `seen` (the client's rtnetlink `change` against the web view's `change` to cellular, both from the same
stamp) says whether it is the kernel's word arriving first. That half is *theory* for an app in any case: an app's
client would hear `ConnectivityManager`, as the web view does, not rtnetlink.

## 8. The read rerun's results (2026-12-25, *measured*, behaviour; times only between arms on the same runner)

Run 51848643402 at `433f3b12b` (§7 pushed at `dd85ef535` before it, its dry run 51847198336 before that),
`ROUNDS: 8`, read cycle only, seed `20261226`: 32 tries, **none void**, 64 cuts each exiting 0. The page's loss was
placed 899–901 ms after its frame 7's ask, the clients' 909–911 ms (10 ms later, against the clients). Rows and the
reading: [`native-gain-android/counted-rerun-51848643402/`](native-gain-android/counted-rerun-51848643402/)
(`read.jsonl` is `native_gain.py read` of them; `cut.sha256` the cutter's build; in both runs' `emulator.log` the runner's home is written `~/`, the only edit, and the 15 MB logcat is left in the artifact). Fixtures as §6.

| moment | page | native | reconnect | migrate | verdict (§1), native / reconnect / migrate |
| --- | --- | --- | --- | --- | --- |
| loss, read | 180–340 ms | 131–235 | 128–207 | 102–149 | **tie** / not decided / not decided |
| jump | 25–103 ms | 26–130 | 41–106 | 11–18 | tie / tie / tie |
| back | −7–20 ms | 64–162 | 53–199 | 55–167 | tie / tie / tie |
| late | 0 | 0 | 0 | 0 | tie / tie / tie |

Paired differences in the read's loss (Rust less page, ms, rounds 0–7): native −68 −65 −25 −209 −40 −28 −108 −30
(median −52.5; 2 of 8 at 100 ms or more), reconnect −104 −154 −47 −212 −37 −11 −114 −8 (median −75.5; 4 of 8),
migrate −148 −178 −64 −191 −97 −88 −154 −61 (median −122.5; 4 of 8). None was longer than the page's.

* **No dead session kept** this time: in 8 of 8 reads the page dialled once, on cellular's arrival.
* **The networks seen, from one stamp.** The web view's `change` to cellular reached the page 285–330 ms after the cut
  (median 310.5); rtnetlink's route reached the clients 264–336 (medians: native 289.5, reconnect 295, migrate 279):
  15–31 ms earlier at the median, the ranges overlapping. The page's dial was ready 11–34 ms after its `change`; a
  Rust connection or move 1–4 ms after its.
* **migrate's lead** is at frame 8 and frame 40 alike (jump 11–18 ms against 25–130 for the new connections).
  *Theory*, not tested here: the moved connection keeps its congestion window, a new one starts its window again.
* **The return** is as §Results found: the page stayed on the emulator's cellular, which stays up (one dial a try,
  8 of 8); the "tie" there compares nothing with a move.

What run 51806019245's reading said that this one corrects:

| Retracted | What is true |
| --- | --- |
| the page's cut came where the clients' did (§4) | it came 6–74 ms later after its frame 7's ask, by its own stamp, and an adb call later still (§7) |
| "the kernel's word ~35 ms before the web view's" | 15–31 ms at the medians, from one stamp on the device, the ranges overlapping |
| "a 2 ms handshake against 15–20" | a Rust connection up 1–4 ms after its network, the page's dial 11–34 ms after its `change` |
| "about 0.1 s otherwise" | at the same cut: native about 0.05 s (a tie by §1), reconnect about 0.08 s and migrate about 0.12 s, each 100 ms or more shorter in 4 of 8 only (not decided) |

## Verdict, with its scope

Prediction §5 (*a tie at every moment*) is **refuted** at the loss in a fill (reconnect and migrate shorter) and at the
return (reconnect longer); the read's loss is not decided at this n, the jump and late frames tie. What our own
transport gains over today's page at a Wi-Fi loss on this emulator is two things of unequal size: **0.7 to 2.8 s when
the web view keeps a dead session** (3 of 16 losses), which the page can take back itself by dialling on a `change` that
reaches a network while its session is open; and, otherwise, at the read's loss with the cut made one act in every arm
(§7–§8, *corrected 2026-12-25*: this said "about 0.1 s otherwise (the kernel's word ~35 ms before the web view's, a 2 ms
handshake against 15–20)", read from a cut that came later in the page's arm), **about 0.05 s for the plain reconnect, a
tie, and 0.08–0.12 s for reconnect and migrate, not decided at n = 8** (each 100 ms shorter in 4 of 8 rounds). Of that,
the network seen first is 15–31 ms (medians), from rtnetlink, which an app's client would not hear: it would hear
`ConnectivityManager`, as the web view does (*theory*, not run), so that part may not be an app's. The rest is the
dial (1–4 ms against 11–34) and, for migrate, a connection that keeps its window (*theory*). At the return the page's lead is the
emulator's cellular staying up. Scope: one GitHub-hosted runner's Android 36 emulator, its own NAT for both networks,
WebView 162 from a snapshot, the switch client run as the shell user on the kernel's word, 593 KiB random frames, no
loss or shaping, `bbr-min-rtt-from-start` in no arm; order and behaviour, no time here is a phone's.

**Action** (*a problem found gets its action the same day*): the page's wait on a session the web view keeps is queued
as its fix, the page dialling at a `change` that reaches a network while its session is open, with its review. The
Wi-Fi return's slow first frame on a new connection is left to a phone run: the emulator's Wi-Fi alone shows it.

## For the owner, in plain words

We put today's page in an app's web view and our own Rust connection side by side on one Android emulator, cut Wi-Fi
under each while a reader stepped through a series or downloaded it whole, and timed how much longer the next picture
took. Most of the time the two are close. A first run said our Rust code was about a tenth of a second quicker; that
run cut Wi-Fi a few hundredths of a second later under the page than under the Rust code, which flattered the Rust
code. Rerun with the cut made the same way at the same moment in every case (*corrected 2026-12-25*), the plain Rust
reconnect is about five hundredths of a second quicker, which counts as a tie, and the two cleverer Rust ways about
eight and twelve hundredths, too close to call in eight tries. Part of that lead is Android telling our test program
about the new network a little sooner, by a channel a real app would not use, so an app may not keep it. A reader
would hardly notice any of it. But in 3 of 16 cuts
the web view did not notice the old connection had died, and the page sat waiting 1 to 3 seconds although it already
knew mobile data was up. That is a fault in our page, not a reason for an app: the page should reconnect as soon as it
sees a new network, and that fix is queued. When Wi-Fi came back, the page looked better only because the emulator
never turns mobile data off, as your phone does. So on Android, after that fix, our own transport would gain at most about a
tenth of a second at a network change on this evidence: the app would be built for the iPhone's sake and for choosing
the network, not for Android's wait. An emulator shows the order of events, not your phone's times.
