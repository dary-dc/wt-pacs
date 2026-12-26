# MOVE-AFTER-BOTH-DOWN-CAUSE-REVIEW: findings (2026-12-26, blind)

Reviewed: `claude/reconnect-move-by-case` `3a9a7d381..ee26d475a` (PR 968, base `claude/reconnect-keeps-dead-wifi`).

## What holds

* **Order.** `3a9a7d381` (§1 theory, §2 protocol) committed 15:00:35 UTC; run 51965157404 created 15:02:35 at `c881a026f`;
  `git diff 3a9a7d381 ee26d475a` on the page adds §3 only, §1–2 untouched.
* **Source quotes, both branches.** Every line cited in §1 opened in quinn-proto 0.11.19 patched by `scripts/patch_crate.sh`:
  `mod.rs` 3078–3080, 1840, 3051, 3062, 3116, 1547–1548, 1559, 3111, 2842 (the PathResponse arm stops `Timer::PathValidation`),
  1615, 1705, 1733, 1811, 626; `paths.rs` 72, 116, 120–121, 160, 182, 321, 348, 350; `config/transport.rs` 384;
  `congestion/bbr/mod.rs` 534, 648; `pacing.rs` 92: each says what the page quotes. The ACK delay cap is `mod.rs` 1542–1545.
  RFC 9000 §9.4 (both quotes) and RFC 9002 §5.1 and §5.3's MUST read verbatim at rfc-editor.org.
* **Rows recomputed.** `trace_read.py emulator` on the run artifact's full `server.log.gz` gives the committed
  `trace-read.jsonl` byte for byte; `namespaces` and `waits` on the committed dirs likewise (new and nat). Every figure of §3's
  two tables recomputed from them: 5.59 (5.30–5.85), 5.05 (5.04–5.08), +0.50 (+0.24 to +0.79) 6 of 6, samples 4.99–5.03 s,
  smoothed 8–35 → 631–655 ms, back 0.33–0.91 s, validated 0.7–2.7 ms, lost 0.65–2.6 ms, no PTO, pacing 15–108, window 0
  (41), 73–534 kB against 1.22–1.40 MB; namespaces −0.010 (−0.019 to −0.003), −0.015 (−0.021 to −0.014), 2 of 32 stale.
  Try 1's example is in the trace: `Ack { largest: 5277, delay: 625501 }` at 15:09:27.347532, then `migration initiated`.
* **The cause** is named as far as the trace shows it: the stale sample, the pacer's blocks and the bytes; the masqueraded
  prediction's failure is said as refuted. **Rules**: workflow `push` to the row's branch only, `contents: read`, no
  secret, actions pinned by commit; only `lab/` and `docs/` touched; trace_read tests pass (2), by_case tests pass.
* **Gate**: not run here (prerequisites step: no WASM build in this container, `gate.log`); **CI did not run** a gate
  (PR 968's base is not a release branch: checks `kind` skipped, `plan` green). Comment budget ok. Merged onto
  `claude/reconnect-keeps-dead-wifi` in a scratch tree: clean, `docs/lines/native.md` at 12 288 bytes.

## Blocker

**B1. The earlier results that rest on one address are not marked.** The brief asks that "each earlier result that
rests on one address is marked". In `reconnect-after-a-loss.md` only `both` is: §6's move against the reconnect (NQM,
"the move's edge is that part of a frame") and §9's `lost`, `back`, `silent` and `port` cells carry no mark that the
server kept the path's RTT and window (`from_previous`), though the new page's own table (§1, question 2) says a new
address resets both at `lost` and `back`. The corrected recommendation now rests "on the gain alone", the 0.20 s at
Wi-Fi's return in a fill, itself a kept-branch result whose new-address value theory puts lower (one round trip at the
333 ms pace, startup from the initial window); `design.md`'s evidence line says 0.20 s unscoped. Fix: one mark at §6's
result and at §9's table or its rule, the recommendation's gain scoped, `design.md`'s line the same.

## Major

**M1. The ACK delay cap is untested.** Mutant: `rtt.update(delay, sample)` for `rtt.update(min(delay, MAX_ACK_DELAY_S),
sample)` in `connection_events` passes both tests (the first test feeds the capped 0.025 itself). Without the cap the
reader reports a smoothed RTT near 30 ms after the outage: the opposite of C1. The committed numbers stand (made with the
cap, as `mod.rs` 1542–1545 does). Fix: a test through `connection_events` with the trace's `delay: 625501`.

## Minor

* m1. §3's verdict: "a sixteenth to a third of what the link carries": the rows give 73–534 kB of 1.25 MB, 6–43 %.
* m2. "18 to 79 times its value before": from the rows 19–76 (655.2/33.6 … 630.5/8.3).
* m3. "at all 12 migrations here": the full trace has 15 `migration initiated`, all `127.0.0.1`: the 6 moves' 12 and the
  reconnect's old connection in tries 3, 6 and 11.
* m4. The page names a queue row (`STALE-ACK-RTT-FIX`) in `docs/` (CLAUDE.md §Names): "a fix is queued".
* m5. The RFC 9002 §5.3 quote "loss of previous acknowledgments … are considered effectively part of path delay" splices
  two sentences; verbatim: "such as scheduler latency at the peer or loss of previous acknowledgments." and "Therefore,
  these extra delays are considered effectively part of path delay and incorporated into the RTT estimate."
* m6. "+0.50 median" is `by_case.py`'s lower median of six differences (498 ms); their midpoint is 0.54 s. Say which.
