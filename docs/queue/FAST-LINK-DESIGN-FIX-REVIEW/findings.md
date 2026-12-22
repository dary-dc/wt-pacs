# FAST-LINK-DESIGN-FIX-REVIEW: findings

Blind review, 2026-12-22, of `claude/fast-link-design` at `568ff31cb` (draft PR 625 into `claude/release-v0`), the fix
of `docs/queue/FAST-LINK-DESIGN-REVIEW/findings.md` against `667a42e17`. Reviewer `d71MVvng`; the fix is `7A1AzNds`'s,
the work `vgNCJRix`'s. Theory only: nothing run on a host, nothing measured.

**Verdict: no blocker; every finding closed; nothing else changed. Ready to merge: `claude/fast-link-design`, `568ff31cb`.**

## Reruns (in this container, Python 3)

* `python3 lab/fast-link/floors.py` reproduces `floors.txt` byte for byte; `floors_test.py`: 15 passed.
* Every cell of the page's §2 table (9 rows × 4 arms × ceiling, F, J, G) equals `floors.txt` (script, 0 mismatches).
* The fit against PR 603 §11's clean medians at 1 500-byte packets: ×0.972–1.033, as the page's "−3 % to +3 %".
* Mutants redone, each one edit to `floors.py` in a scratch copy: all 20 the page lists killed, and the review's 15
  (same set plus doubling ×4); eight more of this review's killed (WT's bytes ahead zero, TCP's payload 1 420, TCP's
  initial window 12 000, WS's or H2's round trips to the first byte one fewer, Linux's buffer 8 MiB, F without its
  setup round trips). One new survivor: n2.
* Gate `--quick --no-browser` stops at the WASM prerequisite (not built in this container), as for the work and its
  first review: `docs/queue/FAST-LINK-DESIGN-FIX-REVIEW/gate.log`; comment budget ok.

## The findings

* **B1 closed.** P2 and P3 are now predictions the model makes: each arm's F from its own measured receive cost
  (check 2, one machine) through `floors.py WT=<ms> …`, refuted outside ×0.85–1.15 (labelled assumed, with its reason);
  the outcomes keyed to the measured rates. Recomputed: with TCP at 900 the TCP arms reach ≤ ×0.95 of WT's F at both
  short cells while QUIC's rate is under 625–755 Mbit/s (worst: WS at 40 ms, WT at 2 round trips), at 5 ms alone up to
  825–845: the page's "~630" and "~830" hold. P3's H3 ÷ WT is ×1.037–1.092 across both receive ends and WT's 2–2.5,
  reported, not tested, inside the band. A measured cost replaces the range (`table()`; tested, and mutated).
* **M1 closed.** Each receive rate names its machine (§2 inputs, §3, `transport/design.md`, §6: "its TCP speed was
  never measured").
* **M2 closed.** The exact series' decode is in §2's inputs with `link-profiles.md` §2 quoted verbatim (line 130); §2
  scopes the 1 Gbit/s floors to the last byte; §4 argues no painted exact-series visit at 1 Gbit/s; §6 says "last byte".
* **M3 closed.** Seven tests added (receive path at 1000 · 5 and 40, quinn's window at 1000 · 150, G, WT's 2–2.5, the
  TCP lead, a measured cost); the five survivors now killed; the 20 mutants listed in §5.
* **m1 closed.** `ARCHITECTURE.md` §The session open quoted verbatim (lines 1416–1417, 1431); WT as 2–2.5 (n3).
* **m2 closed.** `PAYLOAD` per transport (QUIC 1 420, TCP 1 448) of 1 538 B, the relay check at 1 500 B.
* **m3 closed.** "a fit, not a check" in §2 and in the test's claim.
* **m4 closed, to 0.01** (n1).
* **Nothing else changed.** `git diff 667a42e17 568ff31cb`: the page (every changed line traces to a finding or to
  `floors.txt`'s regenerated numbers), `floors.py`, `floors.txt`, `floors_test.py`, one *Open* line of
  `transport/design.md`, the line doc.

## Nits (none blocks; for whoever next touches the page)

* **n1.** Two ratio ends off by 0.01 against the model: §3's H2 at 1000 · 5 is ×0.56–0.93 (0.5645 at 478 and 2.5 round
  trips), the page ×0.57; WS at 1000 · 40 is ×0.80–1.06 (0.8048), the page ×0.81.
* **n2.** A surviving mutant: slow start stopping at twice the ceiling × the round trip (`w < per_s * rtt * 2`) passes
  every test, though it moves F at 1000 · 150. A test pinning one F where the ramp binds would kill it.
* **n3.** WT's 2–2.5 round trips to the first byte is labelled derived but its arithmetic is not written: the session's
  2.1–2.5, one for the ask, less the 1.06–1.52 the opening ask saves gives ~2.0–2.4 by matched ends.
* The line doc on `claude/fast-link-design` is left as the fix wrote it: a review that changes nothing adds no commit to
  the branch it passes.
