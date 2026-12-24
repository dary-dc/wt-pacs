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

**Every cell below states what makes a round of it void.** A result that could not show the thing asked is not valid
(the owner, 2026-12-24): a void round is reported and not counted, and a cell whose valid rounds fall short of its `n`
gives no verdict.

## The order

| order | sitting | what it decides | minutes (*derived*) | mobile GB (*derived*, upper) | lab host | Android only? |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | **A. The page inside an app, Wi-Fi** | whether the page kept in an app shell carries frames, paints exactly, and at what memory and processor against Chrome; which local link carries frames; the decoders' count and the hardware view, in Chrome and in the WebView | 150–210 | 0.05 | none | yes, all of it |
| 2 | **B. The network change** | what a default reader pays when the network drops with frames still owed (the repaired cell); how late an app hears of the change; the native first version against migration | 150–180 | 3.1 (4.3 with a 0-RTT arm) | held for N only | yes, all of it |
| 3 | **C. The server's congestion controller** (unchanged, the 12-23 sheet §C) | which controller the server ships: it sits under every transport, the native one included | about 90 | 3.5 | held | the phone is; the answer is the server's |
| 4 | **R. The release over mobile data** (browser) | whether the V0 release has a fault on a phone over mobile data | about 40 | 0.5 | no hold, the deploy up | yes |
| 5 | **V. The viewer cells T, D, J on both hosts** (browser; the short-sitting page's sitting 5) | the browser viewer's waits on both hosts | about 105 | 5.0 | none | yes |
| | **A, B, C** | | **about 6.5–8 h** | **6.7** | | |
| | **all five** | | **about 9–11 h** | **12.2** | | |

**Dropped, each with its reason.** *H, the fill by HTTP/3 `GET`* (the 12-23 sheet §H): its `holds` outcome builds "a second
wire" for the browser's handover, "Chromium on Android only" (*stated*, `frames-over-http3.md` §The phone cell as the 12-23 sheet quotes it); the direction keeps no second transport for a
reader who has only a browser, and in an app the native part owns the handover, so no outcome of H leads to a build.
*Sitting 6, HTTP/3 `fetch` across a switch*: H's question in another form, the same reason. *Sitting 2, the browser's
switch* (`network-change.md` §7, measurements 1–3): it measures Chrome's own noticing and re-dial; the one browser number
the native part must beat is the repaired cell's (B1), so the rest decides nothing the direction builds. *Not checked*
against `network-change.md` §7 line by line: the review's to attack. **Folded:** sitting 4's W3 (the WebSocket's link with
a viewer) into A2 with P; its decode E and memory M into A3 and A4 (*not checked* against sitting 4's page: that they
answer the same question is this page's reading).

**Why this order.** A first: it is all Wi-Fi (0.05 GB), holds no host, most of it is ready now, and it answers the
question every page-keeping route rests on, the page's cost inside an app (*VS* §The decision: "Every route that keeps the
page rests on the system's web view"). B second: it decides whether the native part's switch is worth what it costs, and
two of its three parts need a build first. C third: the controller is under every transport, so the direction does not
change its value, and it waits on the owner's ports. R and V test the browser product: last, R kept because V0 ships in
the browser now; **the owner's to move R first** if V0 reaches a phone reader before the app.

**Pairs.** A and B each fill one long evening; C fits beside R (about 2.2 h; C holds the host, R needs the deploy up, so
C's `down` and the deploy back come between them).

## Mobile data

*Derived.* At most 0.5 GB used by sitting 1, **24.5 GB left**; no sitting has run since (`docs/queue/DONE.log`, read
2026-12-24 20:50). A, B, C: 0.05 + 3.05 + 3.5 = **6.6 GB** (6.7 rounded up per sitting). One rerun each of A and B (C's
driver reruns only what has no passing row, inside its `--most-mb`): +3.1, **9.8 GB**. With R and V: **15.3 GB, 9.2 GB under
what is left.** A 0-RTT arm in N (B3, if built): +1.2 GB a run.

## A. The page inside an app, Wi-Fi (150–210 min, 0.05 GB)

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

**A3. The page's memory and processor inside an app.** *Decides:* whether keeping the page costs a phone enough memory or
processor to rule the route out, against Compose and against Chrome. Emulated (*measured*, unreviewed, one Android 16
x86_64 emulator on one runner): the page kept ÷ Compose "PSS 1.98 × at peak (1.78–2.12), 1.56 × after (1.55–1.68),
processor 1.73 × (1.65–3.56)"; "Chrome ÷ the page kept: 1.01–1.05 ×". *Outcomes:* the page kept within a stated bound of
Compose on the phone → the page-keeping route stands on memory; past it → the bound's owner (the decision page) weighs a
native paint; Chrome ≈ page kept → the shell adds nothing to the browser's cost. The bound is the pre-registration's, not
this page's. *Protocol:* APP-CLIENT-COST-EMULATED's page (pushed at `e1ca95c94`), run as written with the phone in place
of the emulator; times quotable as this phone's. *Void:* a visit not exact by digest, or a sample past a kill. *Ready
when:* APP-SHELL-PHONE-CELL and its review. About 45 min (*theory*: 7 rounds × 3 arms).

**A4. D, decode on Wi-Fi** (the 12-23 sheet §D, unchanged), **plus the decoders inside a web view**: cell 1's static form
loaded once in A1's shell beside Chrome, interleaved, so R135's count and Q14's hardware view are read where the page
would live. *Void:* as §D (`crossOriginIsolated` false; the phone charging in step 3). *Theory:* on Android the WebView is
Chromium, so a tie with Chrome is expected (APP-CLIENT-COST's 1.01–1.05 × is the emulator's); a gap is the finding.
*Ready when:* §D's branches; the WebView arm in APP-SHELL-PHONE-CELL. 60–100 min; with the screen lock (once built) 105–150.

**For iPhones, unknown after A** (no Apple device at hand): whether a `WKWebView` holds the page's memory at the series'
sizes before the system ends it; whether it gives `crossOriginIsolated`, shared WebAssembly memory and workers to a page on
the shell's scheme (*VS* ran simulators only: "A simulator's WebKit is not shown to" be a phone's, *stated*); which local
link an iPhone's web view carries at what time (S1's whole-body delivery is the Android WebView's, *measured* 12-22); its
decode times. A simulator shows behaviour only (queue rules).

## B. The network change (150–180 min, 3.1 GB)

**B1. The default reader with frames still owed at the loss** (the repaired cell; replaces cell S's *nearby* verdict).
Cell S's "10 of 10: longest wait 16–21 ms, none unpainted" is **not valid** for a fill in flight: in nine of ten opens the
series had most likely all arrived before the loss (*the read* §2 a, *derived*), so the cell asked nothing of the network.
*Decides:* whether the product's default reader rides out a network loss while frames it wants are still on the way. *Rides
it out* → the native part's switch earns little at reading pace for the default reader (*FV*'s prediction stands), and B3
decides only its finer form; *pays* → the measured wait is the number the native first version must beat (*FV* §2 predicts
0.32–0.74 s + `D_os`, theory). *Design, to be pre-registered by PHONE-SWITCH-FRAMES-OWED before any counted run:*
* *Nearby*: Wi-Fi off at a time `t` after the first picture, on a series whose wanted window cannot have arrived by then
  at the fastest rate this phone has shown: window bytes ≥ 2 × r_max × t, r_max 44.2 Mbit/s (the 12-22 report's own
  highest Wi-Fi fill rate, *the read* §2 a). On `dbts_b1-q8-g8` (23.2 MB; two groups of 8, about 7.4 MB, the window the
  read derives) this gives **t ≤ 0.67 s** (*derived*: 7.4 MB ÷ (2 × 5.5 MB/s)); the whole series (23.2 MB) cannot be held
  before 4.2 s at r_max (*derived*), so no open can repeat cell S's case.
* *On demand*: Wi-Fi off 0.1 s after the ask of frame 8, the head of a 3.7 MB group: at r_max the group takes at least
  0.67 s (*derived*), so the loss falls inside its transfer (the read §2 b's unproven case: "what an ask in flight at the
  moment of loss pays").
* **The check in the rows:** the report's `view` read at the `svc wifi disable` command (the read §2 a's smallest check,
  one read in the driver), giving the frames wanted and the frames held at that moment. **A round with no frame owed at
  the loss is void.** Also void: an open whose own fill rate before the loss puts its window's arrival before `t`.
* The rule kept from cell S where it applies (≥ 9 of 10 valid *nearby* opens with no step over 100 ms or unpainted from
  Wi-Fi off to the walk's end), re-stated with the void rule in the pre-registration; opens run until 10 valid per arm or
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
(*stated*, `native-migration.md` §5.3's rule): whether migration is worth building into the native client. *Change here:*
the reconnect arm is the first version as it would ship (*FV*: reconnect on the OS's signal, the old connection kept
until the new is ready at Wi-Fi's return), arm `F` in place of `D1` (*derived*: `D1` is `F` without the return's
make-before-break; the loss half is the same code; the review's to attack), so N tests what would be built, at the same
2.4 GB. **0-RTT** cannot run: the server refuses it today (*stated* in NATIVE-TRANSPORT-DECISION's brief); ZERO-RTT-ARM
builds it only if the decision page's §3 leaves it a value after migration. *Void:* a round with no frame in flight at the
switch, as `phone_rows.py` already reports it (`no frame in flight at the switch`, PR 745 at `dbc208b45`). *Ready when:*
NATIVE-FIRST-VERSION-PHONE-ARM and its review; PR 745 merged into its target; the server image B5 with `--raw-quic`.
*The owner's, before it* (unchanged from the 12-23 sheet): a standby arm on cellular built first, or not. About 95 min,
1.6–2.4 GB; a 0-RTT arm +1.2 GB (*derived*: 2.4 GB over two arms).

iPhone, unknown after B: the noticing delay (above), and whether an app's QUIC on an iPhone migrates or reconnects as on
Android; nothing here measures an Apple stack.

## C, R, V

**C** exactly as the 12-23 sheet §C (its *Ready when* and the owner's ports 4435 and 4436). *Void* as its page. **R** as
the 12-23 sheet §R, its *Ready when* re-read against the release's tip at the time. **V** as the short-sitting page's
sitting 5.

## Later, not on any sitting yet

`memory-that-follows-the-device.md` §5's refuting test (a phone filled with 0, 3 and 6 apps; MEMORY-BUDGET-FROM-DEVICE, PR
820): its rule is for the native client, paused, and the owner's "adopt provisionally?" is open; its pre-registration is
owed and no row writes it until the owner adopts the rule. `lab/visit-report/pauses.py` on the deployment's reports is the
owner's (RECONNECT-CASES-HOW-OFTEN), not a phone's.

## From the decision page

None yet (NATIVE-TRANSPORT-DECISION running). Each item it names is added here with its sitting.

## Rows appended (in `docs/queue-measure-2026-12-22.md`, each with its review)

PHONE-SWITCH-FRAMES-OWED (B1), APP-NETWORK-CALLBACK-TIMES (B2), APP-SHELL-PHONE-CELL (A1, A3, A4's WebView arm),
NATIVE-FIRST-VERSION-PHONE-ARM (B3), ZERO-RTT-ARM (B3's 0-RTT, conditional).

## For the owner, in plain words

The phone now answers the native question first. Evening one is all on Wi-Fi: our real viewer inside a small Android
app, checking that it shows every picture exactly and how much memory and processor the app costs against Chrome and
against a fully native screen, plus the old link probe and the decode tests. Evening two is the network change: the
Wi-Fi test of 12-22 said the default viewer showed no wait when Wi-Fi dropped, but the pictures had almost certainly all
arrived already, so it tested nothing; the new test drops Wi-Fi within the first two-thirds of a second, checks in the
records that pictures were still on their way, and throws out any round where they were not. The same evening times how
fast an app hears that Wi-Fi went, and races the native app's planned reconnect against moving the connection. Then the
server's pacing, and last the two browser-only checks. Three evenings, about 7 GB of the 24.5 GB left; the iPhone stays
unknown on every point, since no Apple device is at hand. Decisions for you: whether the release check goes first, a
standby connection before N, and the ports for C.
