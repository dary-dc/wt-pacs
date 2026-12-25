# APP-ORIGIN-LISTED-REVIEW: findings (2026-12-25)

Reviewed: `claude/app-features-by-route` 857e5ee20 (PR 838) against its parent 0849b70b5, `server/src/transport/origin.rs` at that
branch's tip, and run 51706396155's `series-server.log` and `series-server-listed.log`. Blind: this session wrote none of the work.

## Blocker

**B1. The new table row's default cell, "403", is false for one of its own examples.** `Origins::SameHost` compares the origin's host
with the dialled host and ignores the scheme (`origin.rs`, `admit`), so `capacitor://localhost` dialling `localhost:4433` is admitted
with no list. *Measured* by compiling `origin.rs`'s `Origins`, `host` and `parse_origin` unchanged into a scratch binary (rustc, this
container): `capacitor://localhost dialling localhost:4433: true`; `probe://app dialling probe-host.test:4433: false`;
`https://appassets.androidplatform.net dialling viewer.example.org:4433: false`; `capacitor://localhost dialling viewer.example.org:4433:
false`. The paragraph's "on no host it dials, it is refused by default" carries the same gap. When it bites: an app whose page host is
`localhost` (Capacitor's default `server.hostname`, on iOS and Android) dialling a server it reaches as `localhost` (`adb reverse`, a
server on the same machine). Fix row APP-ORIGIN-LISTED-FIX appended with its review.

## Checked and right

* The listed-rule wording: a list replaces the default (`Origins::new` returns `Listed` for any non-empty list; `Listed` compares whole,
  ignoring case, and has no same-host arm). `parse_origin("probe://app")` is `Ok`, so the flag takes the app origin.
* The logs: `series-server.log` holds 6 `session refused: origin not allowed origin="probe://app" authority="probe-host.test:4433"`
  (3 rounds, hashes and trust) and 6 `session reads` (I-net and Safari); `series-server-listed.log` holds 0 refusals and 9 `session
  reads` (I-net, I-app and Safari, 3 each). The listed run starts the server with `--allow-origin probe://app --allow-origin "$NET"`
  (`lab/devices/features-probe/ios-webtransport.sh:53`): the page's own origin listed beside the app's, as the new text tells a deployment.
* The sources, re-read 2026-12-25: capacitorjs.com/docs/config, `server.iosScheme` "Configure the local scheme on iOS." default
  `capacitor`, `server.hostname` default `localhost`; developer.android.com `WebViewAssetLoader.DEFAULT_DOMAIN` "An unused domain reserved
  for Android applications to intercept requests for app assets." Both quoted verbatim. The Android probe's app pages are on that host
  (`lab/devices/features-probe/android.sh:17`).
* Nothing else in `docs/WIRE.md` changed (the commit adds one table row and one paragraph); `deploy/README.md` adds one paragraph,
  consistent with `deploy/compose.host.yml`'s `command` list; `docs/lines/app.md` one line. The later commit 5e8e1f534 touches neither.
* No code change, as the brief asked; Tauri left out with its reason (the page read did not name its origin).

## Minor

* m1. Capacitor's Android default page origin is `https://localhost` (`server.androidScheme` default `https`, read on the same page); the
  row names only the iOS one. Worth one clause in the fix, since it is the case B1 bites hardest (Android with `adb reverse`).
