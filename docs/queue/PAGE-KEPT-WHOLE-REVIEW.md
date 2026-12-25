state: done
started: 2026-12-25 22:05 UTC
heartbeat: 2026-12-25 22:10 UTC
by: opdSLMVf
outputs: docs/queue/PAGE-KEPT-WHOLE-REVIEW/findings.md on claude/work-ledger 2760d88bc; fix rows appended

## Plan

Blind review of `docs/app/evidence/page-kept-whole.md` at `claude/page-kept-whole` 95c8959a0 (PR 933), against its brief and its own plan; reading only, nothing merged.
1. Every line count of §4 and §7 recomputed at `b9af2ae54` by the page's rule (non-blank, non-comment, Rust cut at `mod tests {`).
2. Every quoted source line checked where it lives: quinn-proto 0.11.19 (idle timer, defaults), `head.js` fallback, `app-session.ts` `unreached`, `MainActivity` headers, the ratios against the reviewed pages they cite.
3. The brief's asks each present: link and fallback per system, network change, Rust/Kotlin/Swift split, shells, signing with no Mac, the page's change, the way back and its test, work in order with dependency and check, what can be left out.
4. The simpler form looked for; the UDP-dropped verdict (native carries TCP) weighed against the page dialling its own WebSocket.
5. What a reader would miss first in the version proposed.
Findings to `docs/queue/PAGE-KEPT-WHOLE-REVIEW/findings.md`; blockers append a fix row and its review.

## Resume

2026-12-25 22:05 UTC: claimed. Next: the brief.

## Result

Done, read and recounted, nothing run or merged: `docs/queue/PAGE-KEPT-WHOLE-REVIEW/findings.md`, against `claude/page-kept-whole` 95c8959a0 (PR 933).
Blocker B1: on Android the page is served by a loopback HTTP server itself (`AssetServer.kt`, 127.0.0.1:47200, no check). So any local app can read the per-launch secret the page puts in the transport file, and an app holding 47200 first can serve a false page. Step 4's "page server on port 0" would move the page's origin at every launch, emptying its OPFS cache, IndexedDB and localStorage. iOS is unaffected.
M1: the first usable version (steps 1–4) leaves out noticing, which §6 says cannot be left out.
m1–m8 cover: row names in docs/, 100 against 110 Kotlin lines, a wrong carrier path and the relay's open-then-silent session, the TLS feature the TCP path needs, a hand count, the cfg(test) line in the rule, iOS's cache and isolation, signing left as theory.
Held: every count (220, 310, 133, 232, 36, 39, 14, 239, 188, 191), quinn-proto 0.11.19's lines verbatim, head.js and downloader.js, the link ratios, the TCP-fallback choice.
A reader would miss first their cache at every launch (if built as worded), then the app's noticing at a network change.
PAGE-KEPT-WHOLE-FIX and its review appended. Gate not run (no branch changed); CI did not run. No line doc changed: the review owns no branch.
In plain words: the small-app answer stands, but on Android the viewer's own server inside the phone is open to other apps, and the proposed secret leaks through it. A small fix (one cookie both servers check, a fixed port) must be named and counted first.
