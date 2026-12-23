# APP-TRIALS-COMPARED-REVIEW: blind review, an advocate for each way

Reviewed: `claude/app-options` 8e7b4e6b5..fa81835a6 (PR 707, into `claude/app-frameworks`), the row's own commits:
`docs/app/evidence/ways-into-an-app.md` §5 (WA), `docs/app/README.md`, `docs/lines/app.md`. Against APP-TRIALS-COMPARED's
brief and plan, the queue file's §Rules and §Reviews. 2026-12-23, by a session that wrote none of it.

Method. Three advocate subagents, none of which wrote the page, each arguing its ways' best case against their frames and
sources: (1) the page kept a–d and §5.13; (2) the page kept e, f and §5.12; (3) React Native, Flutter, Compose, .NET MAUI,
full Rust. They fetched the cited public pages (2026-12-23) and read the trial pages and `local-link-cost.md` on their
branches. Every blocker below was re-read by this session at the line cited. The reviewer's own checks: every way 5.1–5.11
holds the brief's rows (Wi-Fi lost, back and away merged in 5.4, 5.10, 5.11, with content); line docs within 12 288 bytes on
a scratch merge onto `claude/app-frameworks` (`47f409b35`, local, not pushed); the trials enter as "shown possible on"
with their links, and the links resolve.

## Blockers

**B1. Network.framework's QUIC has an Apple-documented move; the page says none is found** (WA §5.12 row
"`Network.framework`'s QUIC", §5.1 iOS, README row a "Network.framework names no QUIC move"). Apple, WWDC22 session 10078,
code caption at 6:29, verbatim: "Enable connection migration on NWParameters for QUIC", with
`let parameters = NWParameters.quic(alpn: ["myproto"])` / `parameters.multipathServiceType = .handover`; transcript: "To opt
in, set the multipathServiceType property to .handover on your URLSession configuration, or on your NWParameters." and
"Using connection migration eliminates those stalls." The page's own cited study agrees with Apple, not with the page:
`apple-network-change.md` at `6529c618a` l.365, "Network.framework QUIC, `.handover` | yes ...". It changes what the team
would weigh: on iOS a native part (4.1 a–c) or a no-web-view session on the framework has a documented move, not only a
re-dial or quinn's rebind (untried on iOS). What stands: WebKit sets no multipath option for its WebTransport or `fetch`
(O65, O66), so the re-dial of 5.5 and 5.6 on iOS holds.

**B2. §5.5 (the web view's own HTTP/3), iOS: "versions" and "not known, and the cheapest thing that settles it" are "—"**,
though the way exists on iOS (as a re-dial, §5.12). The brief asks both for every way.

**B3. §5.8 Flutter, "what binds its speed": "the painter's start 1.0–1.6 s there on the emulator"** is a time from an
emulator given as a speed, against §Rules *Behaviour or time*; the emulator ran `-gpu swiftshader_indirect`, a software
GPU (`flutter-app.md` l.96 on `claude/app-trial-flutter`), and the trial itself calls its times behaviour only (l.157).

**B4. §5.8 Flutter: "the paint on the screen's thread" is held against the way, but it is the trial's build** (cons, what
binds its speed, README "ours kept; added"). The source quoted (`FLTEnableMergedPlatformUIThread`) puts Dart's isolate on
the main thread; it does not make the Rust paint run there: the trial calls the paint synchronously over `dart:ffi`, and the
frame's own "not known" cell says the paint off the main thread is "not tried". Compose paints the same Rust off the main
thread. The one con that sets Flutter apart is a loss to its implementation (`CLAUDE.md` §Measurement, the last rule).

**B5. §5.10 .NET MAUI: "C# interop with a Rust library on iOS: not found on Microsoft's pages read"** (§4.2 d l.256, §5.10
cons, §6 l.591, README "the Rust, if C# reaches it on iOS"). Microsoft documents it for MAUI's predecessor,
learn.microsoft.com/en-us/previous-versions/xamarin/ios/platform/native-interop: "Since you can only use static libraries on
iOS ... the path parameter in the DllImport attribute needs to use the special name `__Internal`". Scope: a Xamarin.iOS page;
whether it holds unchanged for .NET for iOS is to be read, not assumed. The conditional understates the way.

## Minors (taken by the fix row where a fact is wrong; wording-only ones left for the gathering row)

Facts:
m1. §5.2 Android "the slowest link timed" (299.5 ms a fill) is false: `local-link-cost.md` §6 (on `claude/phone-sitting-1-read`)
    has the message channel, UI busy 10 ms, at 13.83 ms a frame and 1 340.7 ms a fill.
m2. Copies on one basis (§5.0 claims `local-link-cost.md` §2's "from the QUIC stack"): 5.3 "≥ 3" and 5.4 "3" are on the no-socket
    trial's basis; on §2's, the channel is 3–4 and shared memory "One copy into the buffer, none after".
m3. §5.13 and README b "the carrier (195 lines ...) plus 16": the 16 are the port's and shared memory's, and the scheme needs none
    of the five but the client's name (`viewer-without-socket.md` l.195–198); the loopback's code advantage is overstated.
m4. §5.13 "No source ranks them further" while the cited `local-link-cost.md` §The answer still ranks "the loopback WebSocket first
    on both ... the scheme second" (theory, partly on the held tail §6 refuted): say it and that it is withdrawn.
m5. §5.10 versions "Android 7.0 ... iOS 15.0 (O43)" are .NET 11's floors; O43 gives Android 5.0 (API 21), iOS 12.2 for MAUI 9 and 10:
    name the .NET version. §5.10 Android "not known" is "—".
m6. Versions: Compose's iOS floor (the trial's build records minos 15.1, `compose-app.md` l.211, 232), React Native's iOS floor,
    Flutter's floors: give them or mark *not read*.
m7. §5.6 iOS cons omit that WebKit turns WebTransport off in Lockdown Mode (`UnifiedWebPreferences.yaml`, `WebTransportEnabled`,
    `disableInLockdownMode: true`, O52).
m8. §5.12 Multipath TCP "in the background": the quoted limit is under "Limitations when using Multipath TCP with Wi-Fi Assist" (a
    user setting); the same page's next limit is left out: "Wi-Fi Assist limits the amount of data that your app can send over
    cellular networks. When the limit is reached, Multipath TCP is disabled." (O76), which a 34 MB fill reaches the question of.
Wording and labels:
m9. §5.1 cons book the Android open port and the part's new code against a alone; §5.0 says every kept way on Android serves from a
    loopback listener and 5.2–5.4 need the same part.
m10. §5.13 and README a "must be closed at background", "must reopen": Apple *advises* (TN2277, "should close"), as §5.1 words it.
m11. §5.13 *It buys* leaves out the page reload `local-link-cost.md` §4 labels a gain for the loopback.
m12. §5.3 iOS all "—": `local-link-cost.md` §3 bands the base64 fallback the cell names.
m13. §5.7 RN "nine from the socket to the screen" without "two the trial's own" (`react-native-app.md` l.148–149), as Flutter's says;
     RN's "the module's call thread, which also paints" while Compose's cell, painting on its calling Kotlin thread, says only
     "The network"; RN cons "a binding written per platform" is the trial's build (§4.2 a names generated ones).
m14. §5.8 "no planner written" glosses over the display rule ported (33 lines) and 38 lines of plan glue (`flutter-app.md` l.138–140).
m15. §5.6 cells "needs", "pros", "cons", "copies", "binds" not marked owed where they rest on the owed trial (Android "needs" on
     *theory* for WebView). §5.5 iOS "HTTP/3 in WKWebView (*not read*)": O66 sets up `_alternativeServicesStorage`
     (`NetworkSessionCocoa.mm` l.1230), a lead.
m16. README f iOS "WebKit handles no path event (*source*)" where §5.12 labels it **not found** (O65): one label.

Checked and holding: O65's `waiting` quote and the one QUIC option WebKit sets; O66's multipath read from metrics only; no
"migrat" in O68's six pages; O25, O55, O69, O69b, O70, O73, O75 and TN2277's quotes; O5's WebView exclusion; O10 "WebView 116",
O14 "1.19.0-alpha04"; O40 "Stable"; O48, O53; §5.5's 10 of 10 drops and returns per WebView; §5.6's Safari 12 of 12; 2.1R
= 0.10–0.23 s; RN's 752 lines (531 + 130 + 85 + 6); the three trial links and their one re-dial per change, 2 of 2 visits, no
change on iOS; no ranking without a source in §5.5–5.6; 4.1 f's trial cells marked owed.

## Verdict

Not ready to merge: five blockers. Fix row APP-TRIALS-COMPARED-FIX and its review appended to `docs/queue-measure-2026-12-22.md`.

## For the owner, in plain words

The comparison is thorough and mostly right, but it gets three things wrong in ways that would tilt a discussion. On iPhone,
Apple documents a way for an app's own QUIC connection to move across a Wi-Fi change; the page says there is none, so the
native ways on iPhone look worse than Apple's own pages make them. Flutter is charged with painting on the screen's thread,
but that is how the trial happened to be built, not something Flutter forces, and it quotes an emulator's time. .NET MAUI is
said to have no documented way to call our Rust on iPhone, but Microsoft documents one for its predecessor. A fix row
corrects these and a dozen smaller slips; nothing has to be rerun.
