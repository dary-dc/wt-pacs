# APP-TRIALS-COMPARED-FIX-REVIEW: blind review of the fix

Reviewed: `claude/app-options` fa81835a6..296c56cd7 (PR 707, draft, into `claude/app-frameworks`, head `296c56cd7`):
`docs/app/evidence/ways-into-an-app.md` (WA), `docs/app/README.md`, `docs/lines/app.md`. Against
`docs/queue/APP-TRIALS-COMPARED-REVIEW/review.md` B1–B5 and m1–m16, the fix's brief and the queue file's §Reviews.
2026-12-23, by a session that wrote none of the page, its review or its fix. Documents only: nothing rerun, no gate run
but its line-doc size and link steps.

Sources re-read by this session, 2026-12-23 ~14:10 UTC (fetched, *source*): O81 (WWDC22 10078 page, its transcript and
code captions), O82 (Xamarin.iOS native-interop), O83 (Flutter supported platforms), O43 (MAUI supported platforms, the
three moniker blocks), O66 (`NetworkSessionCocoa.mm` at WebKit's `main`), O52 (`UnifiedWebPreferences.yaml` at `main`),
O76 (Apple's Multipath TCP page, its JSON). In the repository: `apple-network-change.md` at `6529c618a`;
`local-link-cost.md` on `claude/phone-sitting-1-read`; `flutter-app.md`, `react-native-app.md`, `compose-app.md`,
`viewer-without-socket.md` on their `claude/app-trial-*` branches.

## Blockers: each closed

* **B1 closed.** O81 holds verbatim: caption "6:29 - Enable connection migration on NWParameters for QUIC", `NWParameters
  .quic(alpn: [ "myproto" ])` and `parameters.multipathServiceType = .handover`; "To opt in, set the multipathServiceType
  property to .handover on your URLSession configuration, or on your NWParameters."; "Using connection migration
  eliminates those stalls." The session names no iOS release for it (it names iOS 16 only for datagrams and L4S), so WA's
  "from which iOS for QUIC (the session names none)" holds. `apple-network-change.md` l.366 at `6529c618a` is the
  `Network.framework QUIC, .handover | yes` row (the review's l.365 is the URLSession row; the fix's number is right).
  Given in §5.12, §5.0, 5.1, 5.2, 5.7 iOS (5.8–5.11 "as 5.7"), §The answer, the owner's paragraph and README rows a and
  React Native, each *source*, untried, with a settlement; WebKit's re-dial (5.5, 5.6) unchanged.
* **B2 closed.** 5.5 iOS versions **not read**, its not-known filled with two settlements. O66 l.1231 is
  `configuration.get()._alternativeServicesStorage = ...` under `#if HAVE(ALTERNATIVE_SERVICE)` (l.1225), a lead only.
* **B3 closed.** The 1.0–1.6 s is gone from 5.8's cells; it survives only in §7's record of what was corrected.
* **B4 closed.** 5.8 "what binds", "copies and threads", cons, not-known and README's Flutter row now name the main-thread
  paint as the trial's synchronous `dart:ffi` call; the `FLTEnableMergedPlatformUIThread` quote kept for Dart's isolate only.
* **B5 closed.** O82 holds verbatim ("Since you can only use static libraries on iOS, there is no external shared library
  to link with, so the path parameter in the DllImport attribute needs to use the special name __Internal"), its scope
  stated (Xamarin.iOS; .NET for iOS **not read**) in §4.2 d, 5.10, §6 and README.

## Minors m1–m8: each closed against its source

m1 5.2's "slowest link" now names the busy channel's 13.83 ms and 1 340.7 ms (`local-link-cost.md` §6). m2 5.3 "3–4" is
§2.1's channel column; 5.4 "One copy into the buffer, none after" is §2.1's shared-memory paragraph; the trial's counts kept
apart. m3, m4 §5.13 reworded; §The answer's "the loopback WebSocket first on both ... the scheme second" quoted at its l.37–38
and withdrawn. m5 O43's blocks: .NET 11 "Android 7.0 (API 24) ... iOS 15.0", 9 and 10 "Android 5.0 (API 21) ... iOS 12.2", as
written; 5.10 Android not-known filled. m6 O83 "Supported 24 to 37", iOS "Supported 15 to 27" under "As of Flutter 3.50";
Compose's `minos 15.1` at `compose-app.md` l.211; React Native and Compose floors **not read**. m7 `WebTransportEnabled` has
`disableInLockdownMode: true` (O52, l.8290 at `main`). m8 O76's heading and both limits verbatim.
m9–m16 also taken, each as the review words it, the one partial noted below (n2).

## Nothing else changed

The word diff touches only the findings' cells, §7's record, three sources (O81–O83) and the line doc. On a scratch merge of
`296c56cd7` onto `claude/app-frameworks` (local, `f222469b6`, not pushed): every line doc within 12 288 bytes (`app.md`
1 557); `scripts/check_links.py` 3 unresolved, the same three as `claude/app-frameworks` alone, none in this change.
CI's gate does not run on this branch (not `claude/release-*`); not read.

## Notes (none blocks; for the gathering row)

* n1 §5.13 "the scheme's carrier ... and the client's name; the other 16 lines changed there are the port's and shared
  memory's": the 16 lines include the client's name (`viewer-without-socket.md` l.195–196, `head.js`, `build.sh`).
* n2 m15 in part: 5.6 Android and iOS "needs from the platform" not marked *owed* (Android carries *theory* already).
* n3 §5.12 Network.framework cell keeps "The documented model is the app's own new connection" (O25) after opening with
  O81's documented move: "one documented model" would not read as a contradiction.
* n4 §2.1 "Apple's platform" summary names Multipath TCP and O25 but not O81; true as far as it goes.
* n5 m13 in part: React Native's "what binds" names its paint thread as the trial's build; Compose's, painting on its
  calling Kotlin thread, still says only "The network".

## Verdict

No blocker. **Ready to merge: `claude/app-options`, `296c56cd7`** (PR 707, into `claude/app-frameworks`); not merged.

## For the owner, in plain words

The fix does what the review asked and nothing else. On iPhone the page now says, with Apple's own words, that an app's
own QUIC connection can be told to move across a Wi-Fi change by one setting, and that we have not tried it. Flutter is no
longer blamed for painting on the screen's thread, which was how our trial called it, and the emulator's time is out.
.NET MAUI now cites Microsoft's documented way for C# to call a static library like our Rust on iPhone, for MAUI's
predecessor. The small facts (version floors, copies, the busy message channel, Wi-Fi Assist's data cap, Lockdown Mode)
match their sources. Five wording notes remain, none changing what the team would weigh.
