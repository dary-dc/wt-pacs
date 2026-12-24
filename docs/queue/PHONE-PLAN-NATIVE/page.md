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

**Every cell below states what makes a round of it void.** A result that could not show the thing asked is not valid
(the owner, 2026-12-24): a void round is reported and not counted, and a cell whose valid rounds fall short of its `n`
gives no verdict.

## The order

| order | sitting | what it decides | minutes (*derived*) | mobile GB (*derived*, upper) | lab host | Android only? |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **A. The page inside an app, Wi-Fi** | whether the page kept in an app shell carries frames, paints exactly, and at what memory and processor against Chrome and Compose; whether the phone kills it at a large series; which local link carries frames; the decoders' count and the hardware view, in Chrome and in the WebView; whether the page's WebSocket serves a reader whose network drops UDP | 230–270 | 0.05 | held for A1, A3, A5 | yes, all of it |
| 2 | **B. The network change** | what a default reader pays when the network drops with frames still owed (the repaired cell), and how soon the browser recovers; how late an app hears of the change; the native first version against migration, plain and with a keep-alive | 245–275 | 5.5 (6.7 with a 0-RTT arm) | held for N only | yes, all of it |
| 3 | **C. The server's congestion controller** (unchanged, the 12-23 sheet §C) | which controller the server ships: it sits under every transport, the native one included | about 90 | 3.5 | held | the phone is; the answer is the server's |
| 4 | **R. The release over mobile data** (browser) | whether the V0 release has a fault on a phone over mobile data | about 40 | 0.5 | no hold, the deploy up | yes |
| | **A, B, C** | | **about 9.4–10.6 h** | **9.0** | | |
| | **all four** | | **about 10.1–11.3 h** | **9.5** | | |

*(corrected 12-24, m2, m3, M3, M4, M5)* A's minutes were 150–210 where its parts summed to 170–210; they are now its parts
with A3's second series and A5 (30 + 35 + 90 + 60–100 + 15). A holds the lab host: A1's frames come from its
`series-server --raw-quic` (APP-SHELL-PHONE-CELL's brief), and so do A3's and A5's. B adds `F` beside `D1` and the
keep-alive arm to N. V is dropped (below).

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

**Why this order.** A first: it is all Wi-Fi (0.05 GB), holds the lab host only for its own frames, most of it is ready now, and it answers the
question every page-keeping route rests on, the page's cost inside an app (*VS* §The decision: "Every route that keeps the
page rests on the system's web view"). B second: it decides whether the native part's switch is worth what it costs, and
two of its three parts need a build first. C third: the controller is under every transport, so the direction does not
change its value, and it waits on the owner's ports. R tests the browser product: last, kept because V0 ships in
the browser now; **the owner's to move R first** if V0 reaches a phone reader before the app.

**Pairs.** A and B each fill one long evening, or two (A without A4, then A4; B1 and B2, then B3); C fits beside R (about 2.2 h; C holds the host, R needs the deploy up, so
C's `down` and the deploy back come between them).

## Mobile data

*Derived, recomputed 12-24 (M3, M4, M5).* At most 0.5 GB used by sitting 1, **24.5 GB left**; no sitting has run since
(`docs/queue/DONE.log`, read 2026-12-24 21:10). B: B1 0.65 + B3 4.8 (2.4 over N's two arms, `D1` and `E-os`, as the
12-23 sheet §N gives it: 1.2 an arm; four arms with `F` and the keep-alive arm) = 5.45. A, B, C: 0.05 + 5.45 + 3.5 =
**9.0 GB**. One rerun each of A and B (C's driver reruns only what has no passing row, inside its `--most-mb`): +5.5,
**14.5 GB**. With R: **15.0 GB, 9.5 GB under what is left.** A 0-RTT arm in N (B3, if built): +1.2 GB a run.

## A. The page inside an app, Wi-Fi (230–270 min, 0.05 GB, the lab host held for A1, A3, A5)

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

**A3. The page's memory and processor inside an app** *(corrected 12-24, B2: the bound, the kill, the fixture)*.
*Decides:* whether the phone refutes the decision page's §4 for Android, "the phone's memory ratio is far above the
emulator's" or a kill of the page kept "at a study's peak" (*stated*, written there for an iPhone; read here for Android as
well, this page's reading, the decision page's to accept). Emulated (*measured*, unreviewed, one Android 16 x86_64 emulator
on one runner, one 56-frame series): the page kept ÷ Compose "PSS 1.98 × at peak (1.78–2.12), 1.56 × after (1.55–1.68),
processor 1.73 × (1.65–3.56)"; "Chrome ÷ the page kept: 1.01–1.05 ×". The pre-registration's own two bounds (within 1.2 ×,
at least 1.5 ×; *stated*, `client-cost-emulated.md` §The decision) decide the family choice and whether a phone check is
owed, not whether a route falls: this run is that check. *The phone's decision table* (to be pushed by
APP-SHELL-PHONE-CELL's page before the run, the bound below unless its author states a better one with its reason):

| on the phone, the page kept ÷ Compose, PSS at peak (median of the rounds), and any kill | leads to |
| --- | --- |
| a kill, a low-memory kill or a lost renderer of the page kept (`onRenderProcessGone`, the system's kill in `logcat`), in any round | **refutes**: the decision page's §4 refutation holds on Android; the page-keeping route is weighed against a native paint there (counted, never void) |
| above 2.5 × | **refutes** "as the emulator": the phone's ratio is far above it (*derived* bound: 2.5 is 0.38 above the emulator's highest round, 2.12, so not its spread) |
| 2.12 × or under | the emulator's figure stands for this phone; the route stands on memory |
| between | the phone's number replaces the emulator's in the decision page's §4; nothing else moves |

Processor and Chrome ÷ the page kept are reported beside it with no bound: no page acts on them yet. *Protocol:*
APP-CLIENT-COST-EMULATED's page (pushed at `e1ca95c94`) run as written on its series `dbts_a1` with the phone in place of
the emulator, so the ratio compares; then the same three arms on **the largest series `scripts/demo-series.sh` builds**,
named with its frames and bytes by APP-SHELL-PHONE-CELL, for the kill and the peak (limit: a demo series, not a reader's
study; *not checked* that it is a study's size). Times quotable as this phone's. *Void:* a visit not exact by digest;
**a kill is not a void.** *Ready when:* APP-SHELL-PHONE-CELL and its review. About 90 min (*theory*: 7 rounds × 3 arms on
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
needs its own TCP path, or those readers keep the browser: the decision page's. *Form:* the shell as in A1, the server's
UDP port dropped at the lab host for the cell (a host firewall rule added and removed by the cell's commands, nothing
else changed), 5 visits (behaviour, not time). *Void:* a visit whose server's session lines show a QUIC session (UDP not
dropped). *Not checked:* whether the shell lets the page fall back at all, with its native part failing first; the build
row says. *Ready when:* the line added to APP-SHELL-PHONE-CELL's brief (12-24) and its review. About 15 min (*theory*).

**For iPhones, unknown after A** (no Apple device at hand): whether a `WKWebView` holds the page's memory at the series'
sizes before the system ends it; whether it gives `crossOriginIsolated`, shared WebAssembly memory and workers to a page on
the shell's scheme (*VS* ran simulators only: "A simulator's WebKit is not shown to" be a phone's, *stated*); which local
link an iPhone's web view carries at what time (S1's whole-body delivery is the Android WebView's, *measured* 12-22); its
decode times. A simulator shows behaviour only (queue rules).

## B. The network change (245–275 min, 5.5 GB)

**B1. The default reader with frames still owed at the loss** (the repaired cell; replaces cell S's *nearby* verdict).
Cell S's "10 of 10: longest wait 16–21 ms, none unpainted" is **not valid** for a fill in flight: in nine of ten opens the
series had most likely all arrived before the loss (*the read* §2 a, *derived*), so the cell asked nothing of the network.
*Decides:* whether the product's default reader rides out a network loss while frames it wants are still on the way. *Rides
it out* → the native part's switch earns little at reading pace for the default reader (*FV*'s prediction stands), and B3
decides only its finer form; *pays* → *(corrected 12-24, M1)* **the browser's recovery**, the time from the loss to the
first rise of `view.bytes` after it, is the number set against *FV*'s 0.32–0.74 s + `D_os` (*theory*, *FV* §2, a first frame
on the new path) and against B3's arms; a step's wait is not, being what is left once the frames held ahead are spent.
*Design, to be pre-registered by PHONE-SWITCH-FRAMES-OWED before any counted run* *(corrected 12-24, B1: the timing and
the check; the `2 × r_max × t` rule and its `r_max` removed, deciding nothing now)*:
* *Why the first form failed* (*measured*, cell S's rows, recomputed here): the 10-frame window, 7,378,024 B (`view.window`,
  `fillView.bytes`; *corrected 12-24, m1*, where this page said two groups of 8, about 7.4 MB), was whole 0.73–0.94 s after
  the report's first picture in pairs 1–9 (`fillView.at − report.firstPictureMs`, one clock), since the fill starts before
  the first picture; the disable command returned 0.058–0.104 s after it was issued, and Wi-Fi's address went 0.31 s after
  it returned (*the read* l. 20, one switch). A disable at `t` ≤ 0.67 s after the first picture loses the link at ≥ 1.04 s:
  after the window in 9 of 10 opens.
* *Nearby*: `svc wifi disable` issued **at the first picture**, on `dbts_b1-q8-g8` (23.2 MB, 50 frames). The loss then
  falls about 0.37–0.41 s after it, inside the 0.73 s of the fastest window (*derived*, these rows, if the 12-22 rates hold).
* *On demand*: Wi-Fi off 0.1 s after the ask of frame 8, the head of a 3.7 MB group (*the read* §2 b's unproven case: "what
  an ask in flight at the moment of loss pays"), judged by the same check.
* **The check in the rows.** The driver polls the report's `view` (`held`, `window`, `bytes`, `linkFrames`) about every
  100 ms from the first picture to the walk's end and keeps every poll in the row (no client change: they are the link's
  counters, `controller.js` `telemetry()`). **The loss is Wi-Fi's address removal in the phone's own events**
  (`phone_net.py`, as sitting 1 logged them), not the command. **A round whose last poll before the loss has `held =
  window` is void.** Each row also gives the margin at the loss, (the window's first frame not held − the cursor) × 0.937 s,
  and the recovery above, so a "rides it out" carries its scope: it hid a recovery of r s behind m s held.
* The rule kept from cell S where it applies (≥ 9 of 10 valid *nearby* opens with no step over 100 ms or unpainted from
  the loss to the walk's end), re-stated with the void rule in the pre-registration; opens run until 10 valid per arm or
  14 pairs, misses reported.
* *Mobile data:* at most 28 opens × 23.2 MB as if all on mobile, **0.65 GB** (*derived*). About 55 min.

**B2. How late an app hears of the change** (`D_os`, *FV* §1 and §2, "no row"). *Decides:* *FV*'s nearby depth, "`k = 1`
covers 0.32–0.74 s + `D_os` while `D_os` < 0.19 s, `k = 2` while …" (*stated*): `D_os` under 0.19 s keeps one frame
ahead; over it, two. *Protocol:* an app's network callbacks (`onAvailable`, `onLost`, the capabilities change) timed
beside the OS's address and default-route events at every Wi-Fi off and on of B1, so it costs no minutes of its own
(*theory*: a foreground service keeps the app from being frozen; built and checked by APP-NETWORK-CALLBACK-TIMES). *Void:*
a switch with no OS event logged, or one where the app was not in front or in a foreground service. iPhone: the path
update's delay stays **unknown** (no device).

**B3. N, the native first version against migration** (the 12-23 sheet §N, the short-sitting page §Sitting 3). *Decides*
(*stated*, `native-migration.md` §5.3's rule): whether migration is worth building into the native client. *Change here
(corrected 12-24, M3 and M4):* the first version as it would ship (*FV*: reconnect on the OS's signal, the old connection
kept until the new is ready at Wi-Fi's return) is arm `F`, **beside `D1`**, not in its place: `native-migration.md` §5.3's
two rules on `D1` (the loss rule, and "*make-before-break reconnect is preferred* if E-os − D1 is ≥ 0 in at least 9 of 12
pace rounds", *stated*) run as written, and `F` is reported against `E-os` with no rule of its own. **A keep-alive arm on
migration** (`E-os` with a QUIC keep-alive, its interval stated with its reason in the build row's page) is added for the
decision page's item 2 ("against migration with a keep-alive"), reported beside `E-os`, no rule rewritten. Four arms:
4.8 GB (*derived*, 1.2 an arm: the 12-23 sheet §N runs two, `D1` and `E-os`, at 2.4 GB; the findings' "+0.6 GB" divided
by four and is corrected here). **0-RTT** cannot run: the server refuses it today (*stated* in NATIVE-TRANSPORT-DECISION's brief); ZERO-RTT-ARM
builds it only if the decision page's §3 leaves it a value after migration. *Void:* a round with no frame in flight at the
switch, as `phone_rows.py` already reports it (`no frame in flight at the switch`, PR 745 at `dbc208b45`). *Ready when:*
NATIVE-FIRST-VERSION-PHONE-ARM and its review; PR 745 merged into its target; the server image B5 with `--raw-quic`.
*The owner's, before it* (unchanged from the 12-23 sheet): a standby arm on cellular built first, or not. About 190 min (*theory*: 95 min
scaled from two arms to four), 3.2–4.8 GB (*derived*, the 12-23 sheet's 1.6–2.4 scaled the same way); a 0-RTT arm +1.2 GB (as
the 12-23 sheet gives it). The keep-alive arm is built by NATIVE-FIRST-VERSION-PHONE-ARM (the line added to its brief
12-24) or by the row its review appends.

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
| 2. "A native part that notices, holds a ready connection on mobile, and re-dials on the OS's word, against migration with a keep-alive, on Wi-Fi lost with a frame half received" | **B3**: `F` (notices, re-dials on the OS's word), the keep-alive arm beside `E-os`, `fill-1`'s frame in flight; B2 for the noticing | the ready connection on mobile is the owner's standby question already before N (§B3), not placed apart |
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

*(rewritten 12-24 by PHONE-PLAN-NATIVE-FIX)* The phone answers the native question first. Evening one is on Wi-Fi: our
real viewer inside a small Android app, checking that it shows every picture exactly and what memory and processor it costs
against Chrome and against a fully native screen. That test now has a line drawn before it runs: if the phone kills the app
on a large series, or its memory is more than two and a half times the native screen's, keeping our page inside an app is
in doubt on Android; a kill counts against it rather than being thrown out. The same evening checks that the app still
works for a reader whose network blocks the fast transport, plus the old link probe and the decode tests. Evening two is
the network change. The first version of its main test would have repeated the 12-22 mistake: on these phones the
pictures had all arrived about three quarters of a second after the first one showed, and the planned Wi-Fi cut landed
later than that. Now Wi-Fi goes the moment the first picture shows, the records note every tenth of a second which pictures
had arrived, the cut is timed from when the phone actually lost Wi-Fi, and any round where nothing was still on its way is
thrown out; it also times how soon the browser starts receiving again, which is the number the app must beat. The same
evening races the app's planned reconnect, the plain one and moving the connection with and without a keep-alive. It runs
longer now and may take two evenings. The browser viewer timings (V) are dropped: phones go to the app. About 9 GB for
evenings one to three, of the 24.5 GB left; the iPhone stays unknown, no Apple device is at hand. Decisions for you: whether
the release check goes first, a standby connection before N, and the ports for C.
