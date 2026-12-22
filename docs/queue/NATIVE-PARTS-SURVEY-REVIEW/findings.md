# NATIVE-PARTS-SURVEY-REVIEW: findings

Blind review of draft PR 630, `claude/native-parts-survey` at `c449555c9` (two commits over `claude/release-gather-studies`
`55da266aa`; docs only: `docs/native/evidence/native-parts.md` new, one line each in `docs/native/design.md` Open 4 and
`docs/lines/native.md`). Reviewed 2026-12-22 by a session that wrote none of it. Nothing run but the checks below.

## What was checked

* **The brief's shape.** Options (a)–(f) by boundary, not by framework; per option, built and kept by, copies, what moves later,
  Android and iOS, store rules, lost, fallback; eliminations each on a quoted source; three trials, each with an emulator trial and
  a pass condition; a plain-words section per option and one for the owner. Present.
* **This repository's claims, at `c449555c9`.** The three boundaries hold: `docs/client/design.md` §What it is shows
  `want {ordered misses} · ack` into the downloader and `frame {ArrayBuffer, transferred}` from its nested decoders, so decoded
  frames do cross there (§0's claim). `TransportSession` has three implementations (`client/transport/ts/session.ts`,
  `ws-session.ts`, `client/transport/wasm`). `client/transport/wasm` uses `web-sys`; `client/native` uses `wtransport` 0.7; the two
  share only `common/fod` and `common/frame-envelope` (both `Cargo.toml`). `lab/loopback-relay` exists. §1's copies and times equal
  `local-link-cost.md` §3's table (4–6 / 1.2–6.5 ms Android, 4–5 / 0.17–1.5 ms iOS loopback; about 3% CPU, its line 140).
* **Sources, re-fetched 2026-12-22 by this session, matched verbatim:** N1 (five quotes), N5 (three, and `1.19.0-alpha04`), N19,
  N29, N30, N31, N20, N21, N22 (two), N26b (both, from the page's JSON), N27, N35, N37 ("does not copy"; "resized" differs only by
  a curly apostrophe), N38, N39 (two), N42. "EU and Japan" is sourced by N19's 2.5.6 ("these entitlements for the EU and Japan").
* **Checks:** `scripts/check_links.py` 3 unresolved on both the branch and its base (the same 3 old links); 
  `scripts/check_personal_paths.sh` passes. `scripts/gate.sh --quick` stops at its prerequisites in this container
  (`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing; wasm-pack absent): not run, as the survey's own row found. CI's run
  is read on the PR.

## Blocker

* **B1. iOS's binary route between page and app is dropped, and the owner's text says iOS carries only text.** The brief's (b) is
  "native functions called from the page's own JavaScript, memory shared or copied (each WebView's own means …)". The survey's §2
  lists for iOS only WKWebView's script messages (N6–N8, no binary) and concludes "No binary type, so base64"; §7's row reads "iOS
  base64" / "base64 only"; the plain words read "iOS sends only text, so pictures must be turned into text and back". But the study
  it starts from, `local-link-cost.md` §2.2, reads a second iOS route, the app's scheme (`WKURLSchemeHandler`): binary, **3–4
  copies**, 0.17–1.8 ms a 262 144-byte frame (theory), ranked second on both platforms by that study's verdict; Android's
  (`shouldInterceptRequest`) likewise. It is the WebView's own means of native code answering the page with bytes, so it belongs in
  (b) (or in (a) beside the loopback socket, said so), and it is the route by which a native decoder on iOS could feed the
  downloader's boundary with copies but without base64. The conclusion that only Android avoids the copy stands; "iOS sends only
  text" does not. Why it matters: the owner reading the plain words would rule out native decoders on iOS for a reason that is
  not true.

## Minor (fold into the fix)

* **m1.** N36 is not verbatim: the page reads "The contents of the slice **are** copied into a JavaScript TypedArray from the Wasm
  linear memory when returning a boxed slice to JavaScript"; the survey quotes "is copied …". Quote it as written.
* **m2.** The Labels line names "N1–N38"; the sources run to N43 (and N26b).
* **m3.** The brief asks size per option; (b), (d) and (e) have no size line. Write it, or **not found**, as (a) and (c) do.
* **m4.** N21's focus condition is the EU page's; the Answer applies it to Japan as well ("inside them"). Japan's condition was not
  read: say so, or cite it.

## Verdict

Not ready to merge as it stands: one blocker (B1), four minors. Fix row NATIVE-PARTS-SURVEY-FIX and its review appended to
`docs/queue-measure-2026-12-22.md`. No defect or waste in the product was found by this review (docs only).
