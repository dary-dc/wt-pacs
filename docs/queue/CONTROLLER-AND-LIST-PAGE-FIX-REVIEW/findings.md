# CONTROLLER-AND-LIST-PAGE-FIX-REVIEW: findings

Blind (session gxUk5v8n; the page is JRivkuV2's, the review PXgR2eFZ's, the fix vVpB1WKB's), 2026-12-26. Reviewed: the fix
`c75b47e76` on `claude/work-ledger` (`docs/queue/CONTROLLER-AND-LIST-PAGE/page.md` and one line of
`docs/queue/CONTROLLER-AND-LIST-PAGE.md`), against `docs/queue/CONTROLLER-AND-LIST-PAGE-REVIEW/findings.md` and each source at
the commit the page names: PR 959's body (head `50aacdd88`), `controller-tests.md` at `e526f0f5a` (PR 973), the status files
of CONTROLLER-TESTS, CONTROLLER-TESTS-FIX-REVIEW, CONTROLLER-CANDIDATE-TESTS(-REVIEW), RUST-CLIENT-UNDER-CUBIC(-REVIEW) and
LIST-BOUNDED-TRIAL-REVIEW, `candidate-on-a-relay.md` §4–§5 at `75e913092`, `controllers-in-code.md` at `212c61e99`,
`controllers.md` at `b7ebe7a2f`, `links-and-needs.md` §3 at `7aa2cd56f`, `list-every-gesture.md` §3, §6–§8 at `f3e08467f`,
PR 975's body, `CONTROLLERS-BY-THEIR-SPEC-FIX-2-REVIEW/findings.md`. Every PR's head today is the commit cited.

## Each finding, against its source

* **B1 closed.** RUST-CLIENT-UNDER-CUBIC: 40.4 / 16.5 / 13.4 ms, 4 / 0 / 0 of 5, decode on 33.6 against 39.2 ms, the emulator,
  loopback and 256 KiB socket, ready at `fc11fee61`: all as its Result and its review's. K1–K2: ×1.13 and ×1.00, ×2.24 and ×1.69,
  bytes 1.07–1.73× / 1.17–1.19× / DEEP18 1.81×, 12.2 against 1.6 s with ×7.6 a lower bound, 0.1 % a bound at the ceiling,
  ready at `624044379`: as CONTROLLER-TESTS's corrected Result and its fix review. K3: 4 629 · 10 900 · 1 440 ms, four of six
  at 2.7–5.4 s, 3.30× of 1 404 against 1.5, 4.04 % against 3 % (C 4.10 %), 1.09×, 1.84 %, 0.99 · 1.03, no K4, sitting C runs
  C alone, its rig (103 Mbit/s, 13 ms one way: `controller-tests.md` lines 39, 76): as its Result and review. The relay
  reading (20 Mbit/s, 50 ms, 50-packet tail-drop, 30 s dwell, 4 vCPU, 3.08 against 2.71, ×1.14, the explanation written
  after the run began) is §4–§5 of `candidate-on-a-relay.md`. Decision 3 is restated on both; the Result's not-run list
  corrected in the status file.
* **B2 closed.** Decision 4 now quotes §6 ("Whether a begun frame may pause is the owner's question … a run settles which")
  and §7's tie-break verbatim, and gives §8's consequence verbatim; not raised's "a begun frame may still pause" follows from
  §8's "(raised, or not raised)". The recommendation is marked provisional.
* **M1 closed.** All six items of PR 959's "What gets worse", in its order and labels; the third gains the inversion
  (0.27–0.39, 0.59–0.67), which the first review had already checked.
* **M2 closed.** "The current BBR implementation is deprecated." (PR 3014, 2026-11-20) and `mod.rs:19`'s "Experimental! Use
  at your own risk." are `controllers-in-code.md`'s words (lines 35, 246, 273); the link is whole.
* **m1–m6 closed.** 725 ms top and BBR's 215 window-bound / 189 pacer-bound (`controllers.md` line 373); the 20–25 % model's
  source named (FIX-2-REVIEW findings line 25); decision 2 one way or the other, PR 975's list (it carries 965 as well,
  rightly added); short jump back and turn rows and the turn's 0/0/13/1 and not raised's 0 → 1 (§3 table, §6); the m5 line
  matches LIST-BOUNDED-TRIAL-REVIEW's Result; "collapses" and "= NewReno at our RTTs" (`links-and-needs.md` line 268).

**Nothing else changed**: every hunk of `c75b47e76` is one of the findings' answers or the dated note naming them; the owner's
paragraph gains two sentences carrying B1. No new claim found.

## Minors (none blocks; for the gathering row)

* **n1.** K1–K2's "behind recorded 725 ms buffers its jump is ×2.24 and ×1.69" sits under "Measured"; CONTROLLER-TESTS's
  Result marks that reading "(read, nothing registered)". Carry the label.
* **n2.** Decision 4's "finished … adds code (§6)" drops the source's **theory** label; "So here it did gain" (K3 rig) is the
  fixer's reading of measured medians, unlabelled.
* **n3.** After m5's line, two sentences are stale: decision 5's "decide after LIST-BOUNDED-TRIAL's review" (it has ended)
  and the owner's paragraph's "The lab trial of the list, not yet reviewed".

## Not checked here

The official links were not fetched; the quinn PR pages refuse this container (as the page says).

ready: claude/work-ledger, c75b47e76
