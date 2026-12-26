# LINKS-AND-NEEDS-REVIEW: findings

Reviewed `docs/transport/links-and-needs.md` and its in-place edits on `claude/links-and-needs` f8fd30ad0 (PR 950, into
`claude/controllers-by-spec` 4810db5c8), blind (session PCYVR77S; the page's writer was qn7anjgm), 2026-12-26. Theory and
sources only; nothing timed.

## What was checked

* **Scope.** The branch changes five files: the page, three rows and a source note in `link-conditions.md`, a pointer in
  `controllers.md`, a line in `design.md` T1, the line doc. Nothing outside the brief. Scratch merge onto
  `claude/controllers-by-spec` 4810db5c8: no conflict; every line doc ≤ 12 288 B; `scripts/check_links.py` 3 unresolved, the
  same 3 on the base. Gate not run (docs only; wasm-pack absent in this container); CI did not run.
* **Sources re-fetched 2026-12-26**, SHA-256 first 12 hex against the page's and `controllers.md`'s pins: RFC 3819, 7661,
  8290, 9000, 9002, 9438, draft-ietf-ccwg-bbr-07, Copa, Sprout, Ending the Anomaly, WireGuard, Hassan et al., Huang 2013,
  Flach et al. **match**. Mishra et al.: the copy fetched (`www.cs.umd.edu/~waa/pubs/handoff-lat-acm.pdf`, `1fbf0758398f`) is
  a different file from the page's `a5d13362cf17`; its three quotes are in it verbatim. Narayanan et al. (arXiv 1909.07532v3):
  arXiv served this container an HTML page, so its §4 quote was **not** re-checked.
* **Quotations.** Every quoted phrase found verbatim in its source (28 checked), section numbers right (RFC 9000's 1200 B is
  §14.1, also §8.2.1). Table figures read again: Flach Table 2 (20.4–28.2 %, non-policed 1.0–4.1 %), Hassan §5.1–5.2 (0.6,
  0.4, 0.9, 0.13 km; 76, 167, 110 ms), Huang Table 2.1 (Ti 100 ms, Tps 20 ms, Tpl 40 ms, Ttail 11.576 s, Tpro 260.1 ms),
  Sprout's table (CUBIC 25 s, CUBIC-CoDel 0.50 s, Sprout 0.32 s).
* **Derivations redone (D, review)**: 1 467 ÷ 167 = 8.8; 400 m ÷ 1.4 m/s = 286 s, ÷ 13.9 m/s = 29 s; 250 kB at 103 Mbit/s +
  26 ms = 45 ms, + 260 = 305; 2.1 MB: 189, 449; RFC 9002 §7.6.1 at 26 ms: (26 + 1 + 25) × 3 = 156, (26 + 52 + 25) × 3 = 309;
  1 500 ÷ 1 420 = 1.056; 50 × 103 = 5.15 Gbit/s; k = 1.25: 6.5 ms; ×4 fall: 1.25 × 335 kB = 419 kB, ÷ 3.22 MB/s = 130 ms,
  − 26 = 104 ms; 463 + 189 = 652. All reproduce. The brief's (1)–(3), the seven needs in order, CUBIC apart, the least set,
  three measurement-only facts and the plain prose are all there.

## Blockers

**B1. A handover's duration is read as its gap.** The page's "a 76–167 ms gap" (threat table), its one new theory (a 167 ms
NSA handover "falls inside" QUIC's 156–309 ms persistent-congestion period, so "NewReno and CUBIC would return to the
2-packet minimum") and the plain prose's handover rest on Hassan et al.'s *HO duration*. The source splits that duration
into "(i) preparation stage (𝑇1) during which the carrier decides a new cell for HO, and (ii) execution stage (𝑇2) in which
the actual HO is performed and the UE connects to a new cell"; 𝑇1 "accounts for 41% of the overall HO duration in NSA 5G",
and data keeps flowing on the old cell during it (S, §5.2). What the source gives for the data's gap is relative: "a
longer dataplane interruption time (1.4× longer than 4G)" (S). So the gap is at most 𝑇2, ~0.59 × 167 ≈ 99 ms (D, review,
an upper bound: 𝑇2 is the whole execution, not its interruption), and against `link-conditions.md`'s LTE interruption of
24–40 ms, 1.4× is ~34–56 ms (D, review, mixing two studies). Both are under the period's 156 ms floor at an awake cellular
RTT: by the sources read, a handover does **not** reach persistent congestion, unless one runs long ("occasionally > 100
ms", Gimenez, in `link-conditions.md`) at a small rttvar. *Fix:* call Hassan's figure the handover's duration with its
preparation; give the gap as the bound above with its labels; restate the persistent-congestion theory as "only a long
tail of handovers", and the table row, the controller table's handover row, the plain prose and the Result's headline with
it. The `link-conditions.md` row says "HO duration, preparation included".

**B2. Figures copied from `controllers.md` that its review has found wrong.** The page copies, rather than points to,
463 ms ("fills it (463 ms, D)", §CUBIC on wireless), 652 against 189 ms, "Chromium's 6 MiB is what makes 463 ms the
ceiling", 15.9 against 2.7 s, HyStart++'s "4 ms exit", and BBRv3's "2 % a round". `docs/queue/CONTROLLERS-BY-THEIR-SPEC-REVIEW/findings.md`
B1 (the cap is min(Chromium's connection window, quinn's send window), not a stream's credit: 500–725 ms and 914 ms at the
median), B2 (HyStart++'s CSS leaves ≥ 66 ms, not ~4) and B3 (BBRv3's loss check is per ACK, not once a round) change each.
*Fix:* after CONTROLLERS-BY-THEIR-SPEC-FIX, point to the corrected `controllers.md` places instead of copying their numbers
(the page's own rule, its line 5), and keep only what this page adds.

**B3. The radio's wake is put on the controller, against what was measured here.** The page says the promotion "inflates
that round trip's sample; it is not congestion", makes "not take the inflated sample as congestion" a must in the threat
table and property 5 of the least set, and counts the wake among the three threats in the plain prose. But
`transport-conclusions.md` §3 *The idle radio* (M, relay emulation of one radio's idle state, 2026-10-01): "The hold delays
the client's ask, so the inflated round-trip sample lands on the client; the server, which sends the frame, takes none",
and "The promotion costs P, once, and nothing else; a wake sent L ahead takes L off it, and a keep-alive at ≤ S keeps it
off the ask." On an ask the reader starts, no controller sees or can remove the ~260 ms: it is a wake's or a keep-alive's
to take off (that section), not a controller property. What the page leaves out is the other direction: a send the
**server** starts after a quiet reaches an idle LTE radio by paging, whose "RRC IDLE DRX cycle" is 1.28 s (S, Huang 2013
Table 2.1), and there the server's controller does take the inflated sample (theory). *Fix:* split the wake by who sends
first; point to §3 *The idle radio* for the ask; drop "no reading of the radio's wake as congestion" from property 5 unless
the server-started case is meant, and say which of our sends is server-started (if any: the keep-alive, a fill resumed
after a read); correct the plain prose's "three worst threats" (the wake is not a controller's) and §Only a measurement 3.

## Minor

* **m1.** Persistent congestion at a loaded 0.8 s RTT is (800 + 1 + 25) × 3 = 2.48 s, not "≥ 2.5 s" (rttvar 0); and "falls
  inside it ... would return" should be "may", since 167 ms is under the period's 309 ms top (folded into B1).
* **m2.** WireGuard's 1.056× is the full-packet, IPv6-outer case. A transport data message is 16 B of header, the packet
  padded to 16 B, and a 16 B tag (S, the paper §5.4.6), so 32–47 B + UDP 8 + IP 20 or 40 a packet: 1 480 ÷ 1 420 = 1.042×
  over IPv4 (D, review), more on small packets. Say per packet, both families.
* **m3.** BBRv3's policer cell quotes draft-07 A.17, which is a test procedure ("4. Ensure BBR eventually reaches a stable
  operating point ...", S), not a result. Label it the draft's stated goal, not evidence of behaviour.
* **m4.** Flach et al.: "up to 7% of connections" is the abstract's word; Table 2's base is "lossy transmissions" (2–7 %) and
  0.2–1.4 % overall; and "loss rates to drop by 10 – 20%" is relative. Say both bases.
* **m5.** Wired access has no jitter cell; the brief asks each field: "not known" or a figure.
* **m6.** The `link-conditions.md` handover row heads its figure as "average 76 ms LTE, ..." under *variation*; as B1.

## Verdict

Three blockers, all in the page's theory and its sources' reading; the frame (links × needs, the least set, the three
measurements) stands, and none of B1–B3 removes a property from the least set except property 5's wake clause.
LINKS-AND-NEEDS-FIX and LINKS-AND-NEEDS-FIX-REVIEW appended to `docs/queue-measure-2026-12-22.md`. Not ready to merge.
