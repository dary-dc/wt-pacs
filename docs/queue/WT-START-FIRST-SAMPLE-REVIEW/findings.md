# WT-START-FIRST-SAMPLE-REVIEW, 2026-12-23

Blind (§Reviews of `docs/queue-measure-2026-12-22.md`): this session wrote none of the work. Reviewed
`claude/wt-start-window-read` at `257a0f240` (PR 744) against the brief, its plan and
`docs/transport/evidence/late-quic-start.md` §15–§17.

## Checked

* **Page before rows.** §15 at `f8443d20a` (16:25:38) before the smoke `0b24430b2` and counted run 5 `b183b60c4`
  (16:34:39; run 51383286279, head `b183b60c4`); run 6's section `514dc6f79` (16:54:32) before `4816a362b` (16:54:35;
  run 51387485467, head `4816a362b`). Every row carries its page (`f8443d20a`, `514dc6f79`) and the seed. The other
  runs of the workflow: 51387441880 and 51387475909 cancelled, the rest ~25 s with the plan off; no row from them.
* **Code, rerun here.** `scripts/patch_crate.sh quinn-proto --check` applies; `cargo test --test bbr_window` passes with
  and without `lab-probe-rtt-clock-at-start`. **Mutant redone:** the patch file as at `1cf3b2aa2` (no line) fails the
  test, `left: "0ns"`, `right: "40ms"`. The line matches the quiche clause the page quotes (§13, `google/quiche`
  `18c2e9042`) and is the one-clause form; nothing simpler gives it. Comment budget ok.
* **Rows are what the page says.** 60 + 60 visits, no failure, every frame exact; arms WT (`congestion=bbr`), WTs and
  WTf (`congestion=bbr,probe_rtt_clock_at_start`), 20 each, Chrome 158.0.8127.88; rounds interleaved in a seeded order
  that changes by round. `split.py` rerun gives `split-run-5.md` and `split-run-6.md` byte for byte.
* **Recomputed independently** (`recompute.py` here, not `split.py`): late starts, F0 medians and ranges, held counts,
  windows past Startup, plain fills, quinn's lost bytes and the bootstrap interval (via `split.py`) all as §16's table and
  tests, but the four items below.
* **Inside the fixtures.** The verdict names runners, two cells at 40 ms, the first ~1.5 s; §16 and §17 claim nothing
  past them. No arm below its best: all three the same `lab-get,telemetry` build, all traced, WT as shipped.
* **Out of the brief:** nothing. `lab/fast-link/run.mjs` gains only arm WTf; line doc 12 277 bytes on a scratch merge
  onto `claude/wt-start-probe-rtt` (`d755e26f3`); `check_links.py` there: the 3 pre-existing.

## Findings (none blocks the verdict; the three tests do not use them)

* **n1, a number (§16 "Bytes sent twice", and SHAPER-DROP-COUNT's brief).** "18–25 packets sent that never crossed for
  each counted drop": from the rows, (quinn's `sent_packets` − the client's `InDatagrams`) ÷ tbf's `dropped` is
  **17.8–29.7**, median 20.8, over the 59 visits with a drop (with tbf's `packets` instead: 17.8–30.4). One visit
  (WT, round 9, plain: 37 788 sent, 25 272 received, 421 drops) is 29.7, above the 24-packet send the theory names, so
  "a whole GSO send dropped and counted as one" does not cover every visit as worded.
* **n2, a number (§16).** "the shaper dropped a median 718–779 packets a visit" adds netem's and tbf's `dropped`, which
  are equal in all 120 visits (theory: netem, the parent, counts its child tbf's drops). One counter's median is 367
  (WT), 359 (WTs), 389.5 (WTf); the 18–25 ratio itself uses one counter (360 in the visit it names).
* **n3, minor.** §16 jump medians at 300-40: WTs 376.5 printed 376, WTf 384.4 printed 385 (the §17 "~40 ms" stands).
* **n4, minor.** WTs and WTf print the same banner; the arm is told apart only by the binary's path. Their behaviour
  differs (6 and 5 held against 0), so the builds did differ; a banner naming the first sample would show it in the row.

*Action:* n1 and n2 are corrections inside the reading SHAPER-DROP-COUNT already owns ("each page that quoted a drop
count is corrected in place"); its brief gets them (queue file, same push). n3 and n4 are minors for the row that gathers
minors; no fix row.

**Ready to merge: `claude/wt-start-window-read`, `257a0f240`** (into `claude/wt-start-probe-rtt`, PR 744; not merged by
this row, as its line says).
