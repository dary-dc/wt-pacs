# The phone from here, for the native direction: long sittings in order of what they decide

Written 2026-12-24 by PHONE-PLAN-NATIVE (`docs/queue-measure-2026-12-22.md`). **Nothing here was run, on a phone or
anywhere.** It replaces the order of `docs/queue/PHONE-SITTING-3-SHEET/page.md` (*the 12-23 sheet*, ledger, corrected
12-23) and rewrites no protocol: each cell points at the page that holds it, or at the row appended here to write it.
Labels: *stated* (the cited page's words), *measured* (a row), *derived* (arithmetic here), *theory*, *not checked*.

Read at: the 12-23 sheet and its sources (its l. 3–11); `docs/queue/PHONE-SITTING-1-READ/read.md` §1–2 (*the read*);
`claude/release-v0` `c5089e005` (`lab/phone/viewer_cells.py`, `client/view/presets.js`, `lab/switch-client/phone.py`,
`docs/native/evidence/viewer-in-app-shell.md`, *VS*); `claude/native-shared-switch-parts` `e7f5e5df7`
(`docs/native/evidence/first-version.md`, *FV*); `claude/app-client-cost` `10d5d65d8` (APP-CLIENT-COST-EMULATED, blocked at
its PR, **unreviewed**); `claude/probe-loopback-fix` `9f616db92` (PR 717); `claude/phone-rows-reader` `dbc208b45` (PR 745,
ready to merge into `claude/switch-wait-first-ask`); `docs/queue/RECONNECT-CASES-HOW-OFTEN.md`, `MEMORY-BUDGET-FROM-DEVICE.md`.
NATIVE-TRANSPORT-DECISION was running when this was written: what it owes on a phone is added under §From the decision
page by name, by that row or its review.

**Corrected in place 2026-12-24 by PHONE-PLAN-NATIVE-FIX** against `docs/queue/PHONE-PLAN-NATIVE-REVIEW/findings.md`
(B1, B2, M1–M5, m1–m4): each change is marked *(corrected 12-24, finding)* where it stands. Read for it, besides the
above: `claude/native-transport-decision` `985f1eb9a` (`docs/app/decision.md` §4 and §Owed on a phone, *the decision
page*), `claude/app-client-cost` `10d5d65d8` (`docs/app/evidence/client-cost-emulated.md` §The decision), the rows of cell S
(`docs/phone-rows/raw/2026-12-22/phone-sitting-1/viewer-switch-0318beb2d.jsonl`, ledger), from which B1's figures were
recomputed here and hold.

**Corrected in place 2026-12-24 by PHONE-PLAN-NATIVE-FIX-2** against `docs/queue/PHONE-PLAN-NATIVE-FIX-REVIEW/findings.md`
(B1, M1, m1, m2; m3 is passed to PHONE-SWITCH-FRAMES-OWED-REVIEW in §B1's list), each change marked *(corrected 12-24 by
PHONE-PLAN-NATIVE-FIX-2, finding)*. Read for it, besides the above: `claude/phone-switch-frames-owed` at `f72fc0a72`
(`docs/client/evidence/frames-owed-at-a-network-loss.md`, *cell O's page*, and `lab/phone/viewer_cells.py`). m1 (ten report
clicks a second during the fill measured) goes with this page's own polling: cell O reads once, on a DevTools connection
of its own.

**Every cell below states what makes a round of it void.** A result that could not show the thing asked is not valid
(the owner, 2026-12-24): a void round is reported and not counted, and a cell whose valid rounds fall short of its `n`
gives no verdict.

## The order

| order | sitting | what it decides | minutes (*derived*) | mobile GB (*derived*, upper) | lab host | Android only? |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **A. The page inside an app, Wi-Fi** | whether the page kept in an app shell carries frames, paints exactly, and at what memory and processor against Chrome and Compose; whether the phone kills it at a large series; which local link carries frames; the decoders' count and the hardware view, in Chrome and in the WebView; whether the page's WebSocket serves a reader whose network drops UDP | 230–270 | 0.05 | none *(corrected 12-25)* | yes, all of it |
| 2 | **B. The network change** | what a default reader pays when the network drops with frames still owed (the repaired cell), and how soon the browser recovers; how late an app hears of the change; the native first version against migration, plain and with a keep-alive | about 200 | 4.3 (5.5 with a 0-RTT arm) | held for N only | yes, all of it |
| 3 | **C. The server's congestion controller** (unchanged, the 12-23 sheet §C) | which controller the server ships: it sits under every transport, the native one included | about 90 | 3.5 | held | the phone is; the answer is the server's |
| 4 | **R. The release over mobile data** (browser) | whether the V0 release has a fault on a phone over mobile data | about 40 | 0.5 | no hold, the deploy up | yes |
| | **A, B, C** | | **about 8.6–9.3 h** | **7.8** | | |
| | **all four** | | **about 9.3–10.0 h** | **8.3** | | |

*(corrected 12-24, m2, m3, M3, M4, M5)* A's minutes were 150–210 where its parts summed to 170–210; they are now its parts
with A3's second series and A5 (30 + 35 + 90 + 60–100 + 15). *(corrected 12-25 by
APP-SHELL-PHONE-CELL-FIX, the review's M1)* A holds no lab host: A1's, A3's and A5's frames come from servers on the
laptop the phone is on by USB. The reasons: the shell's relay must sit where `adb reverse` ends, the laptop; A1's passes
and A3's ratios read the phone's processes and the page's digests, which the server's host does not enter (*theory*);
from the lab host, A3's Chrome and Compose arms would cross a path no cell measures that the page kept's USB leg does
not; and A5's rule drops the relay's leg to the server on the laptop as it would on the lab host. Was: "A holds the lab
host: A1's frames come from its `series-server --raw-quic` (APP-SHELL-PHONE-CELL's brief), and so do A3's and A5's." B adds no arm to N
(*corrected 12-24 by NATIVE-KEEP-ALIVE-ARM*: it added `F` beside `D1` as well, but `F` is `D1` at the build; *and by
NATIVE-KEEP-ALIVE-ARM-FIX*: the keep-alive arm it added left, §B3). V is dropped (below). *(corrected 12-24 by PHONE-PLAN-NATIVE-FIX-2, the fix review's m2)* B's
minutes were 245–275 where its parts give 245 (B1 55 + B3 190; B2 costs none of its own); the upper 30 was not derived.
*(corrected 12-24 by NATIVE-KEEP-ALIVE-ARM-FIX)* B3 is two arms again, 95 min, so B is 150 (B1 55 + B3 95).
A, B, C: 230–270 + 150 + 90 = 470–510 min; with R's 40, 510–550 min (*was*, with the keep-alive arm: 558–598).

**Dropped, each with its reason.** *H, the fill by HTTP/3 `GET`* (the 12-23 sheet §H): its `holds` outcome builds "a second
wire" for the browser's handover, "Chromium on Android only" (*stated*, `frames-over-http3.md` §The phone cell as the 12-23 sheet quotes it); the direction keeps no second transport for a
reader who has only a browser, and in an app the native part owns the handover, so no outcome of H leads to a build.
*Sitting 6, HTTP/3 `fetch` across a switch*: H's question in another form, the same reason. *Sitting 2, the browser's
switch* (`network-change.md` §7, measurements 1–3): it measures Chrome's own noticing and re-dial; the one browser number
the native part must beat is the repaired cell's (B1), so the rest decides nothing the direction builds. *(corrected 12-24,
m4)* What this drop leaves unmeasured: B1 is at reading pace only, and the decision page says that if the browser hides
the switch "the app's case shrinks to jumps and the open" (*stated*, its §The skeptic's case); **the browser's cost on a jump
just after a switch is then measured nowhere.** That is the question that would bring a jump arm back to B1, if B1 rides it
out. *V, the viewer cells T, D and J on both hosts* (the short-sitting page's sitting 5) *(corrected 12-24, M5)*: they time
the browser viewer's waits on a phone; under the direction a phone reader is served by the app, and the browser stays the
computers' (the decision page §5), so no outcome of V on a phone changes a build or a choice now, and its 5.0 GB, the
largest share, goes back to the budget. If the owner moves R first (V0 reaching a phone reader before the app), V comes
back behind R with that decision. *Not checked*
against `network-change.md` §7 line by line: the review's to attack. **Folded:** sitting 4's W3 (the WebSocket's link with
a viewer) into A2 with P; its decode E and memory M into A3 and A4 (*not checked* against sitting 4's page: that they
answer the same question is this page's reading).

**Why this order.** A first: it is all Wi-Fi (0.05 GB), holds no lab host *(corrected 12-25)*, most of it is ready now, and it answers the
question every page-keeping route rests on, the page's cost inside an app (*VS* §The decision: "Every route that keeps the
page rests on the system's web view"). B second: it decides whether the native part's switch is worth what it costs, and
two of its three parts need a build first. C third: the controller is under every transport, so the direction does not
change its value, and it waits on the owner's ports. R tests the browser product: last, kept because V0 ships in
the browser now; **the owner's to move R first** if V0 reaches a phone reader before the app.

**Pairs.** A and B each fill one long evening, or two (A without A4, then A4; B1 and B2, then B3); C fits beside R (about 2.2 h; C holds the host, R needs the deploy up, so
C's `down` and the deploy back come between them).

## Mobile data

*Derived, recomputed 12-24 (M3, M4, M5).* At most 0.5 GB used by sitting 1, **24.5 GB left**; no sitting has run since
(`docs/queue/DONE.log`, read 2026-12-24 21:10). B: B1 0.65 + B3 2.4 (N's two arms, `D1` and `E-os`, as the
12-23 sheet §N gives it: 1.2 an arm; *corrected 12-24 by NATIVE-KEEP-ALIVE-ARM-FIX*: the keep-alive arm left, it was three
arms at 3.6, and four at 4.8 before `F` was found to be `D1`) = 3.05. A, B, C: 0.05 + 3.05 + 3.5 =
**6.6 GB**. One rerun each of A and B (C's driver reruns only what has no passing row, inside its `--most-mb`): +3.1,
**9.7 GB**. With R: **10.2 GB, 14.3 GB under what is left** (*was* 12.6 and 11.9 with the keep-alive arm). A 0-RTT arm in N (B3, if built): +1.2 GB a run.

## A. The page inside an app, Wi-Fi (230–270 min, 0.05 GB, no lab host: corrected 12-25)

The start and end as the short-sitting page §Every sitting: start and end, Wi-Fi on, mobile data off but for A2's probe.

**A1. The viewer in the app shell, on the phone.** *Decides* (*VS* §The decision, *stated*): "every pass holds | the
page-keeping routes stand on that system's web view as far as behaviour goes; what is left is a device's time and memory";
"a pass fails | that part is what the route costs on that system". The emulator's run left one thing for a phone (*VS*,
*stated*): "every read-back differs by one level from the CPU reference … a real phone should be checked". *Protocol:* *VS*
§The visits and the passes, run as written on the phone, `lab/viewer-shell/verdict.py` on the rows. *Void:* a visit whose
frames did not come through the relay (the relay's session lines, `lab/viewer-shell/sessions.py`, show none for it).
*Ready when:* APP-SHELL-PHONE-CELL and its review (below): the Android shell's APK for arm64 and the commands for a phone,
which *VS* gives for the emulator only (*read*). About 30 min (*derived*: *VS*'s visits at about 1.5 min each, theory).

**A2. P, the probe repaired** (the 12-23 sheet §P, unchanged, with sitting 4's W3 beside it). *Decides* (*stated*,
`app-shell-options.md` §9.4): "W1 and W3 failing makes the scheme (S1) or a message channel (M1) the carrier". *Void:* a
load whose WebSocket did not open (the red line within 20 s), as written there. *Ready:* PR 717's APKs, CI run
51259735160. About 35 min after the start.

**A3. The page's memory and processor inside an app** *(corrected 12-24, B2: the bound, the kill, the fixture; 12-25, the emulator's figures recomputed with other apps' web view processes out)*.
*Decides:* whether the phone refutes the decision page's §4 for Android, "the phone's memory ratio is far above the
emulator's" or a kill of the page kept "at a study's peak" (*stated*, written there for an iPhone; read here for Android as
well, this page's reading, the decision page's to accept). Emulated (*measured*, unreviewed, one Android 16 x86_64 emulator
on one runner, one 56-frame series): the page kept ÷ Compose PSS **1.90 × at peak (1.71–2.05), 1.49 × after (1.47–1.61)**,
processor 1.73 × (1.65–3.56), Chrome ÷ the page kept 1.10 × (0.97–1.22) (*derived*, `client-cost-emulated.md`
§Recomputed, 12-25; first read with other apps' web view processes in: 1.98 × (1.78–2.12), 1.56 × after, Chrome 1.01–1.05 ×).
The pre-registration's own two bounds (within 1.2 ×,
at least 1.5 ×; *stated*, `client-cost-emulated.md` §The decision) decide the family choice and whether a phone check is
owed, not whether a route falls: this run is that check. *The phone's decision table* (to be pushed by
APP-SHELL-PHONE-CELL's page before the run, the bound below unless its author states a better one with its reason):

| on the phone, the page kept ÷ Compose, PSS at peak (median of the rounds), and any kill | leads to |
| --- | --- |
| a kill, a low-memory kill or a lost renderer of the page kept (`onRenderProcessGone`, the system's kill in `logcat`), in any round | **refutes**: the decision page's §4 refutation holds on Android; the page-keeping route is weighed against a native paint there (counted, never void) |
| above 2.5 × | **refutes** "as the emulator": the phone's ratio is far above it (*derived* bound: 2.5 is 0.45 above the emulator's highest round, 2.05 recomputed (0.38 above 2.12 as first read), so not its spread) |
| 2.05 × or under | the emulator's figure stands for this phone; the route stands on memory |
| between | the phone's number replaces the emulator's in the decision page's §4; nothing else moves |

Processor and Chrome ÷ the page kept are reported beside it with no bound: no page acts on them yet. *Protocol:*
APP-CLIENT-COST-EMULATED's page (pushed at `e1ca95c94`) run as written on its series `dbts_a1` with the phone in place of
the emulator, so the ratio compares; then the same three arms on **the largest series `scripts/demo-series.sh` builds**,
named with its frames and bytes by APP-SHELL-PHONE-CELL, for the kill and the peak (limit: a demo series, not a reader's
study; *not checked* that it is a study's size). Times quotable as this phone's. *Void:* a visit not exact by digest;
**a kill is not a void.** *Ready when:* APP-SHELL-PHONE-CELL and its review. *(12-25, KEPT-RELAY-AT-LAUNCH)* And the kit of run 51823578306 at `faa0c1e09`: the earlier kits' page kept dialled the emulator's `10.0.2.2` for its relay, so sitting A's first try reached none; `run.sh` now tells it `ws://127.0.0.1:47100/` over `adb reverse` and stops at a page-kept visit whose relay saw no session (`client-cost-emulated.md` §On a phone, item 3); then that row's review. About 90 min (*theory*: 7 rounds × 3 arms on
each series).

**A4. D, decode on Wi-Fi** (the 12-23 sheet §D, unchanged), **plus the decoders inside a web view**: cell 1's static form
loaded once in A1's shell beside Chrome, interleaved, so R135's count and Q14's hardware view are read where the page
would live. *Void:* as §D in Chrome (`crossOriginIsolated` false; the phone charging in step 3). *(corrected 12-24, M2)* In the
WebView arm a false `crossOriginIsolated` is **a result**, reported with the WebView's version: in the shell it is a cost
of the route (*VS* removed its start-up guard for that reason on iOS; on Android it isolates through
`Document-Isolation-Policy` "where the WebView offers it", *stated* there); only the charging rule voids there. *Theory:* on Android the WebView is
Chromium, so a tie with Chrome is expected (APP-CLIENT-COST's 1.01–1.05 × is the emulator's); a gap is the finding.
*Ready when:* §D's branches; the WebView arm in APP-SHELL-PHONE-CELL. 60–100 min; with the screen lock (once built) 105–150.

**A5. The page's WebSocket inside the app on a network that drops UDP** *(added 12-24, M4: the decision page's item 5)*.
*Decides* (the decision page §5, *stated*): "inside the app that path still runs from the web view to the server over TCP
(*theory*: not run in an app), so those readers are served with no native code". *Outcomes:* every visit opens the page's
WebSocket and ends exact → the claim holds on Android, no native TCP path is built; a visit that does not → the native part
needs its own TCP path, or those readers keep the browser: the decision page's. *Form* (*corrected 12-25 by
APP-SHELL-WEBSOCKET-FALLBACK-FIX*; was "the shell as in A1", whose page reaches only the relay and fails by construction):
the shell's fallback form (`docs/native/evidence/viewer-in-app-shell.md` §The fallback form, on `claude/app-shell-phone-cell`):
the page's own `ts` client with its WebSocket fallback, dialling the server on the laptop, the kit's APK told its
server at each launch, `SERVER_HOST` the laptop's address on the Wi-Fi the phone is on (`adb reverse` carries no UDP)
(*corrected 12-25 by SHELL-SERVER-AT-LAUNCH*, was "its APK built at the sitting": the laptop has no Gradle and no
Android SDK); the no-rule arm (`DROP=0`) first, then the page's WebTransport met by silence at the laptop: a bound UDP
port that never answers (`DROP=port`, no sudo; *corrected 12-25*, was a host firewall rule on the server's port, which
agreed with it on the emulator, run 51802860263, and stays for CI), 5 visits each (behaviour, not time).
*Commands:* that section's two, as written there. *Void:* a dropped visit whose server's session lines show a QUIC
session (UDP not dropped); the no-rule arm is its positive control. *Checked on the emulator* (was *Not checked*: whether
the shell lets the page fall back at all): run 51725595071, no rule 5 of 5 exact over WebTransport, UDP 4433 dropped 5
of 5 exact over the WebSocket, 0 QUIC sessions (*measured*, behaviour only; one emulator image, WebView 133, `dbts_a1`,
first visits, a host firewall drop, no phone's time or web view). *Ready when:* APP-SHELL-WEBSOCKET-FALLBACK-FIX-REVIEW. About 15 min
for the visits (*theory*), with no build at the sitting (*corrected 12-25*, was "two Gradle builds at the sitting, one per
command"); the laptop builds `series-server`, the relay and the `ts` client as §On a phone does.

**For iPhones, unknown after A** (no Apple device at hand): whether a `WKWebView` holds the page's memory at the series'
sizes before the system ends it; whether it gives `crossOriginIsolated`, shared WebAssembly memory and workers to a page on
the shell's scheme (*VS* ran simulators only: "A simulator's WebKit is not shown to" be a phone's, *stated*); which local
link an iPhone's web view carries at what time (S1's whole-body delivery is the Android WebView's, *measured* 12-22); its
decode times. A simulator shows behaviour only (queue rules).

## B. The network change (about 245 min, 5.5 GB)

**B1. The default reader with frames still owed at the loss** (the repaired cell; replaces cell S's *nearby* verdict).
Cell S's "10 of 10: longest wait 16–21 ms, none unpainted" is **not valid** for a fill in flight: in nine of ten opens the
series had most likely all arrived before the loss (*the read* §2 a, *derived*), so the cell asked nothing of the network.
*Decides:* whether the product's default reader rides out a network loss while frames it wants are still on the way. *Rides
it out* → the native part's switch earns little at reading pace for the default reader (*FV*'s prediction stands), and B3
decides only its finer form; *pays* → *(corrected 12-24, M1)* **the browser's recovery**, the time from the loss to the
first rise of `view.bytes` after it, is the number set against *FV*'s 0.32–0.74 s + `D_os` (*theory*, *FV* §2, a first frame
on the new path) and against B3's arms; a step's wait is not, being what is left once the frames held ahead are spent.
*The design* *(corrected 12-24 by PHONE-PLAN-NATIVE-FIX-2, the fix review's B1: this page held its own void rule and timing,
a second copy of a protocol another page holds, and its void rule read frames decoded, not arrived)*: **the cell is cell O as
pre-registered by PHONE-SWITCH-FRAMES-OWED, `docs/client/evidence/frames-owed-at-a-network-loss.md` §2–4 on
`claude/phone-switch-frames-owed` at `dd95330fa`** (20:59 UTC; first pushed at `4a952a94b`, §2–3 changed at `dd95330fa`, the
page unchanged at that branch's tip `f72fc0a72`, read 21:20), or the later commit its review accepts. Its void rule reads
frames **arrived** (`view.linkFrames`, and `view.linkOwed`, a field it adds), not decoded (*stated* there: "its `held` counts
frames decoded into the store"). This page runs it as written and adds no rule of its own. What the cell must report besides
its verdict, for this page's *Decides*: the recovery above, and the margin at the loss (below).
* *Why the first form failed* (*measured*, cell S's rows, recomputed 12-24 and again here): the 10-frame window, 7,378,024 B
  (`view.window`, `fillView.bytes`), was whole **decoded** 0.73–0.94 s after the report's first picture in pairs 1–9
  (`fillView.at − report.firstPictureMs`: 734–937 ms, one clock; `fillView.at` is the fill report's `view.at`, taken when the
  status line shows `fill N ms`, `viewer_cells.py` `FILL_VIEW_JS`), since the fill starts before the first picture. It had
  **arrived** earlier, by an amount these rows cannot give: they hold no arrival time (*the read* §2 a). The disable command
  returned 0.058–0.104 s after it was issued, and Wi-Fi's address went 0.31 s after it returned (*the read* l. 20, one switch).
* *The timing, restated* (*derived*, these rows): a command at the first picture loses the link about 0.37–0.41 s after it.
  That is inside the 0.73 s of the fastest window **decoded**; whether it is before the window **arrived** these rows do not
  show (*theory*: with the first picture seen by the page and the command sent from the host over adb, it may well not
  be). Cell O's void rule, read at arrival, decides it round by round.
* **For PHONE-SWITCH-FRAMES-OWED-REVIEW, each point where the first review's B1 form** (PHONE-PLAN-NATIVE-REVIEW B1, the
  amendment line of 12-24 20:55 on PHONE-SWITCH-FRAMES-OWED) **differs from cell O at `dd95330fa`**, listed, not decided here:
  1. *When*: the first review issues *nearby*'s disable at the first picture; cell O "as the walk starts (the first step
     after the first picture)", in `viewer_cells.py` the page's slider at slice 1 or past, polled every 20 ms
     (`AT_THE_WALKS_START`); *not checked* whether the walk's first step falls at the first picture or one step, 0.937 s,
     after it: the second would put the loss past every window decoded in cell S's rows.
  2. *How often read*: about every 100 ms from the first picture to the walk's end, against one read after the command
     returns (cell O, `atLoss`). One read gives no recovery and no margin at the loss.
  3. *Where the loss is*: Wi-Fi's address removal in the phone's own events (`phone_net.py`), against the command's return
     + 0.31 s, one measured lag (cell O rule 5); the phone's events are on its wall clock, the reads on the page's, a join
     neither names with its error.
  4. *The void rule*: the first review's `held = window` read decoded frames (the fix review's B1) and is dropped; cell O's
     rules 3–5 read arrival.
  5. *The rate argument*: the first review removed "window bytes ≥ 2 × 44.2 Mbit/s × `t`"; cell O §2 keeps it for *nearby*,
     and its rule 5 rests on 44.2 Mbit/s and the 0.31 s, the two numbers that, if this phone runs faster or loses Wi-Fi
     later, still let a round count with the window in (the fix review's m3); §2 still says "about two groups of 8, about
     7.4 MB" where cell S's rows give 10 frames, 7,378,024 B.
  6. *On demand*: the first review cuts 0.1 s after frame 8's ask; cell O issues the command 0.5 s before it, aiming the
     loss at about 0.1 s into the ask.
  7. *What is reported*: the recovery and the margin, asked in each row by the first review, are not in cell O's page.
* *The margin at the loss* *(corrected 12-24, the fix review's M1)*: a frame on the phone but not yet decoded still paints
  with no network, so a margin from decoded frames, (the window's first frame not held − the cursor) × 0.937 s, is a
  **lower bound**, short by every arrived, undecoded frame, and is labelled *decoded only* where given. The margin this page
  asks for counts frames **arrived**: (the window's first frame not arrived − the cursor) × 0.937 s. The report gives
  arrival as counts (`linkFrames`, `linkOwed`), not which frames (*not checked* that `linkFrames` counts the window's frames
  only), so where no read names the frames, the row gives the decoded margin, labelled, with `linkFrames` beside it.
* The rule, the run and the stop as cell O §4: ≥ 9 of 10 valid *nearby* opens with no step over 100 ms or unpainted from
  Wi-Fi off to the walk's end; until 10 valid per arm or 14 pairs, misses and voids reported by reason.
* *Mobile data:* at most 28 opens × 23.2 MB as if all on mobile, **0.65 GB** (*derived*; cell O's `--most-mb 650`). About
  55 min (*theory*).

**B2. How late an app hears of the change** (`D_os`, *FV* §1 and §2, "no row"). *Decides:* *FV*'s nearby depth, "`k = 1`
covers 0.32–0.74 s + `D_os` while `D_os` < 0.19 s, `k = 2` while …" (*stated*): `D_os` under 0.19 s keeps one frame
ahead; over it, two. *Protocol:* an app's network callbacks (`onAvailable`, `onLost`, the capabilities change) timed
beside the OS's address and default-route events at every Wi-Fi off and on of B1, so it costs no minutes of its own
(*theory*: a foreground service keeps the app from being frozen; built and checked by APP-NETWORK-CALLBACK-TIMES). *Void:*
a switch with no OS event logged, or one where the app was not in front or in a foreground service. iPhone: the path
update's delay stays **unknown** (no device).

**B3. N, the native first version against migration** (the 12-23 sheet §N, the short-sitting page §Sitting 3). *Decides*
(*stated*, `native-migration.md` §5.3's rule): whether migration is worth building into the native client. *Change here
(corrected 12-24, M3 and M4; corrected again 12-24 by NATIVE-KEEP-ALIVE-ARM, its review's M1):* the first version as it
would ship (*FV*: reconnect on the OS's signal, the old connection kept until the new is ready at Wi-Fi's return) **is
`D1` at the build** (`09deceb9c` on, `lab/switch-client/phone_test.py` holds `D1` to the emulated trial's
make-before-break flag for flag), so the arm `F` that stood beside `D1` here would have run one arm twice and is gone:
`native-migration.md` §5.3's two rules on `D1` (the loss rule, and "*make-before-break reconnect is preferred* if E-os − D1
is ≥ 0 in at least 9 of 12 pace rounds", *stated*) run as written, on the version that would ship. *(Added 2026-12-26 by RECONNECT-KEEPS-DEAD-WIFI)*: `D1`'s build is `claude/reconnect-keeps-dead-wifi` at `099f0482b` (PR 945), not
`09deceb9c`. There, at Wi-Fi lost, the route went before the address and frame 8 waited 30 s on the dead connection. Now
every owed frame is asked on the new connection once it opens. Emulated: A 0.14 s against 23.85 s
(`docs/native/evidence/reconnect-after-a-loss.md` §6). *(Added 2026-12-26 by RECONNECT-KEEPS-DEAD-WIFI-REVIEW)*: the review kept PR 945 over PR 949; B3 runs `D1` on `099f0482b` (`docs/queue/RECONNECT-KEEPS-DEAD-WIFI-REVIEW/findings.md`). **No keep-alive arm** *(corrected 12-24 by NATIVE-KEEP-ALIVE-ARM-FIX)*: `E-os-ka` (`E-os` with `--keep-alive-ms 1500`) is
predicted from source to tie `E-os` (`native-migration.md` §5.3, corrected), and the keep-alive's own case, C0 with it on a
fill at Wi-Fi lost, emulated by its pre-registered page (`docs/native/evidence/client-keep-alive.md` on
`claude/native-keep-alive-arm`), chose no arm: C0 died in only 4 of 20 there. The arm stays in `phone.py`, out of the
command. Two arms (`D1`, `E-os`): 2.4 GB (*derived*, 1.2 an arm, the 12-23 sheet §N; *was* three at 3.6 GB). **0-RTT** cannot run: the server refuses it today (*stated* in NATIVE-TRANSPORT-DECISION's brief); ZERO-RTT-ARM
builds it only if the decision page's §3 leaves it a value after migration. *Void:* a round with no frame in flight at the
switch, as `phone_rows.py` already reports it (`no frame in flight at the switch`, PR 745 at `dbc208b45`). *Ready when:*
NATIVE-FIRST-VERSION-PHONE-ARM, NATIVE-KEEP-ALIVE-ARM and their reviews; PR 745 merged into its target; the server image B5 with `--raw-quic`.
*The owner's, before it* (unchanged from the 12-23 sheet): a standby arm on cellular built first, or not. About 95 min (*theory*, the 12-23 sheet's), 1.6–2.4 GB (*derived*, the 12-23 sheet's; *was* 143 min and 2.4–3.6 GB with
the keep-alive arm); a 0-RTT arm +1.2 GB (as
the 12-23 sheet gives it). The
short-sitting page's §Sitting 3 command runs `--arms D1,E-os` from `claude/native-keep-alive-arm`.

iPhone, unknown after B: the noticing delay (above), and whether an app's QUIC on an iPhone migrates or reconnects as on
Android; nothing here measures an Apple stack.

## C, R

**C** exactly as the 12-23 sheet §C (its *Ready when* and the owner's ports 4435 and 4436). *Void* as its page. **R** as
the 12-23 sheet §R, its *Ready when* re-read against the release's tip at the time. (V dropped 12-24, M5: §The order.)

## Later, not on any sitting yet

`memory-that-follows-the-device.md` §5's refuting test (a phone filled with 0, 3 and 6 apps; MEMORY-BUDGET-FROM-DEVICE, PR
820): its rule is for the native client, paused, and the owner's "adopt provisionally?" is open; its pre-registration is
owed and no row writes it until the owner adopts the rule. `lab/visit-report/pauses.py` on the deployment's reports is the
owner's (RECONNECT-CASES-HOW-OFTEN), not a phone's.

## From the decision page

*(filled 12-24, M4)* The decision page's §Owed on a phone, at `985f1eb9a` (*stated*, quoted short), each placed or dropped:

| item | where | why |
| --- | --- | --- |
| 1. "The browser's viewer, frames held ahead, across Wi-Fi lost and back at a reading pace (the stay-in-the-browser arm)" | **B1**, with its recovery and margin (M1) | it is the skeptic's case; B1's *nearby* arm is that reader |
| 2. "A native part that notices, holds a ready connection on mobile, and re-dials on the OS's word, against migration with a keep-alive, on Wi-Fi lost with a frame half received" | **B3**: `D1`, the first version (notices, re-dials on the OS's word), `E-os` (no keep-alive arm: B3), `fill-1`'s frame in flight; B2 for the noticing | the ready connection on mobile is the owner's standby question already before N (§B3), not placed apart |
| 3. "The page kept in a WKWebView on one iPhone: peak memory and any kill at a study's fill, the WebGL2 paint at steps and jumps, a return after 30 s away" | **dropped for now** | no Apple device is at hand (§For iPhones); it is the decision page's iOS refutation, so it is the first cell owed when one is |
| 4. "The same three-way cost run (page kept, no page, Chrome) on one Android phone" | **A3**, with its decision table (B2) | |
| 5. "The page's WebSocket inside the app on a network that drops UDP" | **A5** | |

The decision page's own fix row (NATIVE-TRANSPORT-DECISION-FIX, due 12-24) may change §4 or §Owed: this table is read
against `985f1eb9a` and is re-read by the next row that touches this page.

## Rows appended (in `docs/queue-measure-2026-12-22.md`, each with its review)

PHONE-SWITCH-FRAMES-OWED (B1), APP-NETWORK-CALLBACK-TIMES (B2), APP-SHELL-PHONE-CELL (A1, A3, A4's WebView arm; A5 by
the line added 12-24), NATIVE-FIRST-VERSION-PHONE-ARM (B3; the keep-alive arm by the line added 12-24), ZERO-RTT-ARM (B3's
0-RTT, conditional). The review's amendment lines (12-24 20:55) on the first, third and fourth carry B1/M1, B2/M2 and M3.

## For the owner, in plain words

*(rewritten 12-24 by PHONE-PLAN-NATIVE-FIX; evening two's part by PHONE-PLAN-NATIVE-FIX-2)* The phone answers the native question first. Evening one is on Wi-Fi: our
real viewer inside a small Android app, checking that it shows every picture exactly and what memory and processor it costs
against Chrome and against a fully native screen. That test now has a line drawn before it runs: if the phone kills the app
on a large series, or its memory is more than two and a half times the native screen's, keeping our page inside an app is
in doubt on Android; a kill counts against it rather than being thrown out. The same evening checks that the app still
works for a reader whose network blocks the fast transport, plus the old link probe and the decode tests. Evening two is
the network change. The first version of its main test would have repeated the 12-22 mistake: on these phones the
pictures were all decoded about three quarters of a second after the first one showed, and the planned Wi-Fi cut landed
later than that. The corrected version then judged a round by the pictures the phone had finished decoding, not the ones
that had arrived, which on your phone (where decoding is the slow part) would still have counted rounds with nothing left
on its way. This page now keeps no rule of its own: it points at the test the building row has already written down
before running anything, which judges each round by the data that has arrived, and lists for that row's reviewer the
seven places where it differs from what the first review asked, among them that it reads the phone once rather than
through the cut, so it does not yet give how soon the browser starts receiving again, the number the app must beat. The same
evening races the app's planned reconnect, the plain one and moving the connection with and without a keep-alive. It runs
about four hours and may take two evenings. The browser viewer timings (V) are dropped: phones go to the app. About 9 GB for
evenings one to three, of the 24.5 GB left; the iPhone stays unknown, no Apple device is at hand. Decisions for you: whether
the release check goes first, a standby connection before N, and the ports for C.
