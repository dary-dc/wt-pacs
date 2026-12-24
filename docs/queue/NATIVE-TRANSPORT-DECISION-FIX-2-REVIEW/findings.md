# NATIVE-TRANSPORT-DECISION-FIX-2-REVIEW: findings

*Blind review, 2026-12-24, of `claude/native-transport-decision` `1210eabca` (PR 823, draft into `claude/app-options`)
against `a241c0f99`, `docs/queue/NATIVE-TRANSPORT-DECISION-FIX-REVIEW/findings.md` B1 and the fix's brief. The reviewer
wrote none of it. Docs only; nothing built or run. The branch's tip `08b7191b8` (decision §7, what native removes) is
SIMPLIFY-AT-NATIVE's, not this fix's, and is not reviewed here.*

**Verdict: no blocker. Ready to merge: `claude/native-transport-decision`, `1210eabca`.**

## What holds

* **The first attack: each outcome of the dial's timing now leads somewhere.** The recommendation: "If it is slow, the
  Android part is built for Android's own gain, that delay and up to 0.8 seconds more. If it is fast, Android's own gain
  is under 0.8 seconds and the choice of network, and the Android part is built only as the place to build and try the
  network part's Rust, shared with the iPhone, with a phone in hand: the gain it is built for is then the iPhone's."
  The same split, in step, in §1 ("The dial's timing decides why it is built", labelled *our reading*), the table's
  row 1 and its cheapest thing, and owed item 4. No sentence left that contradicts it.
* **The bound recomputed** (*derived*, from *WA* §5.0 at `1210eabca`: `T` 2–3 `R`, the dial `2.1R`, `R` 49–111 ms on one
  S23's mobile path): `T + 2.1R` = 4.1 × 49 ms = 0.20 s to 5.1 × 111 ms = 0.57 s, as stated; with `S` ≤ about 0.2 s,
  0.77 s, "under about 0.8 s". The subtraction is right: the browser's re-dial `S + D + T + 2.1R + R + X(F)` less a ready
  native connection's `D_os + R + X(F)` (mobile held up, `S_b` = 0, *NM* §4) leaves `S + T + 2.1R` plus the dial's
  delay over `D_os`.
* **The prior B1's (a)–(c) corrected.** (a) "by seconds" is gone; "seconds only if the dial is slow". (b) "an app's gain
  there is that dial's delay at most" is gone from the plain words; §1's "native noticing on Android gains that dial's
  delay at most" stays, rightly, as noticing's. (c) iOS: "the whole wait less what the app's own reconnect still takes",
  and §1 "less a ready native connection's `D_os + R + X(F)`".
* **Its minors.** m1: `S`'s condition, "if mobile carries packets at the OS's move; that is not in the rows", quoted in §1
  and said in the plain words. m2: "the link inside the app and the browser's wait were measured on it" holds
  (*WA* l.398, `local-link-cost.md` §6, one S23, the probe app; the browser's wait, candidate-discovery §1).
* **Nothing else changed.** `a241c0f99..1210eabca`: `docs/app/decision.md` (27 in, 12 out) and one line of
  `docs/lines/app.md`; every hunk answers B1, m1 or m2.
* **The merged tree.** `claude/app-options` `3c34c7426` is an ancestor of `1210eabca`, so the merge is the branch's own
  tree: every line doc within 12 288 bytes (`docs/lines/app.md` 3 427); `scripts/check_links.py` 3 unresolved, the base's
  own three.

## Minors (for the gathering row)

* m1. With the dial fast, the Android part is built "for the iPhone's gain" while "until then iOS is undecided": the page
  does not say whether that build waits on the iPhone's answer or goes ahead to de-risk the shared part before it. One
  clause.
* m2. The plain words' "a handshake of 0.20 to 0.57 seconds" is `T + 2.1R`, the transport file's fetch and the handshake.
* m3. The plain words' iOS reconnect, "one round trip and the picture in flight sent again", leaves out the OS's own
  notice, `D_os`, which §1 keeps.
* n1. §1 credits `D_os` to "*WA* §5.0's terms"; §5.0 defines `D`; `D_os` is *NM* §3's (and *WA* §5.12's).

## For the owner, in plain words

The correction does what was asked. The page now says that if our web page already reacts fast to Android's
network-change signal, an Android app would gain under a second over the browser (about 0.2 s for the phone's own
switch and 0.2 to 0.6 s for the reconnect's setup), and that this would make Android the place to build and try the
shared network code with a phone in hand rather than a gain of its own; if the page reacts slowly, the Android app is
worth building for Android's own sake. The numbers recompute. One open point remains small: in the fast case, the page
does not say whether to build Android before an iPhone is available to decide iOS. Nothing blocks the merge.
