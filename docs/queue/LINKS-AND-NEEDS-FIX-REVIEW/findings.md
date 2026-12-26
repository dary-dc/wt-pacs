# LINKS-AND-NEEDS-FIX-REVIEW: findings

Reviewed the fix on `claude/links-and-needs`, `0c1940c2f..7aa2cd56f` (PR 950, into `claude/controllers-by-spec` c83313226,
which the branch already contains), against `docs/queue/LINKS-AND-NEEDS-REVIEW/findings.md` B1–B3, m1–m6. Blind: session
EisHYbvo wrote neither the page (qn7anjgm), its review (PCYVR77S) nor the fix (p8ZX6WKa). 2026-12-26. Theory and sources
only; nothing timed.

## What was checked

* **Scope.** Four files: `links-and-needs.md`, the `link-conditions.md` handover row, `design.md` T1's line, the line doc's
  Controllers line. Every hunk of the page traces to B1–B3 or m1–m6; nothing else in the page or the product changed.
* **Sources fetched again 2026-12-26**, SHA-256 first 12 hex, all **match** the page's pins: Hassan et al. (authors' copy,
  `0080de099b43`), Huang 2013 (`a2aa1a745335`), Flach et al. (`88ff5f2c3903`), WireGuard (`b4cf398c21d0`),
  draft-ietf-ccwg-bbr-07 (`addbcf4b687b`). Every new quotation found verbatim (whitespace collapsed): Hassan §5.2's
  𝑇1/𝑇2 sentences, "41%", "∼59%", "completely halted", footnote 1, §1's "1.4× longer than 4G"; Huang's "periodically wakes
  up to check paging messages", "LTE supports DRX for both RRC CONNECTED and RRC IDLE modes", "regardless of the packet
  size ...", Table 2.1's "Tpi RRC IDLE DRX cycle 1.28s"; WireGuard's four phrases and its `mtu 1420`; Flach's seven;
  draft-07 A.17's step 4. `transport-conclusions.md` §3 *The idle radio*'s two quotes verbatim.
* **B1 closed.** Duration (preparation included) and the data's gap (𝑇2) are kept apart in §1, both tables, §3's
  persistent-congestion paragraph, the answer short and the plain prose; ~99 ms (D: 0.59 × 167) labelled an average NSA
  bound on the 5G leg; the period restated: an average handover under its 156 ms floor, only a long tail may reach it.
* **B2 closed.** No figure `controllers.md` corrected (463, 652, 6 MiB as the cap, 15.9 · 2.7 s, 4 ms, "2 % a round",
  < 2 ms) remains; each is a pointer to a section that exists and holds the corrected figure (§The specifications' 10 MB
  cap, §Our traffic's jump and random-loss rows, §BBRv3's per-ACK check in REFILL and UP).
* **B3 closed.** The wake is split by who sends first; the ask's case points to §3 *The idle radio*; the server-started
  case (paging, 1.28 + 0.26 ≈ 1.54 s) is labelled theory. "Our server starts no send after a quiet" holds: `WIRE.md`
  §An ask during a fill (the fill does not resume by itself), `adr/transport-idle-sessions.md` (keep-alive built, off by
  default, proposed at 20 s), and `server/src/transport/tuning.rs` defaults `keep_alive_interval_ms` to `None`. Property
  5's wake clause, §Only a measurement 3, `design.md` T1 and the plain prose's threats are corrected with it.
* **m1–m6 handled** as written: 2.48 s and "may" (m1); per packet, both families, 1.042× · 1.056×, 100 B → 1.72× (m2,
  derivations redone: 1 480 ÷ 1 420, 1 500 ÷ 1 420, (112 + 32 + 8 + 20) ÷ 100); A.17 labelled the draft's stated goal (m3);
  Flach's two bases and the relative drop (m4; Table 2 re-read: 2.0–6.8 % among lossy, 0.2–1.4 % overall); wired jitter
  "not known" (m5); the `link-conditions.md` row headed "HO duration, preparation included" (m6).
* **Checks.** `scripts/check_links.py` on 7aa2cd56f: 3 unresolved, the same 3 as on `claude/controllers-by-spec` c83313226.
  Line docs ≤ 12 288 B (`transport.md` exactly 12 288). `scripts/gate.sh --quick --no-browser` stops at its prerequisite
  (`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing in this container: `gate.log` here); CI did not run.

## Blockers

None.

## Minor (for the gathering row; no fix row)

* **n1. A 5G figure labelled LTE.** §3's persistent-congestion paragraph gives "~34–56 ms on LTE (§1, D)", and the fix's
  Result says "LTE comes out at ~34–56 ms". By §1's own derivation that is NSA 5G's gap estimated a second way (1.4 × LTE's
  24–40 ms interruption); LTE's own gap is the 24–40 ms of `link-conditions.md`. The conclusion stands (both under 156 ms).
  *Fix:* "~34–56 ms by the 1.4× route, and LTE's own 24–40 ms".
* **n2. §5.2's range left out.** §1 says the source gives the gap against LTE "only as a ratio" and quotes §1's 1.4×;
  §5.2 itself gives "NSA 5G leads to a higher 𝑇2 that is 1.4-5.4× compared to LTE" and "mmWave band incurs 42∼45 % larger
  𝑇2 time than low-band" (S). Over LTE's 24–40 ms, 5.4× is ~130–216 ms (D, review, two studies mixed), which straddles the
  156 ms floor: the "long tail" may be a class of handovers (an operator, a band) rather than a rare one. *Fix:* quote the
  range and that derivation beside the ~99 ms bound; the average's verdict is unchanged.
* **n3.** The answer short dropped "a handover" and "Wi-Fi" from its list of rate falls without a correction note (the
  threat table still lists the handover there). Wording only.

## Verdict

B1–B3 closed against their sources, m1–m6 handled, nothing else changed. Ready to merge: `claude/links-and-needs`,
`7aa2cd56f` (into `claude/controllers-by-spec`, at the coordinator's merge per §Merges). n1–n3 go to the row that gathers
minors.
