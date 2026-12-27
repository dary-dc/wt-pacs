# The page kept over our transport inside the app: what does it cost a phone beside what we ship?

*Protocol pushed 2026-12-26 by one session, before the emulator's dry run and before any phone run. Labels as in
`CLAUDE.md`: **source**, **theory**, **derived**, **measured**. An emulator shows behaviour and order; no time or memory
from one is quoted as a phone's.*

## Why this is asked again

The earlier cost comparison ([`client-cost-emulated.md`](client-cost-emulated.md), the phone sitting's arms) ran its
"page kept" arm through `lab/viewer-shell` with the relay **on the laptop**, reached through `adb reverse`
(`lab/app-client-cost/run.sh`, `adb reverse "tcp:$RELAY_PORT"`): the phone carried no QUIC client of ours, and that arm's
frames came over USB while the others' came over Wi-Fi. Its ratios are not route A's cost. The app of
[`page-whole-android.md`](page-whole-android.md) holds our Rust QUIC (`lab/loopback-relay` as a library) in its own
process; this page measures that app.

## The decision

| on the phone, `dbts_a1`, median of the counted rounds | leads to |
| --- | --- |
| a kill of arm (a) in any visit (the kill rule of `client-cost-emulated.md` §On a phone, `costs.py` `kills`) | **refutes** route A on Android |
| no kill; (a) ÷ (d) PSS at peak above **2.5 ×** | **refutes** route A on Android: the bound `client-cost-emulated.md` §On a phone keeps |
| no kill; (a) ÷ (c) PSS at peak or processor above **1.5 ×** | **refutes** route A on Android: the app costs half again what the browser we ship costs (P1's "heavy" margin there) |
| none of these | route A stands on this phone's cost; (a) ÷ (c) and (a) ÷ (d) replace the emulator's ratios in the app's pages |

(a) ÷ (b) decides nothing alone: it is the price of our transport against the web view's own, reported with its theory
below. A visit that is not exact by digest, or cannot prove its arm (§Every visit proves its arm), is **void**:
reported, not counted. A killed visit is never void.

## The arms

One laptop runs **one** `series-server --raw-quic --websocket --allow-origin http://<ADDR>:8765` on one port with one
certificate; every arm reaches it at `<ADDR>`, the laptop's address on the phone's Wi-Fi (on the emulator, `10.0.2.2`).
Nothing goes through `adb reverse`; no relay runs on the laptop.

| arm | what runs on the phone | the frames' way |
| --- | --- | --- |
| **(a)** route A | `lab/page-whole/android`: the page whole in a WebView, its transport file naming the relay inside the app (`Relay.start`, the app's own process, arm64) | raw QUIC (`wt-pacs/1` ALPN) from the app's process, then a loopback WebSocket to the page |
| **(b)** the same shell, the page's own transport | the same APK, started with `--es transport page`: no relay; the transport file as served | the web view's own WebTransport (`h3`), the transport file's `client` set to `ts`; no WebSocket to fall to (*added before the dry run*: the lab's certificate has no pin a WebSocket could use) |
| **(c)** the control, what we ship | the product's viewer in a Chrome channel used for nothing else (`CHROME=`), page and frames from the laptop | Chrome's WebTransport (`h3`) |
| **(d)** the floor | `lab/compose-app`'s Compose trial (not a whole viewer: no tools, no study list) | raw QUIC from its own process |

## Every visit proves its arm

Read per visit by `lab/page-whole/cost/visits.py` from files the kit keeps; a visit failing any line is void, the line named.

1. **The server saw the arm.** The server's log names each session it opens with its peer and ALPN (`session opened`,
   added for this row; `WebSocket session opened` for the fallback). In the visit's window: (a) and (d) at least one
   `wt-pacs/1` session and no `h3`; (b) and (c) at least one `h3` session and no `wt-pacs/1`. A WebSocket session
   in (b) or (c) is reported as the page's fallback and voids the visit (it is not the arm).
2. **From the phone, over Wi-Fi.** On a phone, every session's peer is the phone's own Wi-Fi address (`ip -4 addr show
   wlan0`, read at the visit). The phone's receive bytes over the visit (`/proc/net/dev`): on the Wi-Fi interface at least
   the series' bytes, and on every other interface but `lo` under 5 % of them. *Emulator limit:* its network reaches the
   laptop through the emulator's NAT, so the peer is the laptop's own `127.0.0.1` for every arm; line 2's peer test is
   reported, not applied, there.
3. **Nothing on the laptop carries it.** `adb reverse --list` empty and no `loopback-relay` process on the laptop, before
   and after the visit.
4. **Where the QUIC client runs.** (a): the app's process holds the relay's TCP listener (its port, read from
   `/proc/net/tcp` by the app's uid, beside the page server's 47200) and the app's relay log names a session opened in
   the visit, as many as the server's `wt-pacs/1` sessions; (b): no such listener and no relay log. The UDP sockets
   each process holds are read too (`/proc/<pid>/fd` by `run-as`, matched to `/proc/net/udp{,6}`) and reported:
   *theory*, not a line of the proof, since the web view's network stack runs in the app's process in (b) as well —
   "WebView runs other services (ex. GPU service, Network Service) in-process on all OS versions" (*source*: Chromium,
   `android_webview/docs/architecture.md`, read at HEAD 2026-12-26). So a UDP socket in the app's process is expected in
   both (a) and (b); what tells them apart is lines 1 and 4.

**Mutants of the proof** (each must void every visit it touches, `run.sh`'s `MUTANT=`): **relay-on-host**, arm (a)'s
app started with `ws_url` naming a `loopback-relay` CLI on the laptop through `adb reverse` (until 2026-12-26 its APK was
rebuilt with that address; the proof's lines are unchanged) (lines 1, 3, 4
fail: the server's native session comes from the laptop's relay, the app's own relay opens none); **other-network**, Wi-Fi
switched off for the arm's visit so its frames come over the phone's (or the emulator's) radio (line 2 fails; on the
emulator its bytes test, the only part applied there).

## What is read

As `client-cost-emulated.md` §What is read, unchanged (`lab/app-client-cost/sample.py`, `costs.py`'s `arms_own`, `cost`,
`kills`, `exact_page`): PSS of every process of the arm summed, at peak and after a 15 s linger; processor ticks by
process; exact by digest (the page's check, `?check=1&deadline=300`; Compose's `verdict.mjs`). Added: the first picture
(the page's `__viewerResult`'s first-paint time; Compose's own), and the proof's files. Process prefixes: (a) and (b)
the app's package and the web view's; (c) the Chrome channel's package; (d) Compose's.

## Theory, before any run

*Derived from the earlier emulator shares (K: the web view's renderer 78 %, the app's own process 18 %) and the code at
`40e64284f`; these are predictions, refuted as written.*

* **(a) over (b), memory.** The page and its renderer are the same; (a) adds the relay to the app's process: a Tokio
  runtime, quinn and rustls, each frame read whole (`read_envelope`) and copied into 64 KiB messages (`media`), queued
  to the page up to 64 deep (`mpsc::channel(64)`), behind quinn's receive windows (`client/native` `Windows`: 6 MiB a
  stream, 15 MiB the connection). On a link slower than the page reads the queue stays near empty: one frame in flight
  twice, about 2.5 MB for `dbts_a1`'s 1.2 MB frames, plus the runtime. (b) carries QUIC in the web view's network stack
  in the same process. **Predicted:** (a) − (b) at peak under **20 MB**; refuted above it. The worst case if the page
  stops reading is near 15 MiB + 64 frames ≈ 92 MB, which only a loopback faster than the page could fill.
* **(a) over (b), processor.** Each byte is decrypted once in both; (a) adds one loopback write and read and the
  WebSocket's framing. Decode and paint dominate the visit. **Predicted:** (a) ÷ (b) processor **1.00–1.25 ×**.
* **(a) over (c).** Chrome adds its own browser and GPU processes (B's shares: Chrome's process 18 %, GPU 7 %); the
  web view runs GPU work in the app's process. (a) adds the relay. **Predicted:** (a) ÷ (c) **0.9–1.2 ×** on PSS at peak
  and processor; past 1.5 × refutes route A (§The decision).
* **(a) over (d).** The emulator's recomputed 1.90 × (worst round 2.05) plus the relay's few MB on a 300 MB-class sum.
  **Predicted:** on the phone at most **2.05 ×**; above 2.5 × refutes.
* **(b) on this web view.** WebTransport in an Android WebView has not run here (`features-by-route.md` n12, "not run in
  a WebView"). If it does not open, (b)'s every visit is void by line 1, and that is reported as the finding.
* **First picture.** Not bounded; (a) pays the relay's dial behind the page's (loopback, then QUIC to the server); (b)
  and (c) dial once.

## The one command

```bash
PAGE_APK=kit/page-whole.apk lab/page-whole/cost/run.sh kit/dbts_a1.sbnd kit/dbts_a1.metadata.json kit/compose.apk   # ADDR=, CHROME=, ROUNDS=
```

`kit/` is the artifact `page-whole-phone-apks` of workflow `page-whole-phone-prebuilt` (check it with
`sha256sum -c SHA256SUMS`; `COMMIT` names the tree it was built from): the page's APK and Compose's, each for arm64-v8a
and x86_64, the series, and `libs.txt` (the relay's libraries linked for 16 KB pages, each checked by `readelf`). With
`PAGE_APK=` the laptop needs adb, the server built, and node; no Gradle, Android SDK or NDK. The app is told the
server's address and certificate hash at each start (`wt_url`, `cert_sha256`), not at its build, so one APK serves any
run; `run.sh` refuses an APK built for another series' metadata. Without `PAGE_APK=` it builds the APK itself
(`build.sh`: `GRADLE=`, `NDK=`).

On a phone: `ADDR` the laptop's Wi-Fi address, `CHROME` an installed Chrome channel used for nothing else, 7 rounds. It
starts the one server, runs the four arms in a seeded order a round, and writes `OUT/rows.jsonl` and `OUT/verdict.json`. Its minutes and
bytes are measured in the dry run below; *theory:* a visit moves `dbts_a1`'s 68 MB once, so 7 rounds × 4 arms move about
1.9 GB over the laptop's Wi-Fi.

**A leftover dialog closed before each visit** (added 2026-12-27, before any counted phone visit). On a phone Android shows "Android App
Compatibility" over Compose's trial, whose arm64 libraries are not aligned to 16 KB pages (`libcompose_app_core.so`, `libdecode.so`,
`libandroidx.graphics.path.so`, `libjnidispatch.so`; it names none of the page's APK). The dialog is the system's, so it outlives `force-stop`: in
the uncounted first pass on the S23 it lay over arm (a)'s visit, the one after Compose's. In the seeded orders (a) follows (d) in four rounds of
seven, (b) in one, (c) in two, each the first visit of the next round (*corrected* 2026-12-27, after the run; *was* "(c) in none"), so it would have
fallen unevenly. `run.sh` now looks for that window before each visit, presses Back only while it is
there, and writes `dialog.txt`. Over Compose's own visits it stays, as its build makes it; its cost there is not measured.

## Fixtures and limits

`dbts_a1` (56 HTJ2K frames, about 1.21 MB each, `resources-by-route.md`). One series, one view, cold visits. The dry run:
one API 36 x86_64 emulator on GitHub's `ubuntu-24.04`, software paint, its emulated Wi-Fi and radio behind one NAT:
behaviour and the proof only, no phone's number. No phone is run by this page's row.

## Results

### The emulator's dry run (measured, 2026-12-26)

*Behaviour and the proof only; ratios between arms interleaved on one runner, no phone's number.* Fixtures: `dbts_a1`
(56 HTJ2K frames, 67 815 143 B as stored); one API 36 x86_64 Google APIs image, its WebView and Chrome both
133.0.6943.137, SwiftShader; one `ubuntu-24.04` runner; two rounds in seeded orders. Raw rows:
[`page-whole-phone-cost/`](page-whole-phone-cost/) (each run's `rows.jsonl`, `verdict.json`, the server's session lines,
each visit's proof files and samples; the relay's own session lines only).

| run, commit | what it showed | why, and what changed |
| --- | --- | --- |
| 51965837113, `f3e68e94a`; 51966873180, `d206b24b6` | nothing ran | Compose's core without its Android target; then the kit's scripts not executable |
| 51969303718, `667c7d2bd` | all 8 visits exact and carried as their arm, **all void** | the kit's own three defects: the server logs to stdout, which the proof did not read; (b)'s `relay.log` holds the web view's own stderr (its GPU lines), read as a relay; Compose's visit file not where `verdict.mjs` reads it. Fixed in `80228d518`, nothing else changed |
| **51972366658, `80228d518`** | **8 of 8 counted**; both mutants **void** | below |

**Every visit proved its arm** (run 51972366658): (a) a `wt-pacs/1` session at the server, one carried by the app's own
relay, its listener beside 47200, the app's process holding one **unconnected** UDP socket (quinn's endpoint); (b) an
`h3` session, no relay listener, the app's process holding one UDP socket **connected to the server** (`10.0.2.2:4433`):
the web view's QUIC, in the app's process, as the source in §Every visit proves its arm says. So "a UDP socket in (a)
and none in (b)" is **refuted** as a test: both hold one, and only their remotes, the server's ALPN and the relay tell
them apart. The page's own status named `client ws` in (a), `client ts` in (b) and (c). No adb reverse, no relay on the
laptop; on the emulator every peer is `127.0.0.1` (its NAT), so line 2's peer test was reported, not applied.

**The mutants.** *relay-on-host*: void by lines 2 (0 B over Wi-Fi: the frames came over USB), 3 (adb reverse, a relay
on the laptop) and 4 (the app's relay carried 0 sessions, the server saw 1). Line 1 alone did **not** catch it: the
laptop's relay speaks `wt-pacs/1` too. *other-network* (Chrome with Wi-Fi off): void by line 2, 0 B over `wlan0` and
82 MB over `eth0`, the emulator's radio.

**Bytes received per byte needed** (*measured*, `/proc/net/dev`, over the series' 67 815 143 B, two rounds):

| arm | over Wi-Fi | over loopback |
| --- | --- | --- |
| (a) route A | 1.07 ×, 1.12 × | 1.04 ×, 1.03 ×: every frame crosses the device twice, once from the server, once from the relay to the page |
| (b) the page's own WebTransport | 1.05 ×, 1.07 × | 0.02 × |
| (c) Chrome | 1.33 ×, 1.30 × | — (the page's own files come over Wi-Fi in this arm; not split out here) |
| (d) Compose | 1.43 ×, 1.39 × | — (not read here: Compose is a trial, not shipped) |

**Cost, each arm over another, median and range of 2 rounds** (*measured*, this runner only):

| | PSS at peak | PSS after | processor | theory said |
| --- | --- | --- | --- | --- |
| (a) ÷ (b) | 1.015 × (1.012–1.018): +6.8 and +10.2 MB | 1.028 × | 0.978 × (0.954–1.003) | under +20 MB: **holds**; processor 1.00–1.25 ×: **under it** on this runner, the relay's hop not seen against software paint |
| (a) ÷ (c) | 0.939 × (0.925–0.953) | 0.912 × | 0.953 × | 0.9–1.2 ×: **holds** |
| (a) ÷ (d) | 1.790 × (1.788–1.791) | 1.471 × | 1.546 × | at most 2.05 ×: **holds** |
| (b) ÷ (c) | 0.925 × | 0.888 × | 0.974 × | |

The decision table on these rows reads "stands", **which decides nothing**: they are an emulator's (§Fixtures and limits).

**First picture** (*measured*, the page's own status, from its load to frame 1 painted): (a) 2422 and 2816 ms; (b) 1651
and 1801 ms; (c) 1749 and 1538 ms. (a) is about 0.8 to 1.0 s behind (b) in both rounds, while the server saw both
arms' sessions open at about the same time from the launch (4.3 s; 4.3 and 4.6 s). The relay's log puts the server's
frame 0 0.15 to 0.28 s after the page's session opened. *Not explained here*; a row to find its cause is queued
in the work ledger, since a reader would wait it.

**The kit's one command, its minutes and bytes** (*measured* on the emulator): 8 minutes from the kit's start to its verdict,
its own builds included (the relay for two ABIs and the APK, Rust's cache warm from the job's server build); a visit is
11 to 17 s, about 33 s with the 15 s linger and the stops. Each
visit moved 1.05 to 1.43 × the series over the device's Wi-Fi. *Derived* for the phone's sitting, 7 rounds: 28 visits
≈ 16 minutes, about 20 with the builds, and ≈ 2.3 GB over the laptop's Wi-Fi (1.2 × 67.8 MB × 28), plus the two APKs (9.7 MB, 22.2 MB) once.
**Libraries:** `libloopback_relay.so` 3 565 080 B for arm64-v8a and 3 721 880 B for x86_64, every `LOAD` segment
aligned to 0x4000 (`libs.txt`).

### The kit from CI's APKs (measured, 2026-12-26)

*Behaviour only*, the same fixtures and runner as above. Workflow `page-whole-phone-prebuilt`, run **51986699115** at
`0d1ee9877`: it built the page's APK and Compose's once, each for arm64-v8a and x86_64, uploaded them as the artifact
**`page-whole-phone-apks`** (90.6 MB zipped, with `dbts_a1`, `COMMIT`, `libs.txt` and `SHA256SUMS`), then ran the dry
run and both mutants from those files through `PAGE_APK=` with `GRADLE` and `NDK` unset, so a build would have failed.
Raw rows: [`page-whole-phone-cost/run-51986699115/`](page-whole-phone-cost/run-51986699115/).

| file | SHA-256 | bytes |
|---|---|---|
| `page-whole.apk` | `5a4e06c8be300dadfcaff2043a70ffbd4cece9101ef35cc204c9f64dc04f6470` | 9 663 585 |
| `compose.apk` | `6a127363edb2589d03fc4b4cbfdb708d373c32594c0fbfadd21ad09c17c5f688` | 34 115 492 |
| `dbts_a1.sbnd` | `7ef50903a859f644664f1a189c9eb538e7fe6bf60ff3781b61dbe938b2f1ac58` | 67 815 143 |
| `dbts_a1.metadata.json` | `18678d675d43c70c09621fbca21782cd4b206504f05aeb6fea358ed42e501cca` | |

**8 of 8 visits counted**, every visit proving its arm; **both mutants void**: relay-on-host, now started with
`ws_url` rather than rebuilt, by lines 2, 3 and 4 as before (64 B over Wi-Fi, `adb reverse` and a laptop relay before and
after, the app's relay carrying 0 sessions to the server's 1); other-network by line 2 (0 B over Wi-Fi, 81.7 MB over
`eth0`). The kit's run took 5 minutes from its start to its verdict with no build in it (8 with its builds above).
Compose's APK now carries `libcompose_app_core.so` and `libdecode.so` for arm64-v8a (8 895 656 B, 2 962 512 B) beside
x86_64's; on arm64 only `unzip -l` saw them, no arm64 device ran them.

## Verdict, with its scope

**The kit does what the brief asks on the emulator**: one command, four arms on one server and one network, every visit
proving its arm or void, and both mutants void. Its first counted run on a phone is the S23's (no phone is run by this
row). Two claims of the brief are corrected: the web view's own WebTransport also holds a UDP socket in the app's
process, so the proof tells (a) from (b) by the server's ALPN and the app's relay; and the relay-on-host mutant is caught
by lines 2 to 4, not by the server's ALPN. **The kit runs from CI's APKs** (run 51986699115): the laptop needs adb, the
server and node, no Android build tool; the app learns the server at each start. *Scope:* one emulator, software paint,
two rounds; the arm64-v8a libraries of both APKs are built and listed, not yet run on any arm64 device.

## In plain words, for the owner

The last cost comparison let a laptop do the app's network work, so it never measured what our network code costs inside
the phone. This kit fixes that: it runs our app with the network code inside it, the same app using the web view's own
network code, the browser viewer we ship, and the small native trial, all against one server over one Wi-Fi, and throws
out any visit that cannot show it really ran the way it says. On the emulator every visit passed that check and both
deliberate cheats were caught. The emulator's numbers say our in-app network code costs about the same as the web view's
own and a little less than Chrome, but an emulator's numbers decide nothing: the phone's run does. One thing to look at:
the first picture came about a second later with our in-app network code; a row is queued to find out why.

The laptop at the phone no longer builds anything for Android: GitHub builds both apps once, for the phone's chip and
the emulator's, and keeps them with their fingerprints. The laptop downloads that bundle, checks the fingerprints, and
runs one command; the app is told which server to use when it starts, so the same download works on any laptop and
network. The emulator ran the whole kit from that download and got the same answers as before.
