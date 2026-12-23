# FAST-LINK-RUN-FIX-REVIEW: findings

Blind review (this session wrote none of FAST-LINK-DESIGN, FAST-LINK-RUN, its review or its fix), 2026-12-23, of
`claude/fast-link-run` at `2d42a6871` (draft PR 683, base `claude/fast-link-design`) against FAST-LINK-RUN-FIX's brief
and `docs/queue/FAST-LINK-RUN-REVIEW/findings.md`, diffed from `5ea67b6e7`. Nothing was run on a host or a runner; every
number is recomputed from `lab/fast-link/rows/*-run-1.jsonl` at that commit by `modes.py` (here, this session's) or by
the branch's own scripts, unless a source is quoted.

**Verdict: no blocker. Ready to merge: `claude/fast-link-run`, `2d42a6871`** (into `claude/fast-link-design`, PR 683;
not merged by this row). Five minors (n1–n5), none moves a verdict.

## Recomputed

* **Regeneration.** `summary.py OUT rows/*-run-1.jsonl` reproduces `rows/summary.md` (stdout) and every file of
  `rows/summary/` byte for byte; `floors.py` reproduces `floors.txt` byte for byte; §2's floors table matches
  `floors.txt` on all nine link · RTT rows (script check, every cell).
* **The mode table (B1)**, recomputed independently (`modes.py`, split F0 < 300 ms, drops = `tbf` server→client):
  every count, median, range, F ÷ WS, F0, F − F0 and drop count of §7's table matches, all 14 rows. The split is not
  fragile: QUIC fast F0 170–237 ms, slow 351–652 at both 40 ms cells (any split in 238–351 ms gives the same table);
  TCP F0 438–468. Round claims hold (1000 · 40: round 2 fast in WT, WT′, H3; round 5 slow in WT, fast in H3).
* **P2 / P3 post hoc (B2)**, from `summary.md`'s floors: WT 352 ÷ 312–314 = ×1.12–1.13, H3 ×1.11; at 40 ms WT fast
  468 ÷ 513–533 = ×0.88–0.91, slow ×1.59–1.65, H3 ×1.23 / ×1.87; as registered WT fast ×0.66–0.68, slow ×1.20–1.24;
  P3 WT ×1.40–1.47, H3 ×1.68, theory H3 ÷ WT 1.08–1.14. All as §7 states. The 20 Mbit/s fit rerun: −2.83 % to +1.55 %
  (240 000 B), −2.8 % to +3.3 % (12 000 B).
* **B3 and the minors:** WT's median drops 364 (all ten visits and the nine slow); 364 × 40 = 14 560. m1: I/O thread
  max 0.478 (WT, 1000 · 5, jump), 0.468 over plain (WT′, 1000 · 5); P1's 0.18 (H2, 300 · 40). m2: `tbf` dequeued ÷
  delivered 1.0473 (WT, 1000 · 5) to 1.0508 (WT, 1000 · 150), TCP 1.0474–1.0486. m3 labelled derived. m4: §7 and
  design.md now state `aa_rule.py`'s 2.6 %. m5: see below. The slow-start gaps: 534 − 442 = 92, 991 − 897 = 94 ms.
* **Sources, matched.** quinn-proto 0.11.19 (the crate from crates.io, the version in `Cargo.lock`):
  `congestion/bbr/mod.rs:534` "`initial_window: K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE,`", `:648`
  "`const K_MAX_INITIAL_CONGESTION_WINDOW: u64 = 200;`", `congestion.rs:105` "`const BASE_DATAGRAM_SIZE: u64 = 1200;`".
  Linux v6.8 (read on elixir.bootlin.com; git.kernel.org refused this container): `sch_generic.c` "`Note that we
  validate skb (GSO, checksum, ...) outside of locks */`"; `sock.c` `sk_setup_caps` "`if (sk_is_tcp(sk))
  sk->sk_route_caps |= NETIF_F_GSO;`"; `sch_generic.h` "`skb_is_gso(skb) ? skb_shinfo(skb)->gso_segs : 1`".

## Tests and mutants

`floors_test.py`, `summary_test.py`, `checks.test.mjs` (7 of 7) and `lab/host/ceiling_test.py` pass; comment budget ok.
Mutants (each on a clean copy, bytecode cache off):

| mutant | test | result |
| --- | --- | --- |
| `5ea67b6e7`'s `summary.py` | `summary_test.py` | killed |
| `5ea67b6e7`'s `floors.py` | `floors_test.py` | killed |
| QUIC initial window 12 000; H3's alone 12 000; `iw` ignored in `floors()` | `floors_test.py` | killed ×3 |
| split at 600 or 150 ms; split on F, not F0 | `summary_test.py` | killed ×3 |
| drops summed over `netem` and `tbf`; F − F0 → F; registered window 240 000 | `summary_test.py` | killed ×3 |
| modes not printed; registered lines not printed | `summary_test.py` | killed ×2 |
| split at 250 ms | `summary_test.py` | survives: equivalent on these rows (n3) |
| modes printed at 1000 · 40 only | `summary_test.py` | survives (n2) |
| `orderOf` drawn without the cell (m5) | `checks.test.mjs` | killed (1 of 7 fails) |

## Nothing else changed

The diff from `5ea67b6e7` touches the page (§2's window row, its fit, the floors table and ramp sentence; §4 as built's
GSO sentence; §7), `design.md`'s two fast-link items, the line doc, `lab/fast-link/` (`floors.py`, `floors.txt`,
`floors_test.py`, `summary.py`, `summary_test.py`, `summary.md`, `summary.json`, `checks.test.mjs`, the README's
`summary.py` line) and `scripts/gate.sh` (+1 line, `summary_test.py`). `floors_test.py`'s existing 1000 · 5 test moved
its 816-end band from ×0.90–0.95 to ×0.97–1.00: the model's own output under B2's window, within "the tests and the
model". No row, seed or registered §3–§6 text changed.

## Minors

* **n1.** §7's new sentence "At 1000 · 5 and 1000 · 150 no arm shows two starts" is too strong at 150 ms (measured,
  these rows): WT′ has one visit starting ~450 ms late (F0 1 686 against 1 186–1 248, F 2 618), the WebSocket one
  ~1.2 s late (F0 2 809 against 1 574–1 586, F 3 819), and H3's F0 falls in three groups about a round trip apart
  (1 183–1 202, 1 292–1 320, 1 461–1 478). The medians there are not between two modes as at 40 ms, but the sentence
  should say so; whether the WebSocket's one late visit carries `aa_rule.py`'s "2.6 % worse" was not checked.
* **n2.** `summary_test.py` reads only 1000 · 40; the 300 · 40 mode rows (the two fast visits B1 turned on) are kept
  right only by regeneration. A third assertion on a 300 · 40 line would close it.
* **n3.** Not a defect: the split value is untested between 238 and 351 ms because the rows have no visit there; the
  page says so ("where the rows leave a gap").
* **n4.** This branch's `design.md` §Decided still reads "Initial window: quinn's default (12 000 B)", the line the fix
  names as B2's origin, under a default of `bbr` at 240 000 B (`server/src/transport/tuning.rs`). The fix reported it
  for `claude/release-v0`; it is on this branch too, outside the fix's brief. For the coordinator.
* **n5.** §2's "+1.6 %" is +1.55 % (+1.5 % rounded).

## Not run

`scripts/gate.sh --quick --no-browser` stops at its prerequisites (`client/transport/wasm/pkg/transport_wasm_bg.wasm`
missing; building it installs binaryen, which a worker does not do; `gate.log` here). CI ran only the fast-link
workflow's planner on `2d42a6871` (its run job skipped, as for a docs push). The fast-link, floors, summary and ceiling
steps and the comment budget were run directly and pass.

## For the owner, in plain words

The fix does what the review asked. The write-up now reports the two ways our connections start on a 40 ms link, and I
recomputed every one of those numbers from the raw rows myself; they match. The model now uses the server's real 240 KB
first flight, the quoted sources say what the page says they say, and the new tests catch the errors they were written
for. Five small things remain, none of which changes a conclusion: one sentence says the long-path loads had no late
starts when two of them did, one test could cover one more cell, and an old line in the design summary still names the
12 KB first flight. The branch is ready to merge.
