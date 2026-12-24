# NATIVE-TRANSPORT-DECISION-REVIEW: findings

*Blind review, 2026-12-24, of PR 823, `claude/native-transport-decision` `985f1eb9a`, `docs/app/decision.md` (and its two
pointer lines in `docs/app/README.md`, `docs/lines/app.md`). The reviewer wrote none of it. Nothing was built or run; the
three fetched sources were fetched again.*

**Verdict: two blockers, not ready.** Fix row NATIVE-TRANSPORT-DECISION-FIX and its review appended.

## What holds

* **Every brief item is placed.** (1) nine benefits apart, each with platform / library / us, size and the browser today;
  (2) with Chromium's code quoted and the reason labelled *our reading*; (3) 0-RTT; (4) Android and iOS apart across the
  three stops; (5) installing, stores, computers, UDP-blocked networks, two systems; (6) the way back; (7) the table,
  the plain words, both skeptic cases, the owed list.
* **The sources are verbatim**, fetched again 2026-12-24 with matching sha256: MDN BCD 8.1.14 (`d5cfd1af411c`):
  `change_event` chrome 61, chrome_android 38, webview_android 50, safari, safari_ios, firefox `"version_added": false`;
  Chromium `159.0.8154.59` `quic_chromium_client_session.cc` (`829f8af76ce4`) `:2724–2731` and `:3097–3105` as quoted,
  `quic_context.h` (`a6efb8f6292c`) `:76–78`, `:186–188` as quoted; Langley et al. (`e0e622044a20`) §7.2 "4.4% of clients
  are unable to use QUIC, … commonly found in corporate networks", video clients, November 2016.
* **The numbers trace** to their pages with their fixtures: 1 625–2 668 ms and `R` 49–111 ms (*NC* §5, one S23, Chrome 158);
  78 of 80 and 17–25 ms (migration-arms-emulated §The rounds and its rerun); 1.98 ×, 1.56 ×, 1.73 ×, 1.01–1.05 ×
  (client-cost-emulated, run 51510052099, unreviewed, said so); 31 of 72, 13.1–16.9 s (safari-draws-the-release, runners'
  behaviour only); 102 and 1 560 lines (counted again at `d567d6a38`).
* **Migration is not over-credited (the brief's second attack).** The page gives it only `X(F) − X(f)`; the window
  reset, the one datagram before validation and the asks re-sent all match *NM* §1, §2, §4 (`E − D1` in `[−ΔX, +R − ΔX]`).
* Nothing outside the brief changed (three files, docs only). On `claude/app-options` `3c34c7426` merged with the branch in
  a scratch tree: every line doc within 12 288 bytes (`docs/lines/app.md` 3 209); `scripts/check_links.py` 3 unresolved,
  the base's own three.

## Blockers

**B1. "The page kept" on an iPhone is not today's page, and the cost that follows is missing (the brief's first attack).**
The plain words say "Keeping our page inside the app keeps every line of today's client", and §4 says the way back
leaves "nothing in the page". On iOS the repository's own trial says otherwise: "the iOS shell gets **either the relay or
shared memory, not both**: the design as §8 draws it runs on the app-served page with the client's start-up guard
relaxed … and single-threaded" (`docs/native/evidence/ios-shell.md`, after i1–i5, *measured* on simulators); the https page is
isolated (i1b) but "cannot open the loopback WebSocket (i4)". *WA* lists the relaxed guard as an owner decision still open
(`ways-into-an-app.md` line 155). decision.md does mention "threaded decoders are out" in §4's iOS cell, but then
(a) prices the iPhone only by memory and the WebGL2 freeze, never by single-threaded decoding, which Safari itself on the
same iPhone does not suffer (it can isolate an https page); (b) its owed item 3 asks memory, a kill, the paint and a return,
not a decode time; (c) its plain words and table read as if the page carries over unchanged; (d) it gates iOS on "one
sitting with a real iPhone" though `PHONE-PLAN-NATIVE`'s brief records that no Apple device is at hand. So the claim that
the page kept is cheap enough on an iPhone rests on no measurement and omits one of its known costs.
*Fix:* say in the plain words, §4 and §6 that on iOS the page kept is the page with its guard relaxed and its decoders on
one thread (or the scheme alone and no local socket, if that is the way); add the single-threaded decode time on an iPhone
to owed item 3 and to step 4's "cheapest thing"; state that no iPhone is at hand, so iOS stays undecided until one is.

**B2. The first reason for native, noticing, is weighed without what the Android browser already has.**
Step 1's recommendation starts with "noticing the change", and the advice is to start with Android. But on Android the
page has the signal (MDN BCD: chrome_android 38, webview_android 50), and the shipped downloader already holds a dial on
it (`client/transport/downloader.js:700–710`, `cfg.networkChange` `"redial"` / `"recycle"`, off unless asked), never timed on a
phone ("when Chrome's `change` fires against it is not in the rows", `network-change.md` §8). The browser without the
signal is Safari, on the iPhone, which the recommendation defers. Also, the plain words say "Most of those seconds are the
phone switching networks and the page noticing", and §1's Pros credit a ready connection with removing "most of `S`"; but
`network-change.md` §8 measured the OS's part of Wi-Fi lost at "at most about 0.2 s of §5's 1.6–2.7 s, and the rest is the
browser's noticing and re-dial" (one S23, one evening), and *NM* §4 gives `S_b` to a bound move and a bound re-dial alike
(mobile held up), so what removes `S` is holding mobile up, not the second connection.
*Fix:* per platform, state the native gain net of what the browser has there: on Android, native noticing against the
page's dial on `change` (its delay unmeasured); on iOS, against nothing. Name the page's dial on `change` on the phone as the
cheapest thing that would change step 1 for Android (it needs no build), and say whether Android-first still follows
and why (documented platform, trials run) rather than from noticing. Correct "the phone switching" to the measured split,
and credit `S` to holding mobile up.

## Minors (for the gathering row)

* m1. "One `R` is 2–8 % of the measured re-dial's wait": 49 / 2 668 = 1.8 %, 111 / 1 625 = 6.8 % (*derived*), so 2–7 %.
* m2. The Safari freeze is quoted as "31 of 72 reader points waited 13.1–16.9 s"; the source says "runners' behaviour
  only, no reader's time": add that, as the page's §Fixtures does in general.
* m3. Migration's best form is not priced: a path probed ahead (RFC 9000 §9.1) would remove the validation wait the page
  holds against it; quinn 0.11 cannot (rebind only), so one clause saying so closes it.

## For the owner, in plain words

The page is careful and its sources and numbers check out, and it is right that moving the connection is worth little
next to noticing the change and holding a second connection ready. Two things tilt its advice. On an iPhone our page
inside an app cannot use its decoders' threads while it talks to the app, so it is not quite today's page, and that cost
is not on the list of things to measure; and no iPhone is at hand to measure it. On Android, the browser already tells our
page about a network change and our client can already act on it, untested on the phone; so the first advantage the page
claims for an app is largest on the iPhone, the platform it puts off. The fix row rewrites those parts; the direction
itself may well stand.
