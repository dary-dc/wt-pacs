# Sitting 1 of 2026-12-22, read: the rules applied

Read 2026-12-23 by PHONE-SITTING-1-READ, from the rows alone: `docs/phone-rows/raw/2026-12-22/phone-sitting-1/` and the status
`docs/queue/PHONE-SITTING-1-2026-12-22.md`. The rules are the ones fixed before the run, read at the commit the sitting
ran from (ledger `d63efa482`): `docs/queue/PHONE-SHORT-SITTING/page.md` §Sitting 1, the run sheet's steps 6 and 7
(`docs/queue/PHONE-SITTING-PLAN/page.md`), the restated links rule (`docs/queue/LOCAL-LINK-PROBE.md`, 2026-12-21
22:40 UTC) and the probe's checks (`docs/native/evidence/app-shell-options.md` §9.4). Every number below is recomputed by
`tools/cell_s.py`, `tools/net.py` and `tools/links.py` (output: `recomputed.txt`) and agrees with the status file unless marked.

*Corrected in place 2026-12-23* from the review (`PHONE-SITTING-1-READ-REVIEW/findings.md`): the third reading was "seen", now
**not seen** as written (B2); that `S` is at most 0.2 s of the browser's wait, the rest its noticing, is labelled *derived* with its assumption (B1); the
lag 0.33 s is 0.31 s (no derived time moves past rounding); m2 to m6 as the findings give them. No verdict on cell S, the
30 s or the links moved.

**Fixtures and limits.** One Galaxy S23, Android 16, Chrome 159.0.8154.112, WebView 159.0.8154.107, on USB, home Wi-Fi, one
carrier on LTE, one evening; `mobile_data_always_on` 0 throughout; the lab host's deploy at `0318beb2d`, one series
(`dbts_b1-q8-g8`, 50 frames in groups of 8, 23.2 MB as delivered); switches by `svc wifi`, not by walking out of range. Step 2's
switch ran with battery saver on and 19 background tabs; cell S's 20 without. Times are on the laptop's clock for the
network events and on the steps' clock for the reader; the two are joined below only through the one measured lag in
step 2 (0.31 s from `svc wifi disable` returning to Wi-Fi's IPv4 address removed; the driver's switch time `s` is the
command's return), marked *derived* where used.

## 1. The rules, as written

| rule (fixed before the run) | the rows | verdict as written |
| --- | --- | --- |
| *Default reader does not see a switch*: in ≥ 9 of 10 *nearby* opens no step from Wi-Fi off to the walk's end over 100 ms or unpainted | 10 of 10: longest wait 16–21 ms, none unpainted | **does not see a switch** (scope: §2) |
| *On demand pays the switch*: in ≥ 9 of 10 *on-demand* opens a step across it over 1 000 ms or unpainted | 10 of 10: frame 16 unpainted in every open; no painted wait reached 1 000 ms | **pays the switch** (scope: §2) |
| *nearby* refuted if a wait at Wi-Fi off comes with frames held under 13 | no wait at Wi-Fi off, so not reached | cannot be applied: "frames held" is not measured (§2 a) |
| *on-demand* second wait after Wi-Fi's return if the session dies inside the walk | frame 32, 21.0 s after Wi-Fi off: 514–920 ms in 8 opens, unpainted in 2; the other group heads after the return 156–301 ms | **seen in 10 of 10** |
| before the switch: *nearby* under 100 ms; *on-demand* each step waiting on the link | *nearby* 16–32 ms; *on-demand* group heads 188–235 ms (one open 775 ms), the other steps' per-open medians 11.5–14.5 ms (range 5–36) | holds; the waits fall on the first frame of each group of 8, not on every step |
| step 2: cellular gone about 30 s after Wi-Fi is the default again (setting 0) | 1.70–2.08 s after the default moved back to Wi-Fi, 2.23–2.93 s after Wi-Fi's address, 21 of 21 | **refuted** (§3) |
| step 2's "third reading, 5.4–5.5 s as in §7's rows" | the status said neither was seen; measured from `svc wifi enable`, cellular went 7.6 s after in step 2 (*measured*) and 5.7–6.1 s after in cell S (*derived* with the lag above); none is 5.4–5.5 s | **not seen** as written; that 2026-12-10's 5.4–5.5 s was this event is *derived*, consistent with both evenings, shown by neither (§3) |
| probe I4, I1, I3 | `crossOriginIsolated` false, true (`SharedArrayBuffer`, shared WebAssembly memory, `Atomics.wait` timed out in a worker), false | each as expected |
| probe S1 | chunks of 2 048 + 63 488 B at about 8, 120, 220 ms … before the end at 1 528–1 575 ms | as expected |
| probe M1 | byte-exact 64 KiB to 4 MiB | as expected |
| probe W1, W2 | 1006 in every load: the probe's listener is on `::1`, the page dials `127.0.0.1` (the status's own check) | **cannot be applied**: the WebView was never asked |
| links: median frame less `b/2` over the slow end refutes; median fill over the slow end refutes | scheme 10.98 ms against 2.78; reply proxy idle 3.33 − 0.05 against 0.87; busy 13.83 − 0.06 against 10.87; fills 299.5 ms (band 38.5–360.8) and 65.5 ms (10.3–113.7) | **frame bands refuted** for all three; **fill bands hold** for both |
| links S1t: all 100 KiB before the end refutes | all 102 400 B at 1.6–6.7 ms, end at 2 005–2 010 ms, 5 of 5 | **refuted**: the scheme passes the whole body on at once, not 64 KiB then the rest |
| WebSocket frame and fill bands | no visit opened | not measured: no word on the WebSocket |

## 2. What cell S leaves unproven

**(a) *Nearby*'s 40 is steps painted, not frames on the phone.** The driver's "frames held" counts the steps after Wi-Fi
off until the first bad one (`across_switch`, `lab/phone/viewer_cells.py`): with none bad it is every remaining step, 40.
The report has no frame count at Wi-Fi off: `report.view.decodedAhead` is read at the walk's end (0), and `cached` there
is 50. *Derived*: the fill brought 10 frames (7.4 MB) at 26.9–37.6 Mbit/s in 9 of 10 opens (the driver's `fillMs`; the report's own gives 31.0–44.2, so this is the
cautious one; `tools/cell_s.py`'s last line); at that rate the other 15.8 MB take 3.4–4.7 s, inside the 8 s before Wi-Fi
off, if *nearby* keeps fetching at the fill's rate after it. The rows hold no arrival time (`allViewableMs` tracks decodes
near the cursor, `client/view/controller.js` `#delivered`). So in those nine the whole series was most likely on the phone before
the switch, and the cell tested a reader who needed nothing from the network. The tenth (pair 0) filled at 4.8 Mbit/s:
at that rate it held about 20 frames at Wi-Fi off and reached frame 21 about 11 s after it, on mobile, without a wait
over 21 ms, so there the new network did deliver in time (*derived*, assuming a steady rate). **Unproven**: that the
default reader rides out a switch when the series does not fit before it (a longer series, a slower link, Wi-Fi lost
earlier), and whether the window or the new network carried it. *Smallest check*: the same cell with the report's
`view` read at the `svc wifi disable` command (one read in the driver, no client change), on a series that cannot be
fetched in 8 s (`dbts_c1`, or Wi-Fi off at 2 s on `dbts_b1`).

**(b) *On demand* met the switch 6 s late.** Its waits fall on the first frame of each group of 8. The group 8–15 was asked
about 1.5 s before Wi-Fi off; the next ask, frame 16, came 6.0 s after the `disable` command returned (about 5.7 s after
Wi-Fi's address went, 5.5–5.6 s after the OS moved its default to mobile, *derived* with the 0.31 s lag). Frame 16 went unpainted in 10 of 10 and
frame 17 then waited 426–854 ms, so that group took at least 1.36–1.79 s from its ask, against 188–235 ms before the
switch and 189–283 ms for frame 24's group, asked 13.5 s after Wi-Fi off and still on mobile. **What is shown**: the first
ask after a change of network pays about 1.1–1.6 s more than an ask on a working session on the same mobile link.
**Unproven**: what an ask in flight at the moment of loss pays (it also waits for the dead path to be noticed, the part
the 2026-12-10 rows could not split); and which part of the 1.1–1.6 s is noticing, the re-dial or the new path's slow
start: the report holds no session event. *Theory*, consistent with the rows and not shown by them: the Wi-Fi session
died with Wi-Fi, frame 16's ask found it dead, the client re-dialled over mobile; frame 32's ask (3.0–3.3 s after
the cellular network went, *derived*) found the mobile session dead in the same way. The rule's verdict, "on demand
pays the switch", stands for an ask made after the switch; its size for a reader who scrolls or jumps at the switch is
not measured. *Smallest check*: ask every frame on its own (`dbts_b1` with groups of 1, if served) or place Wi-Fi off
inside an ask, with `issued` logged beside `s` (on `claude/phone-controller-cell`, not in the build that ran).

## 3. The cellular network after Wi-Fi returns, and the claims built on 30 s

*Measured* (`phone-net-events.jsonl`, `ip monitor` and `ConnectivityService` lines, laptop clock; 21 switches: step 2's and
cell S's 20), seconds from Wi-Fi's IPv4 address removed:

| event | cell S, 20 switches | step 2 |
| --- | --- | --- |
| the cellular IPv4 address added | 0.03–0.17 | 0.16 |
| the OS's last "Switching to new default network" after the loss (to mobile, read from order) | 0.08–0.20 | 0.23 |
| Wi-Fi's IPv4 address added | 15.15–15.39 | 24.37 |
| the default moved back to Wi-Fi (first "Switching" after it) | 15.35–15.66 | 25.60 |
| the cellular IPv4 address removed (`CALLBACK_LOST` for the cellular network within 0.06 s of it; in step 2 0.08 s before it) | 17.39–17.71 | 27.30 |
| **the default on Wi-Fi to the cellular network gone** | **2.01–2.08** | **1.70** |
| Wi-Fi's address to the cellular network gone | 2.23–2.43 | 2.93 |

The capture's "Switching to new default network for" lines are cut at "for" and name no network: that the default moved to
mobile and back to Wi-Fi is read from their order against `CONNECTED` and the addresses, not from the line.

**Why not 30 s.** The prediction quoted `DEFAULT_LINGER_DELAY_MS = 30_000`. The same file reads the delay from a property first
(*source*, `packages/modules/Connectivity` `service/src/com/android/server/ConnectivityService.java`, `main`, fetched
2026-12-23): "`private static final String LINGER_DELAY_PROPERTY = "persist.netmon.linger";`" and "`mLingerDelayMs =
mSystemProperties.getInt(LINGER_DELAY_PROPERTY, DEFAULT_LINGER_DELAY_MS);`". That this phone's build sets the property near
2 s is *theory*; *smallest check*: `adb shell getprop persist.netmon.linger`, one command at the next sitting's start. The
emulator's "about 30 s" (EMULATOR-DATA-OFF) is AOSP's default and says nothing of this phone.

**The 5.4–5.5 s of 2026-12-10: consistent with this event, not shown.** Those rows timed the mobile session's last frame
from `svc wifi enable`; measured from the same instant the cellular network went 7.6 s after it in step 2 (*measured*),
where Wi-Fi took 4.7 s to get its address against 3.5–3.7 s, and 5.7–6.1 s in cell S (*derived*, the 0.31 s lag). None is
5.4–5.5 s, so the third reading is not seen as written. That `network-change.md` §7's reason for the setting at 0 ("the
mobile session dying 5.4–5.5 s after Wi-Fi back") was the OS tearing the cellular network down about 2 s after Wi-Fi is
the default, not the browser's route failing, is *derived*: consistent with both evenings, shown by neither (another
evening, another Chrome, Wi-Fi's own attach varying 3.5–4.7 s). **Also new**: at setting 0 the cellular address comes
0.03–0.17 s after Wi-Fi's goes and the OS's default follows within 0.23 s (*measured*). That the phone's own switch `S` is
so at most about 0.2 s of the browser's 1.6–2.7 s wait off Wi-Fi, and most of that wait the browser's noticing and its
re-dial, is *derived* across two evenings and two Chrome versions, and holds only if mobile carries packets at the OS's
move, which is not in these rows (no validation line kept). Setting 0's purpose in §7 ("`S` would time the OS's notice instead of mobile's attach") is weakened: on this
phone mobile's attach is under 0.2 s anyway.

**Is 2 s enough to open a second connection and move?** The window is the default moving to Wi-Fi until the cellular
network goes: 1.70–2.08 s measured. A WebTransport dial takes 3.03 round trips (*measured*, `docs/ARCHITECTURE.md`), on
this Wi-Fi 33–48 ms each (the server's RTT samples, 2026-12-10): 0.10–0.15 s (*derived*), so a make-before-break dial fits
about 11–21 times, and so does finishing a paced frame of up to 262 144 B already in flight on mobile (one frame at the
link's 20–40 Mbit/s, 0.05–0.10 s, *derived*). A fill does not: 34 MB on mobile takes 7–14 s, so its remaining asks must be
moved or re-asked, which a re-dial does as well. *Theory*: the window is long enough only if the client acts on the
default's move (Android's `onAvailable` for the new default, or Chrome's `change`) within about 1.5 s; when Chrome's
`change` fires relative to the default's move is not in these rows. **Corrections** to the claims built on 30 s:
* *Sitting 2's connect-first arm* (`change=recycle` at Wi-Fi's return): the emulator's three rounds that dialled over
  cellular on a `change` still naming it were harmless with 30 s left; on this phone such a replacement dies about 2 s
  later and costs a second re-dial. The arm and its rule stand; a round whose replacement dialled over cellular is to be
  read as that, not as the arm's wait.
* *Sitting 3's conditions*: the settle at setting 0 ("cellular absent while Wi-Fi is the default, at most 60 s, then 10
  s") ends about 2 s after the return, not 30 s; the emulated `L` = 5 s (`native-migration.md` §5.2) is 2.4–2.9 times the
  phone's 1.70–2.08 s, so D1's and E-os's make-before-break on Wi-Fi appearing get less than the emulator gave them.
  The cut stands; the time per cycle is shorter (*derived*, not recomputed here).
* `network-change.md` §7 and `migrating-client.md` §3: `L` at setting 0 gets its measured value; nothing there used 30 s.

## 4. The links

*Measured*: every link with a band ran frames over the slow end of its frame band while its fills sat inside their fill
band. Per frame inside a fill: scheme 2.30 ms, reply proxy 0.50, busy 10.31, message port 0.45, shared buffer 0.21; paced,
the same links took 10.98, 3.33, 13.83, 3.52 and 1.30 ms. **In the rows, and not on the status**: the first paced frame of
each visit, asked right after the previous visit's fill and its clock sampling with no 940 ms sleep before it, was faster
than its visit's median in 23 of 25 visits: scheme 3.7–9.5 ms against 10.9–11.2, reply proxy 0.63–3.12 against 3.2–3.4
(three inside its 0.87 band), busy 10.6–11.6 against 13.8–13.9. That fits the theory that an idle phone's clocks slow down
between paced frames; it does not prove it (the first frame also follows other work on the same path). *Smallest check*:
the same build's page with its own query, `links.html?pace=0` (asks back to back, `PACE_MS = number("pace", 940)`) against the
default, interleaved over the rounds: a paced frame that falls to its per-frame fill cost at pace 0 says idle clocks;
one that stays says a fixed cost per frame.

**Does any link bind against the network's 53–65 ms a frame** (`local-link-cost.md`, the 2026-12-10 rows)? No. The slowest
paced frame, the reply proxy behind a busy UI thread, adds 13.8 ms, 21–26 % of a frame's 53–65 ms on the wire; the scheme
adds 11.0 ms (17–21 %); the others 1.3–3.5 ms. Inside a fill every link carries a frame in 0.21–10.3 ms against 53–65 ms
on the wire, and a 34 MB fill in 28–1 341 ms against 6.9–8.4 s: at most 19 % (the busy proxy), at most 4.3 % for the rest.
None limits the rate; on a sequential ask the scheme and the busy proxy add a sixth to a quarter to the wait. Both network
figures are from another evening's rows; the network was not timed in this sitting. **The WebSocket was not measured**.

## 5. Problems found, and their actions (the file's rule)

* The probe's loopback listener and its buttons under the title bar, `viewer_cells.py`'s two silent failures: PROBE-LOOPBACK-FIX,
  already in §Rows (12-23 03:15), with its review.
* The driver reads no frame count at Wi-Fi off and logs no `issued` in the build that ran: the check in §2 (a) and (b)
  is a driver change; it is named here for the cell's rerun in sitting 5's slack, not a defect the reader pays for.
* The phone's linger: one `getprop` at the next sitting's start (§3), added to the sitting page's start.
* Nothing the reader, the server or the network pays for was found that has no row.

## For the owner, in plain words

On your phone, when Wi-Fi went away the phone itself had mobile data ready in under a fifth of a second, so most of the
1.6 to 2.7 seconds a reader waited at a switch in December's earlier run is probably the browser noticing and
reconnecting, not the phone; probably, because that run was another evening and these rows do not show mobile carrying
data that early. When Wi-Fi came back, the phone dropped mobile data about two seconds later, not the thirty seconds the Android
source suggested; most likely your phone's maker sets it shorter, a guess until one command at the next sitting checks it. Two seconds is enough for an app to open a new connection on Wi-Fi
before mobile goes, about ten times over, if the app acts as soon as the phone moves. The default viewer showed no wait
across the switch in all ten tries, but in nine of them the whole 50-picture series had most likely already arrived
before Wi-Fi went, so this shows it rides a switch on a short series, not on a long one; the on-demand viewer paid about
one and a half seconds on its first picture after each change of network. The links inside an app were all fast enough
not to hold back the network; the WebSocket link was not tested, because of a mistake in the test app.
