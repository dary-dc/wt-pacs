state: done
started: 2026-12-21 17:39 UTC
heartbeat: 2026-12-21 17:43 UTC
by: Zef3uo9i
outputs: claude/migrating-client-design 393c9ba32, PR 587 (draft, not merged)

## Resume

2026-12-21 17:42 UTC: all seven findings closed and pushed (82771d12d); next: PR 587 body, then done
2026-12-21 17:41 UTC: m2, n1, n2, M1 pushed on claude/migrating-client-design (1129d3536); next: m1 (D's liveness check), B1 (held request), B2 (B in the head-to-head), line doc, PR 587 body
2026-12-21 17:39 UTC: claimed; reading the findings and the evidence they cite; next: m2, n1, n2, M1, m1, B1, B2 on claude/migrating-client-design
2026-12-21 17:39 UTC: claimed. Next: the brief.

## Result

Done: every finding of MIGRATING-CLIENT-DESIGN-REVIEW closed on `claude/migrating-client-design` (PR 587), `1129d3536`..`393c9ba32`; documents only, the choice stays Open.
B1: B on Android at its best, a request held open, so Chromium's `HasActiveRequestStreams()` check (CM §6.2, source code) moves it on every switch (theory); two ways to hold one (a holding door; a ranged GET read under flow control), its §3 row, its cost, and what of Chromium is unread (a non-migratable stream for a page's fetch; the receive window).
B2: B on Android in the runs that choose: the phone's cells with stock HTTP/3 (H3's rule, the fetch arm on PR 586) in §4, and an arm of the head-to-head in §4 and design.md §Open 1.
M1: C's UI cost per app shape of README §4 (one codebase in Slint, Compose Multiplatform or Flutter; the table states no ranking). m1: D's liveness check where `change` does not fire, theory, with its costs and no number. m2: "about 0.05–0.17 s", NC's lower bound, derived. n1: design.html owed in docs/lines/native.md. n2: the Apple elimination's constraint is the absence of a public API at the date read.
Fixtures: the reviewed evidence files at the commits the design names; nothing re-fetched, built or run. Checked: check_links 3 unresolved as the base, comment budget passes; the gate does not start here (the WASM client build is a missing prerequisite). PR 587's body and docs/lines/native.md updated.

In plain words: the design now gives the cheapest Android option, the page fetching frames over HTTP/3, its best form: the page keeps one request always open so Chrome moves the connection at every network change, and that option is now in the test that will choose between the four. The full native app's cost is written per toolkit (one set of screens is enough with a cross-platform one), and the browser option gains a simple "are you still there" check for phones where no network-change event fires.
