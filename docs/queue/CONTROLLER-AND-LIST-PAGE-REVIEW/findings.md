# CONTROLLER-AND-LIST-PAGE-REVIEW: findings

Blind (session PXgR2eFZ; the page is JRivkuV2's), 2026-12-26. Reviewed: `docs/queue/CONTROLLER-AND-LIST-PAGE/page.md` at
`270a89331` on `claude/work-ledger`, against its brief (the queue file's §CONTROLLER-AND-LIST-PAGE), its plan, and the
sources at the commits the page names: `links-and-needs.md` 7aa2cd56f (PR 950), `controllers.md` ac59e1f0f (PR 941) and
b7ebe7a2f (PR 955), `controllers-in-code.md` 212c61e99 (PR 939), PR 959's body at 50aacdd88, `list-every-gesture.md`
f3e08467f (PR 951), `list-with-a-bound.md` 359e7e706 (PR 891), `candidate-on-a-relay.md` 75e913092 (PR 963), and the
status files on the ledger. Each PR's head today is the commit the page cites.

**Holds.** The brief's four parts are there, and the owner's paragraph. Every number of §1 *The links*, of the
controllers' table, of the drawn jump's 914 · 255–346 · 189 ms, of PR 959's ratios (0.27–0.39 and 0.59–0.67 inverted to
2.6–3.7× and 1.5–1.7×; 3.1 s = 16.8 Mb ÷ 5.5 Mbit/s), of §2's ten table rows (each cell against `list-every-gesture.md`
§3's first table), of the upstream cost (77 kbit/s, 30 %, 32 %), of LIST-BOUNDED-TRIAL's Result (0.950, 0.38×, 0.68×,
5 ms against 32–128) and of §3's corrections was found in its source with the label the page gives, except where named
below. LIST-BOUNDED-TRIAL is rightly marked not reviewed: its review ended at 11:48, after the page began (11:43).

## Blockers

* **B1. Two rows the page calls open were done and reviewed before it began.**
  * RUST-CLIENT-UNDER-CUBIC: the page (§1, last bullet) says it "has not run". It ended done 10:38 and its review ended
    10:44, no blocker, ready to merge `claude/rust-client-under-cubic` fc11fee61 (PR 982): under `cubic-restart` a frame
    asked alone reaches the Rust client without the ~30 ms steps (decode off 40.4 / 16.5 / 13.4 ms for `bbr` /
    `bbr-bound` / `cubic-restart`, visits in steps 4 / 0 / 0 of 5; measured, one CI runner's Android emulator, loopback,
    nothing about a phone). The Result's "not run" list repeats it.
  * The candidate's tests K1–K4: the page says "Tests K1–K4 decide it against `cubic-restart`", as if to come.
    CONTROLLER-TESTS (K1, K2; PR 964) was reviewed ready to merge at 06:11 and CONTROLLER-CANDIDATE-TESTS (K3) at 07:59:
    **K3 is missed** (at iid 1 % the candidate fills in 4 629 ms, 3.30× the lossless 1 404 ms against a 1.5 bound; the
    50 Mbit/s policer 4.04 % against 3 %), so no K4 is owed and `cubic-restart` stays (measured; one 4-core container,
    ceiling ~41 Mbit/s, userspace relay without CoDel, no phone).
  * Each is a reviewed result the brief asks the page to carry. Their absence also makes a sentence wrong: "at 1 in
    100 it gained nothing" (from the relay page) is beside K3's median at iid 1 %, the candidate 4 629 ms against
    `cubic-restart`'s 10 900 ms, four of six visits ahead and two at C's pace; decision 3's "if nothing: … gaining
    nothing at 1 in 100 lost" rests on it. Both readings are measured on different rigs; the page must give both, each with
    its fixture, and say K3's rule, not the gain, decided. K1–K2's bytes (`bbr` sent 1.07–1.73× `cubic-restart`'s behind
    100 ms queues, `cubic-restart` 1.17–1.19× `bbr`'s behind 725 ms; measured) belong in §1's "what gets worse" or beside it.

* **B2. Decision 4 says the opposite of its source.** "May a frame the server has begun pause behind a newer want? The
  model says it should not: leaving it where it was ties today …; *Recommended: leave a begun frame where it was*."
  `list-every-gesture.md` §8 counts "not raised" (leaving it where it was) as one of the rules under which a begun frame
  **may** pause ("if a begun frame may pause (raised, or not raised): **rejected**"), and §6 says "Whether a begun frame may
  pause is the owner's question (`write-ahead.md`); a run settles which (§7, cell 3)". So the model does not say it should
  not; and the recommendation, as worded, answers "yes, it may pause". The source's own tie-break (§7: "If the two repairs
  tie, not raised is the one with less code") may be quoted as the provisional recommendation, with what follows from it:
  under not raised, the list less what is arriving stays rejected (§8). A new claim in the decision list, so a blocker.

## Majors

* **M1. "What gets worse with it (from PR 959's own list)" drops two of the list's items**, the largest first: "a fill under
  random loss (5.0 · 15.9 · 50.1 s at 0.01 · 0.1 · 1 % against 2.7 s, derived, the cellular median)" and "a fresh
  session's first flight 12 000 B instead of 240 000 B (`bbr`'s start beat a warm nginx by 39 % on one 120 ms rig,
  measured)". Called PR 959's own list, it must be all of it; decision 1 rests on it.
* **M2. The "deprecated" quote is linked to the wrong PR.** The page: "Its maintainers call it "deprecated" (source, quinn
  PR 2481)". `controllers-in-code.md` §4: "The current BBR implementation is deprecated." (a maintainer, **PR 3014**,
  2026-11-20); PR 2481 is the BBRv3 draft. Link PR 3014 (whole URL), or quote `mod.rs:19`'s "Experimental! Use at your own
  risk." beside it.

## Minors (for the gathering row; fixed with the above if the fixer likes)

* **m1.** The drawing's first case puts "500–725 ms" in the tower's queue and 914 ms after it; the source's 914 ms is behind
  "the buffer's 725 ms top" (`controllers.md` §The shapes, the jump row). Write 725 ms there. Its third case puts BBR and
  Copa at 189 ms: BBR's is 189 only pacer-bound, 215 ms window-bound (the same row); say so.
* **m2.** "BBRv3's speed lost at 1 %: a rough model 20–25 %" is not on `controllers.md`: it is the packet model of
  CONTROLLERS-BY-THEIR-SPEC-FIX-REVIEW and FIX-2-REVIEW (`docs/queue/CONTROLLERS-BY-THEIR-SPEC-FIX-2-REVIEW/findings.md`).
  Name that as its source.
* **m3.** Decision 2 asks to merge PR 941, 950, 955, 939 and also 972 then 975; PR 975's body says it "replaces the single
  PRs" and it also carries 935, 960, 962, 963 and 964 (CONTROLLER-STUDIES-GATHER-REVIEW). Say it is one or the other, and
  that 975 brings the lab candidate (963) and K1–K2 (964) with it.
* **m4.** §2's table leaves out the turn (0 · 0 for every message, but the whole list lands 0 frames for nothing against
  ships' 0, not raised 1) and the short jump back (4.25 · 7, 1.25 · 5, 21.25 · 25, 1.25 · 5), both named in the gesture
  brief; "short jump ahead" alone reads as the only short jump.
* **m5.** LIST-BOUNDED-TRIAL's review has since ended (11:48): no change to the verdict; B1 (the first picture's lead is the
  rig's), M1 (B ran as A4 plus the bound). A dated line saying so, since the page will be read after.
* **m6.** The controllers' table cell "random loss under 1 %: slows on every loss" softens the source's "collapses"
  (NewReno) and "= NewReno at our RTTs" (CUBIC); copy the source's words.

## Not checked here

The official links were not fetched from this container; their form (whole URLs, official hosts) was read and is right.
