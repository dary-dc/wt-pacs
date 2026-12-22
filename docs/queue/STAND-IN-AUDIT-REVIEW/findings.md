# STAND-IN-AUDIT-REVIEW: findings

*Blind review, 2026-12-22, of `docs/queue/STAND-IN-AUDIT/page.md` at `e071ad929` against its brief
(`docs/queue-measure-2026-12-22.md` §STAND-IN-AUDIT) and §Reviews. A paper review: nothing was run, as the audit ran
nothing.*

## What was checked

* **The brief.** Scope (the three design pages and the last three queues), per case what the stand-in lacks, whether
  theory turns the verdict, the cheapest real run; ranked; at most ten (nine given); no run. All present.
* **Every quote, verbatim, at the commit or branch it names** (`git show` and `grep -F`): `stream-shape.md` §Adopted (four
  quotes, "240 000 bytes" included), `transport-conclusions.md` §1 (*Congestive*, *Exogenous*, "30–100×") and §9 item 3,
  `transport/design.md` (§Open's "9 of 10 pairs", "does not migrate", T6's "3–5 % … (**source**, 2016)", Gaps' "GitHub's
  datacenters", §Decided's `cubic-restart` row), `client/design.md` ("83 % of the fill", the 2026-11-11 row),
  `defaults.md` (`decoders`, `redialMs`/`tries`, `dialMs`, `--initial-window-bytes`, `--initial-rtt-ms`),
  `exact-frames-under-loss.md` on `claude/htj2k-transports`, the KEEP-AHEAD-DEPTH, SENT-BYTES and JUMP-WAIT briefs, and the
  Results of SHORT-TRANSFER-GAP-FIX, RELAY-HOP-COST-FIX, PORT-CHANGE-IPV6, EMULATOR-PILOT-FIX, ROOTLESS-PUBLISH-DROPS,
  NATIVE-SWITCH-EMULATED-FIX, HTJ2K-TRANSPORTS-RUN-FIX. **Every one is found as quoted.**
* **F1** against `tuning.rs` at `aa8e4958e`: `Congestion::Bbr` is `#[default]`; `factory` calls `initial_window` only
  `if let Some(v)`; so under the default the window is `BbrConfig::default()`'s. Holds (the 240 000 figure is
  `stream-shape.md`'s; quinn's source was not in this container). **F2** holds: `transport/design.md` line 50 and
  `client/design.md` line 96 still name `cubic-restart` the default.
* **Figures** (derived, recomputed): 40 × 41 MB = 1.64 GB; 4.2–4.5 GB ÷ 88 opens = 48–51 MB an open. Both hold.
* **Labels and the public-repo rule:** every verdict marked theory or derived; no private name or host.

## Blocker

**B1. The ranking breaks the page's own rule.** The page states: "First what ships as a default, then open decisions;
within each, whether theory says the stand-in's gap can turn the verdict; ties broken by the cheaper real run." Read by
its own *decision* column, the shipped defaults are 1 (`bbr`), 5 (pacing on; the initial window), 6 (`decoders`) and 9
(the keep-ahead order, decided 12-18); 3 touches one (K = 0) — and the open decisions are 2, 4, 7, 8. The rule then gives
1, 5, 6 (3), 9 before 2, 4, 7, 8; the page puts 2, 3 and 4 above 5 and 6. The list is the deliverable and its plain-words
summary names the top three, so the owner would be told the next two after `bbr` are the relay's queue and the silence,
where the stated rule says pacing and `decoders`. Either order may be the better one; the page must say which rule it
used and follow it. *Fix:* restate the rule as applied (with its reason) or reorder by the stated one; renumber; the
plain-words section follows the corrected top three.

## Minor (none blocks)

* **m1.** Case 1's "about 1.6 GB" counts the 20 Wi-Fi fills; the mobile data is about half, 0.8 GB (derived). Say which.
* **m2.** Case 2 says JUMP-WAIT "quotes the jump, 1.8 to 3.9 s, as what a reader waits"; the brief says it "shows in 1.8 to
  3.9 s on our client" on the rig. The stand-in point holds (its rule proposes a product change from a harness number),
  but the quote is stronger than the source.
* **m3.** Missed: `client/design.md` §Decided 2026-12-05, the native pack (the copy out of the decoder), "decided on a
  cloud host"; §Open names the phone's cell. A release decision on a desktop stand-in for a phone; theory (fewer passes
  over memory) says unlikely to turn, and its own page names the gap, so it belongs at least under *Already said by their
  own pages*. Likewise `optimizeForLatency` (`defaults.md`, measured on desktop dav1d); the phone uses the same software
  path (`hardwareAcceleration` `prefer-software`), so unlikely to turn.
* **m4.** Case 5: "T2 itself is moot under `bbr`" holds for the window, not for `--initial-rtt-ms`, which is T2's other half
  and is the quote the case cites. F1 also applies to `transport-conclusions.md` §9 item 3 ("the default is quinn's
  12 000"), not only `defaults.md`.
* **m5.** Several quotes are from rows' Results in their status files (SHORT-TRANSFER-GAP-FIX, RELAY-HOP-COST-FIX,
  EMULATOR-PILOT-FIX), not the evidence pages *What was read* lists; name those status files there.

## Verdict

One blocker (B1); the content (each case, its sources, F1, F2) stands. STAND-IN-AUDIT-FIX and its review appended.

## For the owner, in plain words

The audit read its sources correctly: every quote and number checks out, and its two side findings (the default
initial window is not what the tables say, and two design pages still name the old controller as default) are right.
What is wrong is the order. The page says it puts shipped defaults first, but it ranks two open questions above the
pacing and decoder defaults, so its "top three" is not the one its own rule gives. A short fix makes the order and the
rule agree.
