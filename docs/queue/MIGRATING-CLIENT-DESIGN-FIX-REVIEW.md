state: done
started: 2026-12-21 17:47 UTC
heartbeat: 2026-12-21 17:50 UTC
by: URLGkVEn
outputs: claude/work-ledger: findings in docs/queue/MIGRATING-CLIENT-DESIGN-FIX-REVIEW.md; claude/migrating-client-design 6b570e4db line doc; PR 587 not merged

## Plan

Decided by the brief: a blind review, documents only, nothing merged; findings here (B blocker, M major, m minor, n nit).
1. Diff `claude/migrating-client-design` from `86ee4cb6d` (the reviewed tip) to its tip (PR 587): what the fix wrote.
2. For each finding of MIGRATING-CLIENT-DESIGN-REVIEW (B1, B2, M1, m1, m2, n1, n2): closed, answered with a reason, or open.
3. As each candidate's advocate (D, A, B, C), read every new line: written below its best? a number without theory, derived
   or measured? a claim past what its cited evidence says (checked at the commits the design names)?
4. Shape: CLAUDE.md §Docs and §Names (no queue words in `docs/`), comment budget and links as the fix ran them.
5. Findings here; a blocker appends a FIX row and its review to the queue file; result with the plain-prose explanation.
Checked by: each finding names the line it is about and the source or rule it rests on.

## Findings

Read: `claude/migrating-client-design` from `86ee4cb6d` (the reviewed tip) to `393c9ba32` (PR 587): `docs/native/design.md`,
`docs/native/evidence/migrating-client.md`, `docs/lines/native.md`; each new quote checked verbatim against the evidence at the
commit the design names (*CM* `3210857e9` §5, §6.2, §6.4; *NC* `3045b36c5` §3; *H3* `0c5c7a270` §The rule for the phone's
cells) and `docs/native/README.md` §4, §7 on the same branch. Read as each candidate's advocate in turn. `check_links.py`: 3
unresolved at both `86ee4cb6d` and `393c9ba32`, the same three, none in `docs/native/`. No queue word added to `docs/`.

**Each finding of MIGRATING-CLIENT-DESIGN-REVIEW:**
* **B1 closed.** §2 B "At its best on Android, a request held open": both quotes verbatim (*CM* §6.2 at tag `160.0.8195.60`;
  §6.4's parenthesis); labelled *theory*; two ways to hold one, each *theory*, neither built; what of Chromium is unread named
  (a non-migratable stream for a page's `fetch`, the receive window, one connection per origin); costs written. §3 splits B
  on Android into held and unheld rows; §3 item 3 and the plain words match.
* **B2 closed.** §4 adds the phone's cells with stock HTTP/3 (its rule text checked: H1–H3 "a fill in flight at each switch")
  as B's own run, and B on Android (held) is an arm of the head-to-head; design.md §Open 1's *Decides it* matches.
* **M1 closed**, with m1 below. C's UI cost per shape; every quote found verbatim in README §4; "the table states no ranking".
* **m1 closed.** D's liveness check, *theory*, its costs (a new answerable message or a re-ask, bytes and wake-ups, false
  re-dials), no number set; the 3 s stall and 6.45 s close sourced (*NC* §3, *CM* §5, *measured*). A §3 row added.
* **m2 closed** ("about", *derived*, NC's lower bound quoted). **n1 closed** (owed in the line doc). **n2 closed** (the absence
  at the date read is the constraint; App Review's rule labelled as not quoted).

**New, none a blocker:**
* **m1 (C; accuracy): decision 2 is written as open; the owner decided it.** §2 C says "which shape is the owner's decision 2,
  not this file's", and design.md §Open 1 lists C "once in Slint, Compose Multiplatform or Flutter". README §7 decision 2:
  "*Decided by the owner, 2026-10-29: "basic"* — the surface-only shape §4 built (winit and M1's painter, no toolkit); a
  toolkit is not adopted now". C on a phone therefore re-opens a decided question, and "basic" has no mobile window (README
  §4: "the mobile window, untried"). Fix: say so in §2 C as one of C's costs; C's best stays as written.
* **n1:** design.md §Open 1 says B (held) "moves on every switch"; the evidence's §2 B says "every Wi-Fi lost", and §1's
  address-family row holds for every client. Say "every Wi-Fi lost within one address family".
* **n2:** §3's D-with-liveness row is "capped by the first line", which is Chrome on Android, *measured*. Where the check
  matters (Safari, Wi-Fi fading) the cap is that browser's own close: 6.45 s in *CM* §5's dry run (one cloud host, headless
  Chromium, 3 rounds, a link cut, not a phone), unmeasured on Safari. The prose's "a loopback cut" wants that scope.
* **n3:** M1's table: Compose Multiplatform's row drops README §4's "desktop and Android: not read" for the surface; Qt 6.12
  (README §4: all five, one codebase; QRhi "a private API with no compatibility guarantee") is left out without a reason.
* **n4:** §4 names the fetch arm at `claude/h3-phone-cell` `71907b7cd`, "its review's two blockers being fixed"; that branch
  now carries both fixes (`eccfa968e`, `02bbd7fbc`; tip `4df469636`). Refresh when next touched.

Checked as each advocate and not found wanting: A (unchanged by the fix); B on Android and on iOS; C's network part and C's
best UI (one codebase); D's four changes. The verdict "theory does not pick one" stands.

## Resume

2026-12-21 17:50 UTC: findings pushed (all seven closed; m1, n1-n4, no blocker); next: docs/lines/native.md on claude/migrating-client-design, then done
2026-12-21 17:47 UTC: claimed. Next: the brief.

## Result

Done: PR 587's fixes (`86ee4cb6d`..`393c9ba32` on `claude/migrating-client-design`) reviewed blind, as each candidate's advocate; findings in §Findings above. Not merged. No blocker, so no fix row is appended.
Every finding of MIGRATING-CLIENT-DESIGN-REVIEW is closed: B1 (B on Android with a request held open; both Chromium quotes verbatim at *CM* `3210857e9`, labelled theory, the unread checks named); B2 (B in the phone's cells and in the head-to-head); M1 (C's UI cost per shape, every README §4 quote found); m1 (D's liveness check, theory, its costs); m2, n1, n2.
New: m1, decision 2 is written as open, but the owner decided "basic" (winit, no toolkit) on 2026-10-29 (README §7), so C on a phone re-opens it, a cost to state. n1 to n4: "every switch" unscoped in design.md (address families); the liveness row's cap measured for Chrome only; the shape table drops Compose's "not read" on Android and omits Qt without a reason; the fetch arm's commit now has both fixes.
Not reviewed here: `bfb53fcb6`, `c982ea411` (the head-to-head's pre-registration, another row's work).
Fixtures: documents and the evidence at the commits the design names; nothing fetched, built or run. check_links: the same 3 unresolved before and after the fix, none in docs/native/. Gate not run (documents only).
In plain words: the fixes do what the review asked. The cheapest Android option is now written at its best and is in the test that will choose, the full native app's screen cost is written per toolkit, and the browser gains a fallback check. One point is still off: the design says the native app's toolkit is undecided, but the owner chose the bare window, no toolkit, in October, so a phone app would re-open that decision.
Owner: nothing new to decide before the runs.
