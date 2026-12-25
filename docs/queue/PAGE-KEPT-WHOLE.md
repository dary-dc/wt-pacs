state: done
started: 2026-12-25 21:43 UTC
heartbeat: 2026-12-25 21:53 UTC
by: KkxsYDvE
outputs: claude/page-kept-whole 95c8959a0, PR 933

## Plan

Reading and counting only; nothing run. Decides: the smallest complete app of "our page whole, only the transport native" fits a small native part, or what makes it large.
1. From the reviewed pages only (link-share-or-pass, shared-memory-one-copy, leanest-link-on-the-iphone, page-through-our-proxy, link-total-cost, native-transport-arms, websocket-fallback): per system, the link chosen and its fallback, simplest first (loopback WebSocket, port, shared memory; scheme on iOS; the proxy route).
2. UDP dropped: (a) the native part tells the page and the page dials its own WebSocket, (b) the native part carries TCP too; whether it can know before 4 s; simplest that reaches a picture wins.
3. Network change: what the native part does, from the switch pages.
4. Lines: Rust shared / Kotlin / Swift / page, counted with wc and a stated rule at a named commit of this branch; the shells compared by native lines left.
5. Building, signing, updating with no Mac; the page's change behind TransportSession; the way back and its test.
6. The work in order, each with its dependency and its check; what a first version may leave out.
Checked by: every count recomputed by a command quoted on the page at the named commit.

## Resume

2026-12-25 21:53 UTC: Page pushed (95c8959a0), draft PR 933 into claude/app-docs-gather; gate log in docs/queue/PAGE-KEPT-WHOLE/. Next: ledger.py done.
2026-12-25 21:45 UTC: Branch claude/page-kept-whole at b9af2ae54: app-docs-gather + the four rows' branches merged (conflicts: ring-lean's client files, iphone-lean's Shell.swift, both workspace members). Next: read the evidence pages, write docs/app/evidence/page-kept-whole.md, push, draft PR into claude/app-docs-gather.
2026-12-25 21:43 UTC: claimed. Next: the brief.

## Result

Done, read and counted, nothing run: `docs/app/evidence/page-kept-whole.md` on `claude/page-kept-whole` 95c8959a0, draft PR 933 into `claude/app-docs-gather`. The branch merges in PRs 899, 910, 923 and 909: conflicts taken from link-ring-lean's reviewed client files and link-iphone-lean's Shell.swift, both workspace members kept.
Verdict (derived, provisional on a phone): it fits in a small native part. The link on both systems is the loopback WebSocket: the only one within the bar in total (0.96–1.02 × the page's WebTransport, emulator; the iOS scheme ties it on the simulator), and the page's transport unchanged.
Size: one shared Rust relay of about 275 lines (220 exist, `lab/loopback-relay`), about 110 lines of Kotlin and about 70 of Swift. Counts at b9af2ae54, non-blank and non-comment; the additions are theory.
Found: the route as built shows nothing on a network that drops UDP. quinn-proto 0.11.19's 30 s idle timer, set at the first Initial; `head.js` names a fallback only for `ts`; `app-session.ts` never marks `unreached`.
Simpler fix with the loopback link: the native part carries TCP itself (a WebSocket upstream on the same mapping) after a 1 s deadline, remembered by network. It cannot know sooner than silence, but it can decide sooner than Chromium's 4 s. This is step 3 of the page's work list, so no separate row: the code is lab code no reader runs.
Work in order: raw QUIC in the deployment, the relay as a library, the UDP path, Android's shell (first usable), noticing, iOS, signing, then the measured extras. Left out of the first version: shared memory, the port and the scheme, migration, Tauri, the system HTTP/3 client (NATIVE-TRANSPORT-ARMS-CHANGE pending).
Gate: --quick stops at its prerequisites (no WASM client here; log in docs/queue/PAGE-KEPT-WHOLE/). Links unchanged, line docs within size. CI did not run.
Fixtures: reviewed pages' emulator, simulator and runner ratios; sitting A's A5 the one phone input; no iPhone, no Mac.
In plain words: an app that keeps our viewer page whole needs only a small shared Rust piece that hands frames to the page over a socket inside the phone, which the page already speaks, plus a little Kotlin and Swift to show it. One gap must be closed first: on networks that block UDP, the app should switch to an ordinary connection after about a second.
Owner: may a release workflow hold the stores' signing keys; may a first version leave the iPhone out until one is at hand; run the S23 kit (under 25 minutes), which decides whether the loopback holds on a phone.
