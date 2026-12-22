# SENT-BYTES-PAGE-FIX-REVIEW: findings

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of SENT-BYTES-PAGE-FIX: `claude/sent-bytes` from
`79fb22b18` (SENT-BYTES-REVIEW's read) to `ff95d10b7`, draft PR 633 (head `ff95d10b7`, base `claude/release-v0`),
against `docs/queue/SENT-BYTES-REVIEW/findings.md`. Nothing merged. 2026-12-22.

## Nothing else changed (checked)

Three commits (`6244e0fcd` test, `035aba7bd` page and design, `ff95d10b7` line doc), four files:
`docs/transport/evidence/sent-bytes.md`, `docs/transport/design.md`, `lab/htj2k-transports/checks.test.mjs`,
`docs/lines/transport.md`. No product code, no rows, no workflow. In the page every hunk is at or after line 192; §9
opens at line 170, so §1–§8 are unchanged as pre-registered. Author and committer as CLAUDE.md names, no trailers.
Comment budget ok.

## Each finding (checked)

* **B1 closed.** `design.md`'s `bbr` option now reads "at 40 ms 4–6 of 20 QUIC visits an arm send up to 2.1 × what
  crosses, none of the TCP arms'", with `exact-frames-under-loss.md` §11 as source; "none at 40 ms" is gone. §9 has a
  dated correction naming §1's, §3's and the scope's readings as medians and saying §3's theory does not explain those
  visits; §1 and §3 untouched. *Measured, recomputed here* with my own script from
  `lab/htj2k-transports/rows/counted/c40-run-{1,2}.jsonl` (plain visits, form `c40` only, `pilot: false`;
  (sent + lost + overflowed + codel) ÷ sent toward the client): WT 6/20 over 1.001, max 2.000; WT′ 5/20, 2.086;
  H3 4/20, 2.059; WS 0/20; H2 0/20; every median 1.00. As the page and design print. H3 is served on the server's
  quinn controller (`exact-frames-under-loss.md` B-H3), so "quinn's visits" holds.
* **M1 closed.** P7 reads "refuted, favourably": B 1.13 under 1.20, F, G, J `better`, not `tie` as predicted.
* **m1 closed.** `c150-kernel` WT-bound resent ÷ needed, 20 plain visits: median 0.0846, printed 0.08, with a note.
* **m2 closed** in §9's correction (`segs_out`, the code), §2 left as pre-registered as the brief asks.
* **m3 closed** in §9's correction (headers is the remainder; the 24 861 × 28 B example).
* **m4 closed.** Recomputed from `server.cc.late.pacingBps`, WT's plain visits: 59.5 (`c150`), 38.9 (`c150-kernel`),
  20.4 (`c150-q400`) Mbit/s, as printed.
* **m5 closed.** "the reader's browser" in the plain words.
* **m6 closed.** `node --test checks.test.mjs`: 24 pass. Mutants of `relayOffered`'s line: the `lost` term dropped,
  and `lost × 0`, each fail only the new test; the count check's 1 % made 10 % fails "the count check". One equivalent
  rewrite (− lost + lost) passes, as it should.

## Nits (no fix row: wording, no cost to the reader, the server or the network)

* **n1.** The `c40` rows carry the relay's packet counts only (no `bytes` block), so the 40 ms ratios are packets
  offered ÷ crossed, not §2's bytes; §9's correction does not say so. Full-size packets make the two close.
* **n2.** §9's correction and the plain words say "a quarter to a third" of quinn's visits; the counts are 4–6 of 20,
  a fifth to under a third (`design.md` gives the counts and is exact).
* **n3.** m4's rates are WT's plain visits; the sentence does not name the arm (nor did the original).

## Fixtures and limits

Rows as committed: the sent-bytes run (runners, 20 Mbit/s, 150 ms, tail drop 100/400 ms and a kernel qdisc, no random
loss, `dbts_b1`, headless Chrome) and the transports page's clean `c40` form (20 Mbit/s, 40 ms, 100 ms queue, 2 runs ×
10 rounds). No run here. Gate not run: the container lacks `client/transport/wasm/pkg/transport_wasm_bg.wasm`, as the
row and SENT-BYTES-REVIEW found; no product code changed, so no gate step bears on it.

## Verdict

Ready to merge: `claude/sent-bytes`, `ff95d10b7`. Not merged here (the row's output says not merged).
