state: held
started: 2026-12-25 16:37 UTC
heartbeat: 2026-12-25 20:30 UTC
by: a local run session (the owner's phone)
outputs: this file; docs/phone-rows/raw/2026-12-25/phone-sitting-a/

Sitting A of `docs/queue/PHONE-PLAN-NATIVE/page.md`, in the order A1, A2 (without W3), A3, A4; A5 waits for SHELL-SERVER-AT-LAUNCH's
kit. Data only: nothing decided here, no other row's state changed. No host name, address or serial.

## Resume

2026-12-25 20:33 UTC: next visit is B1 + B2 + W3 on the server image of `f238db911` (named by the coordinator, its jobs still running; the owner's time is
asked by the coordinator). Read before it, nothing run: `lab/phone/viewer_cells.py` at `f238db911` names `com.android.chrome` (l. 39) and forwards
the plain DevTools socket, so on this phone it would drive the owner's everyday Chrome; `claude/phone-chrome-by-package-fix` `0863c6284` (reviewed, no
blocker) takes the browser by name and is not in `f238db911`. Open, asked of the coordinator: the driver's commit, the browser, B2's app kit.
2026-12-25 20:30 UTC: A3 done with the rebuilt kit (§A3, the second visit): sitting A is finished but for W3, which goes with B1's visit. The phone
is given back, its lab apps out and its settings restored; Chrome Beta stays on it.
2026-12-25 19:14 UTC: A4's rerun done (§A4, the rerun); the phone given back, its lab apps out and its settings restored. Left of sitting A: A3, from round 1,
when KEPT-RELAY-AT-LAUNCH's kit has passed its review (Chrome Beta stays on the phone for it); W3 at B1's visit.
2026-12-25 18:46 UTC: A5 done (§A5). A4's rerun running since 18:46. Left after it: A3, held for KEPT-RELAY-AT-LAUNCH's review; W3, with B1; the end.
2026-12-25 18:21 UTC: A4's rerun at equal starting temperature written (§A4, the rerun), not started; A5 goes first if its kit arrives before.
2026-12-25 18:19 UTC: A4's three loads done (§A4). Next: A5 with run 51802860263's kit (`4eab079c3`, `DROP=0` then `DROP=port`, no sudo), once
the owner has downloaded it. A3 waits for KEPT-RELAY-AT-LAUNCH and its review.
2026-12-25 17:31 UTC: A3 stopped with no result (§A3): it waits for a rebuilt kit and then starts again from round 1. A4's Chrome and web view
loads next, once the phone is at 35.0 °C or below. The adb wrapper (§A3) stays on for every load.
2026-12-25 17:06 UTC: A1 and A2 done, both probe apps uninstalled. A3's two UDP ports reach the laptop from the phone over Wi-Fi (3 of 3
datagrams each). Next: A3, which waits for a Chrome channel of its own on the phone.
2026-12-25 16:45 UTC: A1 done; A2's four loads done, its timed links running since 16:43 (about 25 min). Next: A3, which waits for a
Chrome channel of its own on the phone. The end must restore the phone's settings (`tools/end.sh`: stay-on, screen timeout, mobile
data back on) and uninstall the lab apps.

## The phone and the kit

Galaxy S23 (SM-S911B), Android 16, WebView 159.0.8154.107, on the laptop's USB and charging, home Wi-Fi, mobile data off. Set for the
sitting and read back: stay-on 7, the screen's timeout at its maximum.
Kit: run 51681425642's `phone-kit` (`50d3fc189`), every SHA-256 equal to the committed `SHA256SUMS`. Lab scripts and servers:
`claude/app-shell-phone-cell` `1a046b39a`, clean checkout. The laptop has no `openssl` or `node`: both run from the `node:22` image.

## A1. The viewer in the app shell

Protocol pushed before the run (`viewer-in-app-shell.md` §On a phone, last changed 2026-12-25 05:54 UTC). 16:38 to 16:40 UTC, 3 rounds,
9 visits, none missed, none void (each *first* and *return* visit has a relay session that carried frames: `sessions.txt`).
*Measured*, `verdict.py`, one phone, one web view, one series (`dbts_a1`, 56 frames, HTJ2K):

| pass | phone |
| --- | --- |
| first frame | 3 of 3 |
| fill, painted = decoded | 3 of 3: 56 of 56 exact; read-backs worst difference 0 |
| jump | 3 of 3 |
| scroll | 3 of 3 |
| second visit from the cache | 3 of 3: 56 read from the cache, none off the wire; read-backs worst difference 0 |
| back from the background, a frame asked | 3 of 3 |

Read-backs: 24 of 24 (6 check visits, 4 each) at worst difference 0, canvas 1080 × 1929, renderer Adreno 740. The page is cross-origin
isolated in this web view. *Limits:* this phone's density is 480 (3 device pixels a CSS pixel, a whole number), so a fractional ratio,
where the emulator gave 1, is still not tried on a phone's GPU; the frames crossed USB through the relay, so no time here is a network's.
One start before it stopped ahead of any visit (no `openssl` on the laptop); it recorded nothing.

## A2. The probe, repaired

APKs of run 51259735160, both SHA-256 as the run sheet gives them. **W3 not run:** it needs a page under a trusted name on the lab host,
which sitting A does not hold; it moves to B1's visit. So the rule "W1 and W3 failing makes the scheme or a message channel the
carrier" cannot be read whole here, and the carrier stays open.

*Measured*, one load each (`a2-app-shell-probe/`), all four ended `done`:

| check | load | outcome |
| --- | --- | --- |
| W1 | the three loads of the build that allows cleartext | opens; echo exact at 64 KiB, 256 KiB, 1 MiB and 4 MiB |
| W2 | the build with no cleartext config | opens; echo exact at the same sizes. Predicted refused below Android 17 (*theory*); on this Android 16 the platform reports cleartext to `127.0.0.1` permitted |
| I4 | the client's headers | not isolated |
| I1 | with `Document-Isolation-Policy` | isolated |
| I3 | the same, empty allowlist | not isolated |

The first try of W2's load tapped nothing (the other app was still in front) and wrote no row; run once more with both apps stopped.

**The timed links** (W1t, S1t, M1t), 16:43 to 17:02 UTC, one run as written: 5 rounds, 200 paced frames of 262 144 B and 5 fills of 34 078 720 B a
link, the page isolated, no red line. *Measured*, this phone on the charger; bands and rule of `LOCAL-LINK-PROBE.md` §Protocol restated,
applied by `tools/links_read.py` (`links-read.txt`):

| link | frame, median (p90) ms | band | fill, median (p90) ms | band |
| --- | --- | --- | --- | --- |
| WebSocket | 9.56 (11.11) | refuted: over 6.54 | 95.5 (102.7) | inside 27.3–224.1 |
| scheme | 10.98 (11.93) | refuted: over 2.78 | 299.5 (334.2) | inside 38.5–360.8 |
| reply proxy, idle | 3.29 (3.59) | refuted: over 0.87 | 62.0 (69.0) | inside 10.3–113.7 |
| reply proxy, busy | 13.83 (14.45) | refuted: over 10.87 | 1337.9 (1340.6) | none |
| message port | 3.49 (3.89) | none | 57.5 (66.8) | none |
| shared buffer | 1.29 (1.41) | none | 30.5 (34.0) | none |

"Refuted" is the study's predicted time for one paced frame, not the link. The five links also timed on 2026-12-22 give the same
medians within 6 % but the shared buffer's fill (27.8 ms then); the WebSocket's are the first on a phone.

## A3. The page's memory and processor inside an app: a first try stopped, then the run

Started 17:27 UTC on `dbts_a1`, stopped in round 2. **No ratio, nothing counted; no kill was seen.** The kit's two page-kept APKs dial
`ws://10.0.2.2:47100/` (`lab/viewer-shell/android` `Carrier.kt` l. 131, compiled in), the emulator's alias for its host, so on a phone
the app never reaches the relay: "failed to connect to /10.0.2.2 (port 47100)", no session at the relay. Round 1's page-kept visit is
void (no frame); its Chrome Beta and Compose visits were exact, 56 of 56, and are not counted. `client-cost-emulated.md` §On a phone
item 3 says these frames cross `adb reverse` "as on the emulator"; the emulator used the alias, so its dry run could not show this. The
rebuild is another row's; A3 then starts from round 1 with its three arms.

**The browser arm runs in Chrome Beta** (`CHROME=com.chrome.beta`), the owner's own Chrome left alone. Both run at once: the first started
holds the DevTools socket `chrome_devtools_remote`, the other's name ends in its pid, and `run.sh` and `bench.sh` forward the plain name,
which was the owner's. This sitting puts a wrapper in front of `adb` (`tools/adb-guard.sh`): it refuses every command that names
`com.android.chrome` and takes a DevTools socket only when it answers as `com.chrome.beta`. PHONE-CHROME-BY-PACKAGE is the lab's own fix.

### A3, the second visit: the run with the rebuilt kit

Kit: run 51823578306's `phone-kit`, every SHA-256 equal to the committed `SHA256SUMS`; lab scripts `claude/app-shell-phone-cell` `273c00677`;
servers as before (`63d2333c8`, `91cd4ac4e`). 20:14 to 20:29 UTC, from round 1, three arms a round in the seeded order, Chrome Beta
161.0.8219.7 as the browser behind the wrapper. *Measured*, `costs.py`, one phone. **30 of 30 visits exact, none void, no kill of any arm.**
All 10 page-kept visits reached their relay (each checked: `relay-sessions.txt`, 114 sessions a visit on `dbts_a1`, 26 on `dbts_b_max`).

`dbts_a1` (56 frames, every arm holds all 56), 7 rounds. PSS in MiB and processor in ticks of 10 ms, medians (range):

| arm | PSS at peak | PSS after | processor |
| --- | --- | --- | --- |
| the page kept | 697 (678–720) | 633 (627–652) | 765 (755–805) |
| Compose | 570 (563–580) | 563 (558–576) | 426 (409–441) |
| Chrome Beta | 779 (758–829) | 723 (699–766) | 895 (845–908) |

| ratio, by round | PSS at peak | PSS after | processor |
| --- | --- | --- | --- |
| the page kept ÷ Compose | **1.21** (1.19–1.27) | 1.12 (1.10–1.17) | 1.82 (1.75–1.87) |
| Chrome Beta ÷ Compose | 1.37 (1.35–1.44) | 1.27 (1.25–1.37) | 2.10 (1.96–2.20) |

The table's row this falls in (`client-cost-emulated.md` §On a phone): no kill, 2.05 or under. P4 held. P5: 1.21 is under the emulator's
recomputed memory median (1.90); the processor's 1.82 is above the emulator's median (1.73) and under its worst round (3.56), P5's refuting bound.

`dbts_b_max` (53 frames), 3 rounds: no kill, so by the table it decides nothing. **Not a cost compared**: the page and Chrome hold their
window, 9 frames; Compose holds all 53. PSS at peak: the page kept 851 (850–872), Compose 1896 (1895–1901), Chrome Beta 1205 (1182–1255).

Read these beside the numbers:

* **Added 2026-12-26, the app-routes session: not the cost of our transport inside an app.** The page-kept app held no QUIC client: its frames came by WebSocket
  from a relay on the laptop, over USB, while Compose and Chrome ran their own QUIC on the phone, over Wi-Fi (`Carrier.kt` at `63d2333c8`). PAGE-WHOLE-PHONE-KIT replaces it.
* **Android's "App Compatibility" notice covered the Compose app** in all 10 of its visits (a debuggable app whose arm64 libraries are not
  aligned to 16 KB pages); the other two arms had none. So its screenshot check differs in every visit (the emulator's did not); that check is
  not part of the pass, and what the app painted is exact in 10 of 10. Whether the notice moves Compose's memory or processor was not measured.
* **Graphics memory is in this phone's reading.** `GL mtrack` for the whole phone at each visit's end on `dbts_a1`: 346–349 MiB with Compose, 222–241
  with the page kept (`graphics-memory-whole-phone.csv`). The emulator painted in software. That this is why the ratio is lower than the
  emulator's is a reading, not measured: no per-process split was kept.
* A sample every 2 s or so and visits of 3 to 9 s plus 15 s: a shorter peak between two samples is not seen.
* The battery went from 32.5 to 39.6 °C over the run; the arms were interleaved.
* The system's log over the 30 visits: 137 of Chrome Beta's spare renderers let go (`isolated not needed`, outside the kill rule), about 15 empty
  background processes of other apps trimmed, no low-memory kill (`killinfo`) of anything. The raw lines name other apps and stay off the repo.

Rows: `docs/phone-rows/raw/2026-12-25/phone-sitting-a/a3-client-cost/`; the settings of this visit in `second-visit/`.

## A4. The decoders' bench in Chrome and in the web view

*Written before its first load.* Protocol: `docs/native/evidence/decoders-in-app-shell.md` at `1a046b39a`, as written, order Chrome, web
view, Chrome, `REPS=3`, the bench tree made at `c73669770` from the kit's `dbts_b1` and `dbts_b1-q8-g8`. **The Chrome loads are Chrome
Beta 161.0.8219.7; the web view is 159.0.8154.107.** So a tie answers the cell; a gap is "Chrome Beta 161 against this web view 159", not
"Chrome against the web view", and is not attributed to the shell. Chrome Beta is not cleared; it opened once before with no tab of the owner's.

**Undecided** by the page's written rule, which holds (the coordinating session): the reader's *gap* does not count. These three loads
are not pooled with the rerun's.

**Run**, 17:36 to 17:42 UTC, on the charger, all three loads valid: each page in front for its whole load (the phone's own events), isolated,
34 rows, no failure, 1000 of 1000 HTJ2K frames exact (the view has no digest). *Measured*, effective ms a frame by decoder count:

| load | codec | 1 | 2 | 3 | 4 | saturation | battery, start to end |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1, Chrome Beta | HTJ2K | 68.2 | 31.4 | 25.0 | 20.2 | none to 4 | 34.9 to 38.1 °C |
| | view (WebCodecs) | 86.7 | 48.9 | 38.5 | 42.0 | 3 | |
| 2, web view | HTJ2K | 59.5 | 37.2 | 28.6 | 24.9 | none to 4 | 38.1 to 38.3 °C |
| | view | 145.8 | 62.7 | 48.1 | 56.7 | 3 | |
| 3, Chrome Beta | HTJ2K | 96.0 | 49.5 | 33.2 | 28.9 | none to 4 | 38.3 °C at its start |
| | view | 123.8 | 62.8 | 50.7 | 58.0 | 3 | |

`bench_read.py` prints **gap** (`read.txt`): the web view over the mean of the two Chrome loads is 0.72, 0.92, 0.98, 1.01 for HTJ2K and 1.39, 1.12,
1.08, 1.14 for the view, at 1 to 4 decoders. Three things beside it, before anyone reads that word:

* **The two Chrome loads drift far beyond the 10 % band**: load 3 over load 1 is 1.33 to 1.58 for HTJ2K and 1.28 to 1.43 for the view, as
  large as the largest difference the web view shows from their mean (1.39, and 0.72 the other way). Load 1 started 3.2 °C cooler, and its own drift arms read thermal (1.25 to 1.55); loads 2 and 3
  read no more than 1.13. So the mean is of two unlike loads.
* **Reader and page differ.** The page's *gap* is "more than 10 % slower at its saturation count, or saturating at another count": the view saturates
  at 3 in every load and is 1.08 there, and HTJ2K has no saturation count up to 4 in any. The reader calls a gap at any count, faster or slower.
  By the page's words this is neither its tie (four of eight ratios are outside 10 %) nor its gap. Which holds is not this session's.
* The version: whatever is read is Chrome Beta 161 against this web view 159 (above).

For R135 (cell 1's reading, in Chrome): HTJ2K's effective time still falls from 3 to 4 decoders in all three loads, by 19 %, 13 % and 13 %; the bench
tries no more than 4.

**Load 3's result was read late.** The page ended at 17:42:27 UTC, but `bench.py` did not get the result over DevTools, and the phone left USB at 18:18.
Read at 18:19 from the same tab, not reloaded (its nonce `load-3-1798220407`), so its battery at the end is missing. Cause not found; no one watched
the 36 minutes in between.

### A4, the rerun at equal starting temperature

*Written 18:21 UTC, before its first load, as the coordinating session asked it.* **What is amended: the unit**, from the web view against the mean of the
Chrome loads beside it to pairs of loads started at the same temperature. Everything else of the protocol, the bench tree, the page, `REPS=3`, the
adb wrapper and Chrome Beta 161.0.8219.7 against the web view 159.0.8154.107 is as above, and so is what a gap can name.

1. Six loads: Chrome, web view, web view, Chrome, Chrome, web view. Pairs, web view over Chrome: loads 2/1, 3/4, 6/5.
2. A load starts with the battery at 35.0 °C or below, and a pair's second within 0.5 °C of its first. Past 20 minutes of waiting the run stops, and
   one higher start temperature is taken for all six, said here. Screen on, on the charger, Wi-Fi on throughout; the phone waits on its home screen.
3. Per codec, at each decoder count the median of the three paired ratios. **Tie**: within 10 % at every count. **Gap**: more than 10 % slower at the
   count where Chrome saturates, or at 4 where it does not saturate ("no saturation up to 4"). **Undecided**: anything else. Each load's saturation
   count is reported; if the three Chrome loads do not share one, that is said and no word is given for the codec.
4. A result that does not come over DevTools within 4 minutes is read from its tab, not reloaded, and noted; if it cannot be read, its pair is void
   and run once more.

Tools: `tools/a4r.sh` (the runner), `tools/pairs_read.py` (the rule; checked on made loads: equal reads tie, 20 % slower everywhere reads gap, 20 % slower
at one decoder only reads undecided).

**Results**, 18:46 to 19:14 UTC, six loads, all valid at the first try: starts at 34.7, 35.0, 34.9, 34.9, 34.9 and 35.0 °C (each pair within 0.3 °C),
ends at 37.5 to 38.1 °C, isolated, 1000 of 1000 HTJ2K frames exact in each, nothing else in front. *Measured*, `a4-rerun/pairs-read.txt`, web view 159 over
Chrome Beta 161, the three pairs and their median:

| codec | 1 decoder | 2 | 3 | 4 | Chrome saturates at |
| --- | --- | --- | --- | --- | --- |
| HTJ2K | 0.74, 0.79, 0.71: **0.74** | 0.93, 0.93, 0.94: **0.93** | 0.93, 0.96, 1.02: **0.96** | 0.94, 1.00, 0.96: **0.96** | no saturation up to 4 |
| view | 1.26, 1.21, 1.14: **1.21** | 1.03, 0.98, 1.14: **1.03** | 0.91, 1.01, 1.02: **1.01** | 1.07, 1.06, 1.08: **1.07** | 3, in all three; the web view too |

**By the rule: undecided, both codecs.** Neither ties, because one decoder is outside 10 % (HTJ2K faster in the web view, the view slower); neither is a
gap, being 0.96 at 4 and 1.01 at 3 where the gap is read. At 2, 3 and 4 decoders every median is within 10 %. The one-decoder difference has the same
sign in all three pairs of each codec; this run does not say whether the version (161 against 159) or the web view makes it.
For R135, HTJ2K's effective time falls from 3 to 4 decoders in all six loads, by 10 to 18 %; the bench tries no more than 4.

## A5. The page's WebSocket inside the app when UDP gets no answer

Protocol: `viewer-in-app-shell.md` §The fallback form at `4eab079c3`, as written, pushed before the run. Kit: run 51802860263, its archive's SHA-256
`484ee99e…6f235a`, the review's, all 14 sums hold. 18:41 to 18:46 UTC, `dbts_a1`, first visits, the server on the laptop over home Wi-Fi, no firewall
rule: `DROP=0`, then `DROP=port`, where the page's WebTransport address is a bound UDP port that never answers. *Measured*, one phone, WebView
159.0.8154.107:

| arm | visits exact | over | QUIC sessions at the server | read-backs, worst |
| --- | --- | --- | --- | --- |
| UDP answered | 5 of 5, 56 of 56 frames each | WebTransport, 5 of 5 | 5 | 0 in 20 of 20 |
| UDP silent | 5 of 5, 56 of 56 frames each | the WebSocket, 5 of 5 | 0: not void | 0 in 20 of 20 |

So the plan's first outcome: every visit opened the page's WebSocket and ended exact. Each silent visit's first `wss:` handshake was refused for the
lab's own certificate and accepted by the shell, as on the emulator.
Seen beside it, not a pre-registered reading, the arms not interleaved: the first picture came at 4.4 s in all five silent visits (4366 to 4449 ms)
against 0.33 to 0.54 s with UDP answered, the page waiting on WebTransport before it dials the WebSocket.
*Limits:* a silent port on the laptop, not a network that drops UDP on its way; one series, one Wi-Fi network.
A first start installed nothing (the earlier kit's shell has another signing key) and made no visit; that shell was removed and the cell started again.
