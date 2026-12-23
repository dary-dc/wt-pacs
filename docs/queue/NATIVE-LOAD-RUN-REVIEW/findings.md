# NATIVE-LOAD-RUN-REVIEW: findings on PR 777 (`claude/native-load-run` at `54e5a2383`)

Blind review, 2026-12-23, by a session that wrote none of the work. Against `docs/server/evidence/load-by-transport.md`
§5 (pre-registered at `16bb20e46`), §A1, §A2, §A3 and the row's brief.

## What was checked, and held

* **Pre-registration.** `16bb20e46` → `cf5c911b1` only appends §A1–§A3 (one line reworded, a name); §5 untouched. The
  counted run 51411941859 is at `062401aa7`, a child of `cf5c911b1`, created 18:53:14 UTC after `cf5c911b1`'s push
  (18:53:01). Every one of the 984 counted rows carries `page: cf5c911b1`. Held cells' run 2 again as run 51417121178 at
  `58e405e8d` (a driver fix only; named in §7).
* **Rows against the artifacts.** All 19 artifacts of runs 51411941859 and 51417121178 downloaded: every committed file
  in `rows/counted/`, `rows/trace/` and `rows/stopped/` is byte-identical to its artifact. 984 counted visits (main 672 =
  4 links × 2 N × 7 arms × 6 rounds × 2 runs, second 168, held 144); no visit inexact, failed or timed out.
* **Recomputed.** `summary.py` on `rows/counted` reproduces §7's main-grid table, the second order's figures (NQ-ackfreq
  0.515 × packets in, 5.63 × CPU), the held cells' times (WS-retries vanished 41.4–49.4 s run 1, 24.4–49.5 s run 2;
  killed 0.08–0.28 s run 1; WT/NQ 30.0–30.2 s), P1 (WS kernel memory 3.65–3.73 MB police/bursts 16; WS-lowat 2.38–2.51),
  P2, P4's bytes, P5, P6, and the verdict lines (NQ-bound's bytes match only on police 16).
* **Tests.** `summary_test.py` (5) and `readings.test.mjs` (4) pass; mutants killed: the 5-of-6 rounds rule, "worse in
  both" → "in either", the exactness filter, kernel memory without `f`, saturation without the two-bin rule.
  `lab_lever_ack_every_asks_the_client_for_its_acknowledgement_rate` passes and fails with `ack_frequency_config` removed.
* **Build against the brief.** Driver, four link forms, readings, the `--ack-every` lever, workflow by §CI machines
  (push to its branch only, `contents: read`, actions pinned, no secret); NQ's hold and second dial not built and the
  idle/reconnect cells kept WS and WT only, as §A1 allows. Scratch merge onto `claude/native-load-baseline`
  (`f03ca1eb2`): no conflict, line docs within 12 288 B, comment budget ok, `check_links.py` 3 unresolved, all
  pre-existing (`docs/cloud-queue.md`, `docs/av1/queue.md`). Full gate not run here (as the row's container, no wasm-pack).

## B1 · The CPU figures leave out the WebSocket's kernel work, which §A1 added a reading for

§7's table, its verdict ("loses ... on the server's CPU a MB"), P3's refutation ("WT 21–23 × and NQ 9.5–12 ×", "over
8 ×"), the plain prose ("10 to 13 times ... 19 to 24 times"), `docs/native/design.md` ("6–13 × the server's CPU a MB")
and `docs/transport/design.md` ("cut the server's CPU a MB 2.6–4.7 × for WT") all use `cpu_ms_mb`, the server
process's user + system. QUIC's per-packet work runs in the process; TCP's paced sends (BBR's internal pacing, a timer
and tasklet) and its ACK processing run in softirq, which §A1 named for exactly this reason ("Softirq on all four cores
... TCP's ACK processing and paced sends run in softirq and timers anywhere"). The rows show it (*measured*, medians,
unsaturated visits):

* clean, N = 1: WS's process 1.02 ms/MB, its core-0 softirq 8.43 ms/MB; WT-bound, sending about the same bytes
  (1.07 against 1.04 a byte), 4.28 ms/MB on core 0. The difference, about 4 ms/MB, is WS's own kernel work beside the
  router's (*derived*), four times its process time.
* clean, N = 16: WS's softirq on the clients' cores 1–3 is 5.9 ms/MB against WT-bound's 1.0: the ACKs are processed on
  the core the client sent them from (*derived*).

Round-paired ratio to WS, per run, cells with 5 or more unsaturated rounds (*derived from the rows*):

| arm, N | process only (§7) | process + core-0 softirq | process + softirq on all cores |
| --- | --- | --- | --- |
| NQ, 1 | 9.5–14.6 | 1.1–5.9 | 1.2–4.2 |
| NQ, 16 | 5.8–8.2 | 1.5–4.1 | 1.5–3.2 |
| WT, 1 | 17.1–25.9 | 2.0–9.3 | 2.1–7.6 |
| WT, 16 | 5.4–8.6 | 1.4–3.5 | 1.4–3.2 |
| NQ-bound, 16 | 3.4–4.8 | 1.1–2.7 | 1.1–2.1 |
| WT-bound, 16 | 1.9–2.7 | 0.8–1.8 | 0.7–1.3 |

The softirq columns also carry the router's and the clients' receive work, so neither bound is the server's alone; but
the process column is a ceiling on the ratio, not the ratio. The direction (NQ and WT cost more CPU than WS) survives in
most cells; the size the owner is told (10–13 ×) does not, and P3 (3–6 ×, refuted outside 2–8 ×) is not refuted by
these rows if the WebSocket's kernel work is counted. *Fix*: text only, no rerun: NATIVE-LOAD-RUN-FIX.

## M1 · Claims drawn from saturated cells

§5: "no claim is made from [a saturated visit]; a cell is claimed only if 5 of 6 rounds are not saturated". §7 says WT
at 16 is claimed only on bursts, yet: P3's "at 16, 7.1–7.7 ×" includes WT on clean; the plain prose's "the browser's
WebTransport ... 5 to 9 times" with sixteen is clean, r1 and police's (sat.) values; §1's split at 16 rests on "NQ near
WT" at cells where WT is unclaimed; `docs/transport/design.md`'s "2.6–4.7 × for WT" takes 2.6 from clean 16 (sat.).
*Fix*: in NATIVE-LOAD-RUN-FIX, quote WT at 16 from bursts and the per-run cells with ≥ 5 unsaturated rounds only, or
say "not claimed".

## Minors (gathered, no fix row of their own)

* **m1** The held cells' run 2 (52 of 72 saturated) is quoted ("24.4–49.5 in run 2"); by §5 it claims nothing: say so
  beside the figure.
* **m2** `readings.mjs`'s saturation on the `softirq` reading is untested: restricting the check to `server` and
  `clients` survives `readings.test.mjs`.
* **m3** The lever test checks that ACK_FREQUENCY is sent, not its threshold: `packets - 1` → `packets` in
  `tuning.rs` would pass it (*by reading*, not run).
* **m4** P4's acknowledgements a packet sent: the rows' medians a visit span 0.21–0.55 on `bbr` (WT and NQ), Chrome
  on `bbr-bound` 0.11–0.19, quinn 0.45–0.50; the page gives 0.23–0.49, 0.12–0.17, 0.46–0.49. Quote the rows' range.

## Verdict

Not ready to merge: B1 and M1 change what the owner is told about CPU. Bytes, memory, kernel memory, the held cells
and P1, P2, P4, P5, P6 stand as written. Fix rows NATIVE-LOAD-RUN-FIX and NATIVE-LOAD-RUN-FIX-REVIEW appended.
