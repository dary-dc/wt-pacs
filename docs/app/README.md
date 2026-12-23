# The viewer in a phone app

A subproject started 2026-12-23 at the owner's word, in documents only so far: the reader's viewer in an app on
Android and Apple devices, so that it goes on across a network change. It starts from zero and is not the October
native client ([`../native/README.md`](../native/README.md)), whose goal was a faster client than the browser's. The
evidence: [`evidence/ways-into-an-app.md`](evidence/ways-into-an-app.md) (*WA*). The work in flight:
[`../lines/app.md`](../lines/app.md).

## The goal

The viewer goes on across a network change (Wi-Fi lost or found, mobile to Wi-Fi, the app away and back) on Android
and on Apple devices; its frames are exact as today; it is no slower than the browser's viewer; it adds the least new
code to keep; it fits the web platform as it is, and the browser stays a way back. What would show each met: *WA* §1.
Not asked: a client faster than the browser's, a desktop app, a rewrite for its own sake.

## The ways, in two families

```
 the page kept (every line of today's client)          no web view (the Rust kept; screens again)
   page ── link ── native QUIC part ── server            screens ── our plan (React Native only) ── Rust session,
     a loopback WebSocket                                          decoders, wgpu painter ── server
     b a scheme the app answers (iOS streams it)          a React Native   b Flutter   c Compose
     c binary messages (Android)                          d .NET MAUI      e full Rust
     d shared memory (Android, alpha)
   page ── its own HTTP/3 fetch ── server
     e Android's web view, no native part (whether it moves: re-opened)
```

| way | ours kept | new to keep | on a network change | maturity, its own word | the trial |
| --- | --- | --- | --- | --- | --- |
| kept, a loopback | all | a relay, the app's scheme page on iOS, two shells | the native part moves or re-dials | platform APIs | the viewer in the shell |
| kept, b scheme | all | a carrier, a scheme handler | as a | platform APIs | no-socket trial |
| kept, c messages | all | a carrier, a bridge; iOS has no binary messages | as a | platform APIs (WebView 116+) | no-socket trial |
| kept, d shared memory | all | a carrier, native decoders | as a | alpha | no-socket trial |
| kept, e WebView HTTP/3 | all | a frame door on HTTP/3 at the server, a carrier | the web view's stack may move it, Android only; Chromium's source says both on and off | platform | no-socket trial |
| React Native | ~2 500 lines of planning JS; the Rust | stand-ins, a binding, a painter view, every screen | the Rust session | bindings: generated one "early development", Nitro unstated | React Native trial |
| Flutter, Compose | the Rust | every screen, the plan, a paint surface | the Rust session | Flutter's binding a "Flutter Favorite"; Compose iOS "Stable" | trials queued |
| .NET MAUI, full Rust | the Rust | every screen in C# or a Rust toolkit | the Rust session | MAUI supported; Rust toolkits' iOS preview or experimental | none |

Nothing is eliminated: each constraint found fixes where the work goes, not whether the way can be built (*WA* §The
answer).

## Decided

Nothing yet.

## Open: the owner's choices

1. **The bar on a change.** The browser's own wait on the same phone (1.6–2.7 s on Wi-Fi lost, one phone, *measured*),
   or no wait at all while reading forward, which frames held ahead may give with no app (*WA* §6 trial 3).
2. **An alpha platform API** (Android's shared memory, *WA* §4.1 d): may a product way rest on it, or is it a trial only?
3. **A binding that says it is not for production** (`uniffi-bindgen-react-native`, *WA* §4.2 a): for the trial only,
   or Nitro, or hand-written JSI.
4. **The iOS page's start-up guard** in an app, already asked in
   [`../native/evidence/ios-shell.md`](../native/evidence/ios-shell.md): every kept way on iOS needs the answer.
5. **Which family to carry on**, after the trials: the page kept keeps every line and one client; no web view keeps
   the Rust and adds every screen, a second client to keep beside the browser's.
