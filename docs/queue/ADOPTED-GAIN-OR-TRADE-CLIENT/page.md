# Did the client adopt trade-offs as gains, and does their evidence still hold?

ADOPTED-GAIN-OR-TRADE-CLIENT, 2026-12-25, read from `claude/release-v0` at `9c7399ff8`. Nothing run; every verdict is a
reading of the evidence pages and the code named on its line (*read*), or a consequence drawn from them (*derived*).

**The owner's rule (12-25):** "we prefer something that is good for the common case and safe for the rest, rather than
adopting trade-offs for things that we don't know if they'll pay off".

**Verdicts.** **gain**: nobody loses. **bounded**: the loss is named, small, and rarer than the gain. **trade**: not so.
**not shown**: the evidence does not carry it.

## Scope and method

* **What was read.** The 61 first-parent merges into `claude/release-v0` from 2026-12-01 on that change a client file
  other than a test, a check or a README, and their 433 client commits (`git log --first-parent --merges --since=2026-12-01`;
  the clone was shallow at first and was deepened in full before the count). Each merge was read for what it changes in
  what a reader gets. Refactors, tests, the lab's own code and the checks are left out.
* **Left out.** `#450` (`cf8e0176a`, 2026-12-03, "the evaluation release", 106 files) is the November product merged
  whole. It is taken as the baseline, not judged here: its pieces were judged in November's queues. Changes that live
  in the server, the wire or the deploy (ranked streams under `bbr`, the WebSocket on 443, admission) are
  ADOPTED-GAIN-OR-TRADE-SERVER's, and are named here only where the client takes part in them.
* **Shelved and reverted, net zero.** Keep what arrives (PR 518, merged and reverted 12-11), the element view and the
  clip by URL (merged 12-12, reverted 12-15). The release does not carry them.
* **Checks made on each piece of evidence.** Was it compared against what shipped then, interleaved? Were visits that
  overran the link relay (void) mixed in with clean ones? Is the number a median of a few runs? Was part of it void or
  never run? Does theory agree?

## The changes, one line each

The gesture, the link and the platform are named where the evidence names them. *G* is the group size.

### Transport and session (the downloader)

| # | change (merge, date) | who gains, where | who loses, where | evidence, and does it stand | verdict |
| --- | --- | --- | --- | --- | --- |
| 1 | WebSocket after a WebTransport dial that never reached the server, remembered a day unless a probe beside it reaches (B; gather-2 #741, 12-22) | readers whose network drops UDP (3–5 % of networks, a 2016 *source*): a page in place of an endless dial | a reader whose one dial failed by chance: one page on TCP, then the probe forgets the host (*read*, `dialEither`) | the cases ran on the product's viewer behind UDP and TCP relays, on loopback (`websocket-fallback.md` §Built). What the WebSocket costs the reader it moves (T6): fill and scroll tie at 90 Mbit/s; at 20 Mbit/s with 1 % loss the fill was not conclusive. Stands, with that gap | **bounded** |
| 2 | WebSocket for the rest of the page after a session proved silent with no network switch (C; #741, 12-22; the switch exception 12-23) | Safari on macOS 15, whose WebTransport stalls after about 7 MiB (*measured*, SAFARI-SESSION, 3 of 3 rounds) | **Safari and every iPhone**: the exception that keeps a page on WebTransport after a switch reads `navigator.connection.type`, and WebKit lists the Network Information API among "features we have decided to not yet implement" (webkit.org/tracking-prevention, fetched 12-25). There only `offline` counts, so a Wi-Fi to cellular handover that never goes offline moves the page to TCP until the reader leaves it (*derived*, `networkChanged`/`lost`) | the exception was measured on an Android emulator, where the type exists, and in Node fakes. It was never run under WebKit. What the WebSocket costs a phone's link is owed (T6). How often C fires is unknown (`websocket-fallback.md` §What would change it) | **not shown** |
| 3 | The race of both transports removed (#741, 12-22) | simpler: one carrier at a time, no dial wasted | none: the fallback covers what the race covered (*read*) | follows from 1 and 2 | **gain** |
| 4 | Re-dials start `redialMs` apart; `tries` 5 → 6 (#741, 12-23) | a reader back from a 3 s loss: frame painted R+1.04–1.14 s against R+1.96–2.15 s (Chrome, 3 of 3 rounds, interleaved, a macOS runner) | a 20 s loss: R+0.94–1.18 s against R+0.58–1.00 s, the fix later in each of 3 rounds. Pre-registered as "three rounds do not separate them" | `redial-after-a-drop.md` §4: 18 rounds, none void, protocol pushed first. Chrome only; Safari's cells wait on its stall | **bounded**: about 1 s gained on a short loss, up to about 0.4 s possibly lost on a long one. Short losses are taken to be the more common (theory, not measured). *Corrected 2026-12-25 (ADOPTED-GAIN-OR-TRADE-REVIEW m1, m2):* on the 20 s loss the fix is +0.46 s at the medians and up to +0.60 s, which the evidence's §4 puts down to where the loss ends in a dial's cycle (0–4.2 s against 1–5.3 s, *derived*); and the re-dial budget covers about 25 s against 26 s, every fix round at 20 s served by its last try |
| 5 | A wait after a refused dial ends when a network arrives (gather-8 #873, 12-25) | a reader whose network comes back: 1.1 s → 0.2–0.3 s added at the drop | none (*read*) | `redial-after-a-drop.md` §5, its prediction held | **gain** |
| 6 | Only a new connection type or `offline` counts as a switch, not a new estimate (#741, 12-23) | Android: a new rtt estimate no longer passes for a switch | Safari: no type exists, see 2 | Android emulator rerun (`release-on-an-android-emulator.md` §Rerun) | **gain** on Android; its gap is 2's |
| 7 | A first dial is tried as a re-dial is (#741, 12-22); a close while waiting between first dials ends them | a dark path that Chromium fails like a refusal gets its tries | none | dispatch rig tests, mutated | **gain** |
| 8 | Silence counted from the oldest work owed; the stall's wait given back once a session delivers (#741, 12-22) | a reader idle and then asking: no false stall | none | rig tests (`d56f88b23` fails without it) | **gain** |
| 9 | A successful idle re-dial gives the budget back (12-21) | a long visit with several drops keeps its re-dials | none; a dead network's re-dials still end (tested) | tests | **gain** |
| 10 | The page closes its sessions on `pagehide` and reloads a page restored from the back-forward cache (gather-2, 12-22) | the reader's next page: the place on the server is free within 1 s, where an older Chrome held it about 30 s | none: an open WebTransport session already kept the page out of the cache, so going back reloaded before too (Chromium's own test, quoted, *source*) | `admission.md` §2026-12-22: Chromium 141 and 159 on loopback. WebKit not run | **gain** (WebKit by theory) |
| 11 | A dial issues the run wanted during it once (#822, 12-24) | frames no longer sent twice: 1.06× read per byte needed against 1.29× (bytes, 10 rounds, 20 Mbit/s and 60 ms, no void) | none | `a-run-waiting-on-a-dial.md`. The "0 of 4 against 4 of 4" that `design.md` quotes is the uncounted diagnostic run; the counted claim is the bytes. Latent in the viewer, which does not start a dial with an ask | **gain** |
| 12 | A fill's next run is issued when its last owed frame lands (gather-2, 12-23) | a frame written twice in 0 of 12 visits against 10 of 12; refill −143 ms; 1.002× against 1.050× | none | `next-run-after-its-frames.md`: 12 rounds, none void, an LTE stand-in | **gain** |
| 13 | Asked again on the next session: a frame cut short, a lost exact ask; a want held by a re-dial set in its place among the acks (12-24, 12-25) | a reader across a drop: nothing lost, nothing sent twice | none | tests; `nearby-small-window.md` (re-dial in the Node harness only) | **gain** |
| 14 | One downloader: the exact frames ride the view's session as entries `N..` (gather-7 #854, 12-25) | Lossless on a press: 0.07 s faster on LTE, 1.4 s on LOSS; one connection, not two (REL sent 1.45–1.80 bytes per byte needed on LOSS) | an older list's dialling link is refused ("open the series from the list again"); the page and the server ship together, so a reader of one release never meets it | `exact-frames-as-further-indexes.md` §The final check, §The step alone: interleaved, 12 rounds. 25 of 96 visits were void (the relay's p99 lateness) and left out of the pairs, not mixed in. The step was re-measured alone with 0 void. Its LOSS cells are n 5 to 12 | **gain** |
| 15 | A lost view frame is wanted again 1 s later while the want names it, never withheld (outage-withheld, 12-07) | a reader through an outage longer than the re-dials: before this, every slice owed through it was blank | none: asks on a dead session cost nothing | `a-frame-lost-in-an-outage.md`, measured, with mutants | **gain** |
| 16 | An unreadable envelope fails its frame alone; a stop on a media stream ends that stream only (12-12) | one bad frame no longer ends the session | none | tests | **gain** |

### The window and the order

| # | change | who gains, where | who loses, where | evidence, and does it stand | verdict |
| --- | --- | --- | --- | --- | --- |
| 17 | Once moving, the window runs three ahead of the reader for each one behind; a jump is asked around the new frame (window-share #573, 12-18) | the scroll forward and the legs back over the frames kept: up to 8 % less wait and 10–15 % fewer bytes at G 1 | a reader who turns back further than the quarter behind (4 frames at W 15, G 1) waits on the link sooner. Measured only as L20's legs, which came out better | `ask-model.md` §15: 10 rounds, 300 visits, none void, an A/A arm. One leg (G 8, forward) was past the rule by 0.3 %; both builds send the same wants there, and **the owner ruled it a tie**. One DBT volume, one emulated link, software decode | **bounded** |
| 18 | The data usage presets on one order (view-dk-build, 12-11); named *nearby* (default), *wider*, *whole series*, *on demand* | one mechanism; the first picture a tie with the release | none (the default's behaviour is the release's) | VIEW-DK-BUILD-FIX-2-REVIEW | **gain** |
| 19 | A decoder holds its group while the want still owes the group's next frame (group-hold-loss, 12-07) | under loss at G 8, no more failed visits | at most one group held a little longer | the failing test first | **gain** |
| 20 | A group lost mid-way is decoded again from its keyframe, once a group a visit; a lost keyframe spends no re-ask (#741, 12-22) | the rest of a group is no longer left blank | one group's decode, once | tests; the retraction marked in place (`9a1ae3b9a`) | **gain** |
| 21 | A frame awaiting its ack takes no decoder's turn; the kept pass walks the want's unread frames in order and stops at what the decoders take; the want order computed on a want, not on every frame (#741, 12-22) | after a scroll back the fill no longer stops short of its window; less work a frame | none | tests; `cache-plan.md` §11.17–11.18 | **gain** |
| 22 | The memory window as a lab option, `?held=N` (12-24) | a lab tool | none (off unless asked) | — | **gain** (no reader change) |

### Decode and paint

| # | change | who gains, where | who loses, where | evidence, and does it stand | verdict |
| --- | --- | --- | --- | --- | --- |
| 23 | dav1d fetched only where WebCodecs refuses: each decoder probes the series' layouts at start (#741, 12-22) | where WebCodecs takes the series: first picture −253 to −263 ms, 636 450 B not fetched | none measured: where it refuses, −67 and −195 ms, also faster | `dav1d-fetched-on-need.md`: 9 rounds, 162 loads, none missed, interleaved. The dev host serves uncompressed; with gzip about 244 kB is left to save, so the gain is smaller where the deploy compresses. No phone | **gain** |
| 24 | A decoded frame is a transferred `ArrayBuffer` by default, not shared memory (memory-churn, 12-03) | Chromium, a cine past the window: 0.85–1.0 GB held against 5.0–9.7 GB in 90 s, where the tab may die | a fill slowdown up to 7 % is not excluded (n = 8); the protocol's cost cell T (Firefox, 4×) was never run | `transferred-buffer-per-frame.md` and `navigation-memory.md` §7. **Adopted without its own rule's T cell**; the page still said "unmerged" (corrected in place) | **bounded**: a memory saving of about 5–9× against an unexcluded slowdown of at most 7 %, on Chromium |
| 25 | Native pack: an unsplit plane leaves the decoder by a native copy a row (frame-copy, 12-05) | a faster copy | none | *the rule*, no regression, A/A resolved (`copying-a-frame-out-of-the-decoder.md` §3.5) | **gain** |
| 26 | Paint keeps its textures and its window table while their keys hold (#741, 12-22) | a window or level change: −0.42 ms and −16.8 ms a switch on two shapes, faster in every round | none: the textures were rebuilt at the same size anyway | `paint-reuse.md`: 15 rounds, SwiftShader. The first counted run, on a busy host, was kept and not quoted. `design.md` still said "not merged" (corrected in place) | **gain** |
| 27 | Paint after a restored context; a context lost at start named; limits read in `prepare` (12-23, 12-24) | a phone that drops its GPU context: the picture comes back | none | pre-registered against 500 ms, tests | **gain** |
| 28 | Refused by name: lossless AV1, 4:2:0 grey, a scalable unit; `?fill=`, `?window=` (#741, 12-22) | less code on the reader's path | an integrator using those: the product never makes them | *read* | **bounded** |
| 29 | A page that is not cross-origin isolated still starts (#741, 12-22) | a host without COOP/COEP headers | none | tests | **gain** |
| 30 | A frame whose check comes back false is withheld, never painted (exact-failed-blocked, 12-07) | safety: a corrupt picture is not shown | that frame is not seen; its view says so | `exactness-in-production.md` | **gain** |

### The page, the exact frame, telemetry

| # | change | who gains, where | who loses, where | evidence, and does it stand | verdict |
| --- | --- | --- | --- | --- | --- |
| 31 | A slice asked lossless is shown lossless for the rest of the viewing (lossless-stays, 12-03); a lost exact frame keeps the last picture, asked again while near (lossless-back, lossless-lost, 12-04/05) | the reader's own press is honoured; a picture never quietly drops back to the view | the exact bytes again on each revisit of that slice: the reader's own choice | the owner's rule (Amendments 13, 21) | **bounded** |
| 32 | The first picture no longer waits for the pair's check; the Lossless button does (pair-check-place, 12-04) | the first picture | the press waits for the check | `pair-check-place.md` | **gain** |
| 33 | The page dials from the link's fields before its metadata lands; the decoder manifest is preloaded; the list fetches the viewer's code once its rows are drawn (12-04 to 12-06) | about one round trip off the open | none (a tie where the code is cached) | `open-dial-first.md`, `manifest-preload.md`, `list-preload.md`: one container, a synthetic 24-frame study | **gain** |
| 34 | The reader's controls registered before the dial; *on demand* shows the reader's slice once the dial settles (gather-8, 12-25) | a key pressed early steps; no jump back to slice 1 | none | `early-key-check` on both presets | **gain** |
| 35 | One finger scrolls 8 CSS px a slice; the phone's full-screen panel, its icons, full screen by the browser's API (12-03 to 12-05) | the phone's main gesture | if 8 px is wrong for a thumb, every phone reader meets it on every series | `finger-scroll.md`: "built, not tried on a phone" | **not shown** |
| 36 | Without WebTransport (Safari before 26.4) a link that names no client dials the WebSocket (12-23) | iOS 26.0–26.3: a picture where there was none | none | `crafted.mjs`, `check.mjs --without-webtransport` | **gain** |
| 37 | Telemetry: by the reader's yes, offered only where the host keeps reports (12-18); product code, off by default (12-22); everyone asked again under a new key (12-24); schema 4 to 6 | the team's view of real visits | one question per reader, once more; a report of at most 16 KiB on hide, only on a yes | `../adr/telemetry-in-production.md` §7; the waits of a fast scroll with telemetry off and on: a tie, 12 rounds (§8) | **bounded** |
| 38 | Data usage setting moved from the viewer's bar to the series list (12-18) | a quieter bar | a reader on a direct link has no setting until they visit the list; the default applies | the owner's (PR 568) | **bounded** |
| 39 | The native client's session loop and window downloader (12-24, 12-25) | none yet: native is off the served path | none | `docs/native/evidence/idle-session-redial.md` | **gain** (no reader yet) |

## Trade and not shown: keep, undo, or the one run that settles it

No line came out **trade**. Two are **not shown**:

* **2, the WebSocket after silence, on Safari and the iPhone.** *Keep*, because undoing it brings back a full stop on
  Safari's stall, which was measured. Settle it with one row: **FALLBACK-SWITCH-WITHOUT-TYPE**, appended. Its question:
  when the browser names no connection type, what should count as a switch? The options, simplest first: `online`, a
  return from a hidden page, or B's WebTransport probe beside a WebSocket that C moved, which lets the page return. It
  is checked in Node fakes with `navigator.connection` absent, and under WebKit by playwright or safaridriver on a macOS
  runner (behaviour only). A common iPhone reader would meet this on every commute.
* **35, the finger's 8 px a slice.** *Keep*, since no other number has more behind it. Settle it in the phone sitting:
  **FINGER-SCROLL-CELL**, appended, writes the cell's protocol into `## The phone: one sitting` (nothing run). Every
  phone reader uses this gesture.

The one **bounded** line that leans furthest is 24, transferred frames. Its own protocol's cost cell was never run, and
it was adopted on the memory cell alone. It is kept: the memory saving is large and Chromium is first. Firefox is a
later goal. No row: the run would be T on Firefox, which nothing here decides yet.

## Pages corrected in place

On `claude/adopted-gain-or-trade-client` (draft PR into `claude/release-v0`):

* `docs/client/design.md`, the paint reuse row: "not merged" → merged by #741 at `987a442d2`.
* `docs/client/evidence/transferred-buffer-per-frame.md`: "unmerged" → merged 2026-12-03; T was never run.
* `docs/transport/evidence/websocket-fallback.md` §Built: the switch exception's scope stated. It never fires on
  Safari, which names no connection type.
* `docs/lines/client.md`: its line, and a stale in-flight line removed (the view's memory report is merged).

## The frame itself: where the owner's rule would have refused what we are glad of

* **Transferred frames (24).** Read strictly, "don't adopt what we don't know pays off" would have held it until T ran on
  Firefox. Meanwhile a Chromium tab running a cine piled up 5–9.7 GB. The rule needs a clause: a measured harm on the
  common platform outweighs an unmeasured cost on a later one.
* **The fallback (1, 2).** Neither is safe for everyone: each moves some readers onto TCP on evidence that is not
  conclusive on a lossy link. Without them, though, a reader whose network blocks UDP, or a Safari reader past 7 MiB,
  gets no picture at all. "Safe for the rest" has to count *no picture* as the worst loss.
* **The 3:1 window (17).** The rule as measured ended the row on one leg 0.3 % past it, where both builds ask the same
  frames. The owner's tie was right. A rule read without its mechanism would have refused a change that is better on
  every leg it actually changes.

## For the owner, in plain words

I read every change to the reader's side of the product since 1 December, 39 in all, and asked of each: who gains, who
pays, and is the proof solid? I found none where we knowingly traded one reader's loss for another's gain. Two are
unproven, and both matter on a phone.

**First, the iPhone and switching networks.** When a connection goes quiet, the page decides Safari's known freeze has
happened and moves to the slower TCP connection until the reader leaves the page. To avoid doing that after an
ordinary network change, it looks at the phone's connection type. Safari never reports a connection type; Apple
declines to, for privacy. So on an iPhone, walking out of Wi-Fi onto cellular can leave the reader on TCP for the rest
of the study. We do not know what that costs on a phone's link, or how often it happens. I suggest keeping the
behaviour, since it is what rescues Safari's freeze, and running one row to find a signal that works on an iPhone.

**Second, the finger scroll.** One finger moves one slice every 8 screen points. It was built and never tried on a
phone. It joins the phone sitting.

**Pages that were wrong.** Three pages said things that were no longer true, and they are corrected: two changes
marked "not merged" have shipped for days, and the fallback's page did not say that its network-change guard does
nothing on Safari. One change, shipping decoded frames by transfer, was adopted before its own cost check ran. It saves
5 to 9 times the memory on Chrome, so it stays.

**On the rule itself.** Read literally, "good for the common case and safe for the rest" would have refused that
memory fix and the TCP fallback. Both rescue readers who would otherwise see nothing. It may be worth adding: no
picture at all is the worst loss.
