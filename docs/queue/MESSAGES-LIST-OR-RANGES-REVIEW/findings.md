# MESSAGES-LIST-OR-RANGES-REVIEW: findings

Blind (§Reviews of `docs/queue-measure-2026-12-22.md`): this session wrote none of the work. Read: `docs/design/protocol-metrics.md`
§7 and `lab/want-message/forms.mjs` on `claude/messages-by-metrics` `b0c3e5535` (PR 826, into `claude/ideal-protocol`), against
the brief's plan (1)–(5). 2026-12-24.

## What was rerun

* `node lab/want-message/forms.mjs` (node 22, this container): every cell of §7.1's table and of §7.3's table is the script's output
  (recomputed). `--check` prints 27; the trial's measured 27 (A r40 RETURN, `sent.messages`) and 20 for today's are in the rows.
* §7.2, derived, recomputed: 1 024 × 50 kB at 20 Mbit/s is 20.48 s, idle 0.166 s, 0.80 %; at 309 Mbit/s and 52 ms 1.326 s,
  idle 0.068 s, 4.88 %; 463 kB frames 0.55 %; 103 Mbit/s × (825 + 16) ms = 10.8 MB. 103, 309, 52 ms and the down-phase p50 825 ms
  are `docs/transport/link-conditions.md`'s cellular row (Ookla open tiles, 2026 Q3).
* §7.4, measured, recomputed from `lab/want-message/rows/best.jsonl` and `counted.jsonl`, A on r150, RETURN and SCROLL: 16 visits,
  64 steps of 1.516–3.397 s, 58 of them followed by three under 1.5 s whose longest has median 313.5 ms and maximum 1 472 ms;
  round 3 RETURN in `best.jsonl` from frame 15 is 2 421, 105, 263, 210 · 2 784, 5, 4, 4 · 3 059, 185, 176, 210 ms as quoted. Every
  visit has at least one such step. 4 × 2.15 MB = 8.6 MB, 3.44 s at 20 Mbit/s; three frames 2.58 s (derived).
* Code read: `Media::send` awaits `write_all_chunks` per frame; `take_ask_priority` ranks each ask one below the last and above
  every fill (`server/src/transport/link.rs`); `Controller#parts` sends the whole order only under a keep part
  (`client/view/controller.js`). quinn-proto 0.11.19 (the `Cargo.lock` pin, crate fetched from static.crates.io),
  `src/connection/streams/state.rs` `write_stream_frames`, verbatim: "Pop the stream of the highest priority that currently has
  pending data". 
* Mutants: (a) `asRanges` merging neighbours whatever the direction leaves every table cell unchanged (equivalent on these
  inputs: the exact order never turns inside a run); (b) dropping `have.add` from `check()` still gives 27, so the check counts
  window changes, which is what §7.3 says it counts; (c) not run as a file: a send on every path step would give 31, so the check
  does discriminate.
* PR 826 merged onto `origin/claude/ideal-protocol` in a scratch tree: every `docs/lines/*.md` within 12 288 bytes;
  `scripts/comment_budget.sh` ok. `scripts/gate.sh --quick --no-browser` stops at its prerequisites in this container
  (`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing; not built here, the procedure's step 6); no CI run on `b0c3e5535`.
* Nothing outside the brief changed: four files, `docs/design/protocol-metrics.md`, `docs/lines/transport.md`,
  `lab/want-message/forms.mjs`, its README line; no product code. The same-day action for §7.4 is PACE-IN-FOURS and its review,
  appended with a plan.

## Blockers

None.

## Minors (no fix row; for the row that gathers minors)

* **m1.** §7.4: "Held (A+) … in 16 visits": A+ has 8 visits on r150 (`best.jsonl` only; `counted.jsonl` has no A+), and its steps
  run 0.34–1.32 s with two of 1.52–1.56 s, not "0.4–1.2 s". The conclusion (one by one held) stands.
* **m2.** §7.1 and the plain words, "ranges are never longer": true in entries, not in bytes. R's still cells are 4 B over I's
  (1 117 against 1 113; 8 917 against 8 913) because a two-frame run `[a,b]` costs two bytes more than `a,b`. R at its best would
  write a two-frame run as two indexes; say "never more entries, and never more bytes once a pair is written as two indexes".
* **m3.** §7.3: "one for each group in groups of 8" does not hold for its own cell groups 8, window 15, s 20 (today's 21, the list
  12, for three groups added); the next sentence's "the reader outruns the window" covers it only for groups of 1 as written.
* **m4.** §7.4 quotes step waits from the want-message rig (`dbts_b1`'s sizes as padded 16×16 codestreams, a userspace relay,
  headless Chromium) without naming its limits in §7; the plain words call it "the step the reader waits on". The rig is a stand-in
  (§Rules, *The real thing*): name it and its lacks at §7.4.
* **n1** (for PACE-IN-FOURS, not a defect here): quinn's default 10 MB send window holds four whole 2.15 MB frames (4.65), the
  same four as the ask depth; r40 has the same window and frames and lands them one by one, so the window alone does not explain
  the fours, but a candidate should predict why only on 150 ms (theory).

Not merged (the row: "not merged").
