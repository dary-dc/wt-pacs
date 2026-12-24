# SWITCHES-HOW-OFTEN-REVIEW: findings

Blind review (this session wrote none of SWITCHES-HOW-OFTEN) of PR 762, `claude/switch-cases` at `6bf157237`
(`docs/native/evidence/switches-how-often.md`, *HO* below, and its one-line changes to `switch-cases.md`, `design.md`,
`docs/lines/native.md`), against `claude/native-first-version`, 2026-12-24. The work is sources and *derived* numbers:
nothing built or run, so §Reviews' questions become: are the quotes at their sources, can every number be recomputed,
does each claim stay inside its source's scope, did the brief's list get answered.

**Verdict: no blocker. Ready to merge: `claude/switch-cases`, `6bf157237`** (into `claude/native-first-version`, by
the coordinator; not merged here). Neither M1 nor M2 moves the answer (frequency scales both orders, the move's gain
over make-before-break stays under 0.05 s per reading hour at the published rates); both, and m1 to m6, go to the row
that gathers minors.

## Checked and holding

* `switch_cases.py` rerun at the seven weight sets of *HO* §3: every cell reproduced exactly (e.g. 2.53 /h, 0.30, 8 Mbit/s:
  0.685 / 0.386 / 0.344 s, the move +0.042 s; 8 /h, 0.30, 8 Mbit/s: 2.165 / 1.220 / 1.086 s, +0.134 s).
* *Derived* arithmetic recomputed: 2 / (122 + 40) min = 0.74 /h; 0.112 × ½ = 0.056 s, 1 / 0.056 ≈ 18 owed switches an
  hour; Poisson P(X ≤ 9 | 18) = 0.0154; ±20 % at 95 %: (1.96 / 0.2)² = 96 switches, 38 to 130 h, 230 to 780 ten-minute
  visits; 10 % ± 5 points: 1.96² × 0.09 / 0.05² = 138 switches, 55 to 189 h; 1 % failed moves × 3 s = 0.03 s a wait.
* Quotes found verbatim at their sources, fetched here 2026-12-24, sha256's first 12 hex digits matching *HO*'s:
  RFC 4787 REQ-5 (`5db82ec5f0d6`), RFC 8981 (`18f61209d7ab`), RFC 9308 §3.2 (`ebe07ab0c29b`), R16 incl. "can differ up
  to 10 seconds" (`b165f56ffb96`), G19, all eight fragments (`0c1908a0a8a4`; "31.41% has no alternate … network" is
  split by a slide's layout, the words are there), A17 (`04fe14bc5446`), F20 (`aee27223a3af`), M-S's NAT-mode sentence.
  H16, N18 and X21 abstracts read from OpenAlex (a live record, so its hash differs from *HO*'s): H16 and X21 verbatim
  and their populations as stated.
* L10 (the conference PDF at `conferences.sigcomm.org`, `d4e6d846f0f9`, not *HO*'s copy `01b5ec297cb0`; its body text is
  in a substituted font, read here by decoding): "70%", "about 2 hours", "within 40 minutes", "The average connection
  duration is 122 minutes" (Figure 5's caption), "97 volunteers who own iPhone 3G/3GS", January and February 2010.
* The brief's list: each case has its row in §1 or is said **not known** (a reading hour's share, switches inside a
  transfer, a hospital's roaming mode); §2 the table by case; §3 seconds an hour with assumptions; §5 what the visit
  reports can and cannot settle and how many visits; §4 the value that would change the order. No code changed.
* Scratch merge onto `claude/native-first-version`: clean; every line doc within 12 288 bytes (largest `client.md`
  12 279); comment budget ok. No CI check ran on `6bf157237`; the full gate was not run (docs only).
* Not checked here: B11's two quotes (the full text not fetched; its OpenAlex abstract confirms "over 4,100 users" and
  says "the average session with an application lasts less than a minute", which sits oddly beside 71.56 s; no number
  of *HO* rests on it), A20, Fo, M-L3 (the likely URL answers 404), Hä10.

## Majors (no fix row: neither moves the verdict)

* **M1. L10's daytime figures are left out, and they are the nearer proxy for a reading hour.** The same paragraph that
  gives "about 2 hours" goes on (decoded here): "The average connection times is about 2 hours for all day and ?2 minutes
  for daytime only" and the inter-connection time "is about 40 minutes for all day and 2? minutes for daytime", where `?`
  is one digit of 5, 6 or 8 (most likely 5 from its other uses; the author's copy should settle it). So daytime gives
  2 / (52 + 25) min ≈ **1.56 /h** (*derived*; 1.09 /h if the digit is 8), 1.5 to 2.1 × the 0.74 /h *HO* uses. *HO* §1's
  "Neither direction is sourced" is then wrong for L10: daytime runs higher. The range 0.74 to 2.53 still holds the
  value, so §3's figures and the answer stand; the low end for a reading hour is about 1.1 to 1.6, not 0.74.
* **M2. §4's make-before-break threshold is the 30 Mbit/s one, unlabelled.** "0.179 s × owed switches an hour (0.358 s ×
  ½); 1 s an hour at about 5.6" uses the Wi-Fi-back wait at 30 Mbit/s. At 8 Mbit/s that wait is 0.787 s
  (`switch_cases.py rate_mbps=8`), so 0.394 s per owed switch and 1 s an hour at **about 2.5 owed switches an hour**,
  which the published top rate reaches only with every switch owed. Rerun: 2.53 /h, 0.30, 8 Mbit/s, plain − make-before-
  break = 0.299 s, as 0.394 × 0.759. The bullet wants both link rates, as the owed-switch bullet above it has.

## Minors

* **m1.** H16's 2.53 /h is called an all-hours rate (*HO* answer 1, §1, Fixtures; `design.md`; `switch-cases.md` §2),
  but the abstract, the only text read, does not say over which hours it counts. **Not known**, until the full text.
* **m2.** N18's quote has "remains prevalent"; the abstract reads "remain prevalent".
* **m3.** The RFC 8981 quote is §3.1 (Design Guidelines, item 2), not §2.2 (Possible Approaches).
* **m4.** RFC 9308's sentence opens "By using a connection ID, QUIC is designed …"; *HO* starts it at "QUIC is", capitalised,
  with no ellipsis.
* **m5.** Nine sources (L10, B11, A17, A20, F20, Fo, M-L3, M-S, Hä10) carry a hash and no URL or DOI, so a reader must
  search to recheck; L10's copy is not the conference's (hash above).
* **m6.** "bound the all-hours rate at 0.74 to 2.53" (answer 1): two point estimates of different populations, years and
  methods, not bounds. "Span" or "range between".

## For the owner, in plain words

The page's numbers and quotes hold up: every figure re-ran the same, and the quotes are at their sources but for one
word and one section number. One study the page used also gives daytime figures it left out; by day phones switch
between Wi-Fi and mobile about one and a half times an hour rather than three quarters, which is still inside the range
the page gives and changes no conclusion. One threshold in §4 was worked out for the fast link only: on the slow link,
reconnecting beside the old connection would be worth a second an hour at about 2.5 interrupted switches an hour, not
5.6, and that is still more than the published rates make likely. The answer stands: how often switches happen makes
the work matter more or less, but does not decide whether to move the connection or to reconnect first.
