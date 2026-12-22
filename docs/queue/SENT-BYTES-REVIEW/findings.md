# SENT-BYTES-REVIEW: findings

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of SENT-BYTES: `claude/sent-bytes` at `79fb22b18`, draft
PR 633, against its brief and the plan in `docs/queue/SENT-BYTES.md`. Nothing merged. 2026-12-22.

## What holds (checked)

* **Order.** The page with the pilot's timeouts, `81fd58b36`, was pushed by 15:14:22 UTC (its own run, 51092780466,
  cancelled); the counted run 51092858650 started 15:14:42 at `4ca20cf5b`, whose only change over `81fd58b36` is
  `lab/sent-bytes/plan.json`. All 720 counted rows name `page: 81fd58b36` and `pilot: false`. The protocol (§1–§8) is
  unchanged from `81fd58b36` to the tip; only §9 was added.
* **Rows are what the page says.** 6 jobs × 120 visits (3 forms × 2 runs × 10 rounds × 6 arms × plain and jump), each
  round in a Williams order, plain then jump; seeds per visit; no failure, every frame exact, none VOID.
* **Numbers recomputed from the raw jsonl** with a script of my own (not `summary.py`/`analyse.py`): every cell of §9's
  medians table (B, resent, unshown, headers, offered ÷ crossed, BJ, F, G, J, CPU) and every round-paired ratio of the
  verdicts table matches to its printed digits, but m1. The count check: largest |server ÷ link − 1| over 720 visits
  0.004 %. Busiest core per visit: medians 0.061 / 0.093 / 0.120, max 0.155; any second ≤ 0.50. P2 (window 2.03 / 2.00 /
  1.64 × P), P3 (1.77 % of lost bytes in Startup), P10 (CPU 2.43 × and 3.42 × against packets 1.87 × and 1.83 ×), the
  jump's 5 frames written twice (frames 5–9; unshown 0.294 / 0.294 / 0.235 of needed; 47.1 / 47.1 / 45.0 MB), WS's
  unshown 0: all recomputed and as printed.
* **Inside the fixtures**: runners, 20 Mbit/s, 150 ms, tail drop 100/400 ms, no random loss, `dbts_b1`; the host far
  from saturation. **No arm below its best** that the page does not say: the pacer gain has no setting without a patch
  (said; it is SENT-BYTES-FIX's third arm); WT-window is a test of the cause, sized at P as §4 states.
* **Code.** `checks.test.mjs`: 23 pass. Mutants redone: 12 of 13 killed (`UDP_IP`, `TCP_IP`, the count check's 1 %,
  unshown from the report, TCP's `bytes_retrans`, the relay's unread term, closed path rows only, the trace's second
  half, `segs_out`, lost by mode, Startup's exit, the busiest connection); one survivor, m6. No change in `server/`,
  `client/`, `ingest/`, `deploy/` or the Cargo files over the reviewed merges (`0636d2d87`); the workflow is new, on a
  push to its own branch only, `contents: read`, actions pinned by commit, no secret. Comment budget ok. The rule for a
  fix read conservatively (one link's F `worse` stops the proposal): a fair reading of the brief's rule.
* **Gate**: `scripts/gate.sh --quick --no-browser` stops at its prerequisites here as it did for the row
  (`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing; log `gate.log` beside this file). No product code
  changed, so no gate step bears on it; CI runs no gate on this branch (not `claude/release-*`).

## Blocker

**B1. The 40 ms overflow is dropped from `design.md` and stated as absent.** `docs/transport/design.md` line 103 now
reads "keep `bbr` (twice the bytes and 2.4–3.4 × the server's CPU at 150 ms; **none at 40 ms**)", and the line it
replaced ("at 40 ms 15–60 % of QUIC visits overflow, no TCP visit does") is gone. The page says the same in three places:
§1 "at `c40` every arm 1.00", §3 "At `c40` … no overflow, as measured", §9's scope "not 40 ms (where the transports page
saw 1.00)". The 1.00 is a median. The transports page's own table
(`exact-frames-under-loss.md` §11, line 298) reads "40 ms forms | 15–60 % of visits overflow > 5 000", and its rows
show it on the clean `c40` form too (*measured*, recomputed here from
`lab/htj2k-transports/rows/counted/c40-run-*.jsonl`, plain visits, (sent + lost + overflowed) ÷ sent at the relay):
WT 6 of 20 visits over 1.001, the largest 2.00; WT′ 5 of 20, 2.09; H3 4 of 20, 2.06; WS and H2 0 of 20. So at 40 ms
about a quarter to a third of QUIC visits send about twice what crosses, and §3's derivation (2 × BDP < P at `c40`)
does not explain them. This removes a measured claim without correction (CLAUDE.md §Docs: corrected in place, not
dropped) and understates `bbr`'s cost in the very option list the owner is asked to decide on.
*Fix:* `design.md`'s option states the 40 ms visits as measured (share of visits and their ratio, the source);
§9 gets a dated correction (measured, the transports page's rows) of §1's, §3's and the scope's 40 ms reading, saying §3's
theory misses those visits; §1 and §3 stay as pre-registered. No run is needed for the fix; a 40 ms cell belongs to
SENT-BYTES-FIX's theory (it already names 40 ms).

## Major

**M1. P7 is labelled "held" against its own refutation test.** §6: "P7 | WT-bound at `c150`: ratio under 1.20; F, J, G
`tie` | either missed". F, G and J were `better`, not `tie`, so by the pre-registered words P7 is refuted (favourably);
"held on bytes, missed on time favourably" should read **refuted** with that explanation.

## Minor

* **m1.** §9 table, `c150-kernel` WT-bound resent: printed 0.09, the median is 0.0846 (0.08).
* **m2.** §2's table gives the kernel arms' sent as `bytes_sent + 52 B × data_segs_out`; the code
  (`checks.mjs` `sentBytes`) uses `segs_out`, which includes the server's pure ACKs and is what agrees with the link to
  0.004 %. The text should say `segs_out`.
* **m3.** "headers" is the remainder (sent − needed − unshown − resent), so on a lossy arm it carries the 28 B IP and UDP
  headers of every lost packet (WT at `c150`, one visit: 24 861 × 28 B = 0.70 MB, 0.020 of needed: most of WT's
  0.059 against WT-bound's 0.039). Say it is the remainder, or move those bytes to resent.
* **m4.** §9 "a median 59.5 Mbit/s over the second half (3 × the link)" is `c150`'s; through the kernel link it is
  38.9, at `c150-q400` 20.4. Scope it.
* **m5.** The plain words say "sends about twice what reaches the phone": the fixture is headless Chrome on a runner;
  "the reader's browser".
* **m6.** Test gap: dropping the relay's `lost` term from `relayOffered` (`checks.mjs`) survives the tests. No row here
  is affected (no form sets random loss), but a lossy form would void every quinn visit by the count check unnoticed
  until it ran.

## Verdict

Not ready to merge: B1. Appended SENT-BYTES-PAGE-FIX and its review (the name SENT-BYTES-FIX is taken by the product
fix row); SENT-BYTES-FIX and PHONE-CONTROLLER-CELL re-pointed to the page fix's review, since both reason from the
page's 40 ms reading.
