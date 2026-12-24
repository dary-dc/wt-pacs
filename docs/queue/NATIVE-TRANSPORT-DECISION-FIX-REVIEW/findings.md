# NATIVE-TRANSPORT-DECISION-FIX-REVIEW: findings

*Blind review, 2026-12-24, of `claude/native-transport-decision` `a241c0f99` (PR 823, draft into `claude/app-options`)
against `985f1eb9a`, `docs/queue/NATIVE-TRANSPORT-DECISION-REVIEW/findings.md` and the fix's brief with the
coordinator's (a)–(c). The reviewer wrote none of it. Nothing was built or run; the three fetched sources were fetched
again.*

**Verdict: one blocker, not ready.** B1 of the first review is closed, B2 half: the attack the brief puts first fails
on the page's own numbers. Fix row NATIVE-TRANSPORT-DECISION-FIX-2 and its review appended.

## What holds

* **Nothing else changed.** Two files, docs only: `docs/app/decision.md` (85 lines in, 45 out) and its pointer line in
  `docs/lines/app.md`. Every changed hunk answers B1, B2, m1–m3 or the coordinator's (a)–(c).
* **B1 closed.** Plain words, §4's iOS cell, §4's way back, §6 and the table say the page kept on iOS runs its decoders on
  one thread for good; owed item 3 and step 4's cheapest thing add the single-threaded decode time against Safari's;
  "No iPhone is at hand" in the plain words, §4 and the table. Checked: `ios-shell.md` line 149 says "either the relay
  or shared memory, not both" as quoted; `ad333f40f` ("client: a page not cross-origin isolated starts") is an ancestor
  of the branch; `isolation-need.md` finds no shipped threaded decoder ("`-msimd128` with no `-pthread`");
  `client/decode/av1-dav1d.js:16` opens with `d.threads ?? 1`. So "nothing is lost today" holds.
* **Its sources.** `client/transport/downloader.js:700–708` `networkChanged`, `cfg.networkChange` `"redial"` /
  `"recycle"`, on `change` at `:1068`, as stated. `network-change.md` §8 line 490: "when Chrome's `change` fires against
  it is not in the rows", as quoted; "two evenings" is the source's (line 481). *NM* §2 line 79 "nothing is probed
  first" and line 125 hold m3. m1's 2–7 % recomputed (49 / 2 668 = 1.8 %, 111 / 1 625 = 6.8 %). m2's "runners'
  behaviour only" added.
* **Refetched 2026-12-24 21:52 UTC.** `https://webkit.org/tracking-prevention/` sha256 `bf1b8606feb2`, the page's own: the
  sentence verbatim and "Network Information API" in its list. Bug 185697 "Implement Network Information API", status
  NEW, reported 2018-05-16 14:44:47 PDT. WWDC22 10078: the sentence verbatim ("To opt in, set the multipathServiceType
  property to .handover on your URLSession configuration, or on your NWParameters."); its sha256 is `6e46ca6cba73`, not
  the page's `6fddcaa76327` (n1).
* **The coordinator's (a)–(c).** Computers: "no product for a browser alone, on a computer either", their own question,
  in the plain words, §5 and the table; UDP-blocked networks moved out of the losses, "One check, owed item 6"; Safari's
  non-opt-in labelled *our reading*.
* **The merged tree.** `claude/app-options` `3c34c7426` is an ancestor of `a241c0f99`, so the merge is the branch's own
  tree: every line doc within 12 288 bytes (`docs/lines/app.md` 3 326), `scripts/check_links.py` 3 unresolved, the
  base's own three.

## Blocker

**B1. Android-first has a stated reason, but the page's own numbers leave Android's gain under a second if the dial
is fast, and the page neither says so nor says what that outcome leads to (the brief's first attack).**
The recommendation now rests Android-first on what Android has ("every piece documented … its phone is at hand and much
was run on it, and its first step needs no build"), and says of that first step only "if it is already fast, Android's
gain shrinks to mobile held up and the choice of network". The page puts numbers on that residue and does not add them:
`S` "at most about 0.2 s" (§1, network-change §8) and the handshake a ready connection skips, `T + 2.1R`, "0.20–0.57 s"
(*WA* §5.0, the page's own formula source). So with a fast dial a native re-dial on mobile held up gains about
`S + T + 2.1R` ≤ about 0.8 s over the browser's, plus the dial's delay over `D_os` (*derived*, one phone's `R`, `S`
conditional as m1 below); the choice of network has no number at all. Against that:
(a) the plain words still say "those are where an app can beat the browser by seconds", which on Android holds only if
the page's dial is slow by a second or more;
(b) the plain words say "an app's gain there is that dial's delay at most", the whole app's gain on Android, which the
next paragraph's "shrinks to mobile held up and the choice of network" contradicts (that is noticing's gain, as the
table row 1 says it);
(c) "on an iPhone an app's gain is the whole wait": a native re-dial still waits `D_os + R + X(F)` (§1's formulas), so
the gain is the wait less that;
(d) neither outcome of the first step is tied to a decision: if the dial is fast, is the Android part still built, and
why (the Rust part is shared with iOS, "Swift to Rust adds a binding", §4: Android as the place to build and try it
where a phone is at hand, which is a reason the page has the facts for but does not state), or is it not built; if
slow, build. The owner cannot read from the page what the cheapest next step would change.
*Fix:* in §1 and the plain words, give Android's gain past noticing as the derived bound with its fixture; state each
outcome of the dial's timing and what it leads to for building on Android, and if Android-first is kept when the dial
is fast, say that it is for building and trying the shared part where a phone is at hand, the gain being the iPhone's;
correct (b) and (c). Theory and derived, no run.

## Minors (for the gathering row)

* m1. `S` ≤ about 0.2 s is quoted in §1 and the plain words without the source's condition, "if mobile carries packets at
  the OS's move; that is not in the rows" (network-change §8, line 481).
* m2. "much was run on it" (plain words) against §1's narrower "the link and the browser's wait measured on a phone at
  hand, the shell run on an emulator": the plain words could say what ran on the phone.
* m3. *WA*'s row at line 155 still says the guard is "the owner's decision there stays open", stale since `ad333f40f`;
  the page's §4 now says so correctly, *WA* does not (not this row's file).
* n1. WWDC22 10078's page hashes differently on each fetch (`6e46ca6cba73` here); the sentence holds. A hash of the
  extracted sentence, or none, would let a rerun check it.

## For the owner, in plain words

The fix did what was asked: the page now says an iPhone app keeps our page on one decoder thread for good (harmless
today, a limit later) and that nothing about the iPhone can be decided without one, and it no longer counts a blocked
network or computers as losses. But on the question this review was told to press, why start with Android, the page's
own numbers say that if our page already reacts fast to Android's network-change signal, an Android app would gain
well under a second over the browser, while its summary still promises seconds. Starting on Android can still be right,
as the place to build and try the shared network part with a phone in hand, but the page should say that, and say what
each result of the cheap Android test means for building. One short correction row is appended.
