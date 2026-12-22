state: done
started: 2026-12-22 22:09 UTC
heartbeat: 2026-12-22 22:43 UTC
by: qohzMtpH
outputs: claude/apple-network-change, 2a77eaabd, PR 680

## Resume

2026-12-22 22:41 UTC: page complete at HEAD; next: gate --quick --no-browser, draft PR into claude/release-v0, done
2026-12-22 22:40 UTC: results and verdict pushed; next: §3 updated with Safari's D, plain words, design.md line, line doc, draft PR, done
2026-12-22 22:34 UTC: counted run 51186222014: macos-26 rows in (WT closed by Safari within 0.15 s of address loss, ws survives blip); waiting macos-15; next: rows to lab/apple-network-change/rows/counted, results, verdict
2026-12-22 22:27 UTC: setup run 51183971548 refused by origin check, fixed 718bf0b63; counted run in flight; next: rows, §2 results, verdict
2026-12-22 22:16 UTC: §3-§5 written; run 51183971548 in flight; next: rows into lab/apple-network-change/rows/, §2 results, verdict, plain words, design.md line, line doc, PR
2026-12-22 22:15 UTC: page pre-registered fe9aa98e0; cell pushed (workflow apple-network-change); next: read the run (gh api actions/runs?branch=claude/apple-network-change), commit rows to lab/apple-network-change/rows/, write results
2026-12-22 22:10 UTC: claimed; branch claude/apple-network-change from release-v0 524e57ed0; reading sources; next: page docs/transport/evidence/apple-network-change.md
2026-12-22 22:09 UTC: claimed. Next: the brief.

## Result

Page `docs/transport/evidence/apple-network-change.md` on `claude/apple-network-change` (`2a77eaabd`), draft PR 680 into `claude/release-v0`; pre-registered at `fe9aa98e0`, counted run `51186222014` at `718bf0b63` (setup run `51183971548` refused by the server's origin check; `51188955135` started by the rows' push, cancelled).
Sources (WebKit `main` `4cdfac945f55`, Apple's EU and Japan engine pages, MDN BCD, read 12-22): L2 holds (WebKit never opts in to migration; its WebTransport ignores `waiting`, ends on `failed`); L3 fails: no browser migrates the product's WebTransport session, Chromium on Android included.
Measured (behaviour only; Safari 27.2 on macOS 15.8.3 and 26.7.3 runners, loopback, a `lo0` address removed under a live session, 3 rounds a cell): Safari closed every WebTransport session 0.04–0.18 s after the loss, a 3 s loss as surely as a 20 s one (12 of 12); the WebSocket rode out 3 s (6 of 6) and was not closed in 15 s. P2 and P4 refuted, P1, P3, P5 held.
Derived on the product's numbers (one Android phone): a move would save about 0.2–0.56 s of a 1.6–2.7 s Wi-Fi-lost wait; `.handover` exists only on Apple's own stacks, which do not speak WebTransport.
Verdict: "the product must be native" does not follow; the Apple share of readers is unknown (count it from the visit reports' engine and system, minding that iPad Safari names itself a Mac).
Limits: no iPhone or iPad, no interface going down, both ends lose the address, 3 rounds a cell. Gate: `--quick --no-browser` stopped at prerequisites (no WASM client build in this container; log in `docs/queue/APPLE-NETWORK-CHANGE/gate.log`); comment budget, links (3 unresolved, all pre-existing), personal paths and line-doc size run by hand, green; docs and lab only, no product code.
No fix row: nothing in the product is at fault; Safari's early close is the browser's, and the re-dial it triggers is how the viewer already works.
In plain words: Safari's not carrying connections across a network change is true but not the reason Apple readers reconnect; every browser reconnects with our viewer. On two Macs Safari dropped the connection at once when the network went, so the viewer can reconnect right away, but also dropped it on a 3-second blip. A native app would save a fraction of a second of a wait mostly spent by the phone itself.
Owner decision: whether to count the Apple share from the visit reports, and whether an iPhone reading of the same drop is worth a sitting.
