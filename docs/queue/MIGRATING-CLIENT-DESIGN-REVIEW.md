state: started
started: 2026-12-21 16:55 UTC
heartbeat: 2026-12-21 16:57 UTC
by: 4skYhnb4
outputs: (none yet)

## Plan

Decided by the brief: a blind review, documents only, nothing merged; findings here (B blocker, M major, m minor, n nit).
1. Read `docs/native/design.md` and `docs/native/evidence/migrating-client.md` at the tip of `claude/migrating-client-design`
   (PR 587), the glossary lines it adds, and the evidence each claim links (at the commits it names).
2. For each candidate it weighs (the browser with a fast reconnect; the page in an app over a native QUIC part; a shell over
   the OS's stack; a full native client), argue as its advocate: written below its best? dropped or handicapped without a
   sourced hard constraint? predicted from a number with no theory/derived/measured label?
3. Check each quoted source line verbatim where it is load-bearing for a ranking or an elimination (fetched or at its tag).
4. Check the shape against CLAUDE.md §Docs (design.md sections; Open holds the choice) and §Names (no queue words in docs/).
5. Findings here; blockers append a FIX row and its FIX-REVIEW to the queue file; result with the plain-prose explanation.
Checked by: each finding names the line it is about and the source or rule it rests on.

## Findings

Read: `claude/migrating-client-design` at `86ee4cb6d` (PR 587): `docs/native/design.md`, `docs/native/evidence/migrating-client.md`,
the glossary's three lines; the evidence at the commits it names (*NC* `3045b36c5`, *CM* `3210857e9`, *MM* `bfb3a29e2`, *NM*
`18a08d1a4`, *AS* `fc261c2eb`, *H3* `0c5c7a270`) and `docs/native/README.md` §4. Read as each candidate's advocate in turn.
No quote was re-fetched: each finding rests on a line already quoted in a reviewed evidence file, named. No queue word in `docs/`.

**B1 (blocker; B's advocate): B on Android is written below its best.** §2 B and §3's row take "about 0.1–0.3 of switches find a
GET in flight at this pace" as B's lot, and §3 item 3 says B "migrates only with a request open". Whether a request is open is
the client's choice, not the stack's: Chromium closes instead of migrating only `if (!migrate_idle_session_ &&
!HasActiveRequestStreams())` (*CM* §6.2, source code, Chromium 159/160), and "`HasActiveRequestStreams()` counts every open request stream" (*CM* §6.4).
A downloader that always holds one request open on the frame door's connection (the next frames' ask, or a response the door
holds open until the series' last ask) makes Chromium migrate on every Wi-Fi lost, not 0.1–0.3 of them (*theory*: one open
stream is all the check reads; whether any other check, e.g. a stream marked non-migratable, applies to a page's `fetch` is
not read). Its cost: a held response per reader at the door, and the door's own time-out. Fix: write B on Android with the
held request, its §3 row (`S + D_os` + the validation on every switch, labelled), the cost, and what of Chromium is still to read.

**B2 (blocker; B's advocate): no run can choose B.** §4 names the head-to-head as "A (or C) against D", and "B on Android has
no owed run of its own yet"; design.md §Open 1's *Decides it* names no run for B either. A survivor that no pre-registered
run measures cannot win, which is losing to the protocol rather than to the evidence (CLAUDE.md §Measurement, the rule for
choosing between candidates). The tools are near: *H3*'s stock-nginx door and its phone-cell rule, and a fetch arm for the
phone being built on `claude/h3-phone-cell` (PR 586). Fix: §4 and §Open 1 put B on Android (with B1's held request) in the
head-to-head, or name the run that settles B against A, C and D and the tool it needs.

**M1 (C's advocate): C's UI cost is written for one shape only.** §2 C takes "a native UI per platform through UniFFI" and
counts "every screen, the UI, the display controls again per platform"; the plain-words section says C "rebuilds every screen".
`docs/native/README.md` §4 lists shapes that keep one UI codebase over the same core: Slint "all five (iOS in Rust only)",
Compose Multiplatform for Android and iOS, Flutter. C at its best is "every screen once, in one toolkit", with each shape's
named limits (Slint's licence, egui's no iOS, Flutter's texture paths). "The shape the README ranks first": the table orders
it first but states no ranking; say "lists first" or cite the ranking. Fix: write C's UI cost per shape, or name the one
chosen and why, from §4.

**m1 (D's advocate): D has no noticing lever where `change` does not fire.** D on iOS is "as today; no `change` event, so no
early dial", and Wi-Fi fading has "no band for any candidate". *NC* §3 notes that at the reading pace "the 3 s stall never
fires", so D waits Chromium's close (6.45 s at a loopback cut, *measured* in *CM*). A page-level liveness check (a small ask
or datagram answered within a deadline, re-dial on a miss) is D's own way to bound `D_wt` on every browser, Safari included
(*theory*, not in the evidence read). Fix: add it to D's options labelled theory with its cost (bytes, false re-dials), or
say why not.

**m2 (labels): §3 item 1 inverts *NC*'s bound.** "the installed candidates buy at most 0.05–0.17 s (*NC* §4)": *NC* §4 says
native reconnecting is "at least 0.05–0.17 s under the lab page … more if `D_os < D_wt`". Under item 1's premise (the term
near zero) the gain is about that, not at most. Fix: "about 0.05–0.17 s (*derived*, *NC* §4's lower bound with the term at zero)".

**n1:** design.md says "Not drawn yet: no `design.html`"; CLAUDE.md §Docs asks for one. Owe it in `docs/lines/native.md`.
**n2:** the WebTransport-on-Apple's-stack elimination rests on *not found* ("No public … API in Apple's reference"); say in §1
that the constraint is the absence of a public API in Apple's reference at the date read, which is what makes it hard.

Checked as each advocate and not found wanting: A (kept whole; its iOS scheme constraint derived and labelled; its loopback
fallbacks named); C's network part (the same QUIC part as A, a probing stack offered); D's three changes (*NC* §6's, each
with its run); the eliminations of §1 other than n2 (each with its source); B on iOS (`.handover` as WWDC22 and Apple's
reference give it, *CM* §6.2; the make-before-break fallback named). The verdict "theory does not pick one" stands.

## Resume

2026-12-21 16:57 UTC: read PR 587 at 86ee4cb6d and the evidence at the commits it names; next: findings into this file, FIX rows, line doc
2026-12-21 16:55 UTC: claimed. Next: the brief.

## Result
