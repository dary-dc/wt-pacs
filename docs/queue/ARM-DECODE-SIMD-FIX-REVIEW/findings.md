# ARM-DECODE-SIMD-FIX-REVIEW: findings

Blind (the reviewer wrote neither the work, the review nor the fix), 2026-12-25. Read: `claude/arm-decode-simd-review` at
`70ee05b9e` (PR 884, draft, into `claude/arm-decode-simd`) against `2f6b0156f`, and against
`docs/queue/ARM-DECODE-SIMD-REVIEW/findings.md`.

## The findings, each against its text

* **B1 closed.** The Verdict states the pre-registered outcome per machine and set over the three runs in a table, the old
  "optional gain" is labelled a departure and kept as *Was:*; the plain prose, `docs/decode/README.md`'s P-ARM line and
  `docs/codecs/README.md`'s row follow it, each marked *corrected 2026-12-25*; the owner's question is worded from the
  pre-registered outcome. The fix counts M1's ultrasound as distinguished in 1 of 3 runs, not the review's 2 of 3: the
  recompute below agrees with the fix (run 2: a ÷ b 0.97–1.45 against its A/A 0.88–1.14, overlapping).
* **M1 closed.** c ÷ a1 on M1 0.91–1.19 over sets and runs, every range overlapping its A/A spread; "about 10 % slower"
  kept as *Was:*, in the Verdict, the plain prose and the P-ARM line.
* **M2 closed.** N2's verdict scoped to SIMDe's translation, a NEON port named as not tried, the alignment named as a
  second difference (theory). The quote checked against OpenJPH 0.31.0 (tag cloned 2026-12-25): `ojph_arch.h` line 343
  is `#ifndef OJPH_EMSCRIPTEN`, then "const ui32 byte_alignment = 64; // 64 bytes == 512 bits", under `#else` "const ui32
  byte_alignment = 16; // 16 bytes == 128 bits", as quoted. `build.sh`'s new comment holds: the other reads of the two
  defines are the dispatch files (`ojph_codeblock_fun.cpp`, `ojph_colour.cpp`, `ojph_transform.cpp`) and
  `ojph_arch.cpp` line 273, an `#elif` under `#ifndef OJPH_DISABLE_SIMD` that an Arm build (`OJPH_ARCH_ARM`, SIMD not
  disabled) never reaches.
* **m1, m2, m3 closed**, a clause each beside the text they qualify. m1's `x86_64`-only Android trial checked in
  `lab/compose-app/core/decoders.sh` lines 5, 25–26; `ios-sim` arm64 at lines 39–43.

## Per-set outcomes recomputed

By `recompute.py` here (the review's own, not `summary.py`: counted passes only, each frame's median, averaged over the
set's frames, ratios per round, median and range over 12 rounds; "distinguished" when a ratio's range does not overlap
the same set's A/A range) over the six committed `rows.tsv` (runs `51795715302`, `51796829270`, `51797992700` attempt 2,
`lab/arm-decode/raw/` on the branch). Every a ÷ b median, every "distinguished" count and every outcome in the fix's
table matches; c ÷ b medians 1.26–1.46, c ÷ a1 on M1 0.91–1.19 and on N2 1.38–1.79 as written; the prose's 1.23–1.39
is M1's ultrasound and tomosynthesis medians. Measured on GitHub's Arm runners (Neoverse-N2, Apple M1), one thread, decode
only, three public sets; not a phone.

## Nothing else changed

`git diff --stat 2f6b0156f 70ee05b9e`: the four documents and `lab/arm-decode/build.sh`'s one comment, plus the line doc.
The protocol, predictions and decision table (before line 45 of the page) are untouched. No queue-row name added under
`docs/`. Comment budget ok; `scripts/check_links.py` 3 unresolved, the same three pre-existing ones. Merged in a scratch
tree onto `claude/arm-decode-simd` (no conflict): line docs within 12 288 bytes (`docs/lines/native.md` 12 282 with this review's line).
`scripts/gate.sh --quick --no-browser` stops at its prerequisites (the transport WebAssembly is not built in this
container): `gate.log` here. CI did not run on PR 884 (no check runs on `70ee05b9e`).

## Minors (wording only, none blocks; for the gathering row)

* m1 (pre-existing, from the work, not the fix). N2's ultrasound, first run: a ÷ b 1.0145–1.0311 against A/A
  0.9802–1.0144 unrounded; the page's "not distinguished" rests on both rounding to 1.01. The outcome (within 1.2) does
  not move.
* m2. "b is under c in every run on every set" holds on the medians; two rounds' c ÷ b reach 1.00 (M1 ultrasound run 2,
  tomosynthesis run 3). The table's "at or under" covers it.
* m3. `docs/lines/native.md` is 6 bytes under its limit after the merge: the next entry there trims first.

## Verdict

No blocker; nothing to fix. Not merged (the brief).

ready to merge: claude/arm-decode-simd-review, eee0a5cd4 (70ee05b9e and this review's one-line line-doc update)
