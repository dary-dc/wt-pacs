# LIST-W-CAUSE-REVIEW: findings

*Blind review, 2027-01-02, of `docs/queue/LIST-W-CAUSE/page.md` at `9b08dc9bd4` (theory and ORDERED-LIST-ONLY-TRIAL's
rows, no run). The reviewer wrote none of it.* Fixtures, as the page's: the trial's counted rows
`lab/want-message/rows/lists-only-against-today.jsonl` at `382e57a91e` (simulated links through one user-space relay,
`dbts_b1` padded to 2.08–2.20 MB a frame, one container, headless Chromium, `bbr-bound`, ten rounds); quinn-proto 0.11.19
as published on crates.io, against the branch's five patches in `patches/`.

**Verdict: holds.** No blocker for LIST-W-ARMS. The cause, the f140 explanation, PR 1108's effect as its model gives it,
and §5's predictions all check. The arms LIST-W-ARMS inherits are the page's: 2, 4 and 6 MiB and the handshake rule under
today's controller, then PR 1108 as a second factor at c55, c725 and f140. One number in §4's table is wrong (m1). It
does not reach the predictions, and it makes the page's own conclusion about 2 MiB at f140 stronger, not weaker.

## What was redone

1. **The three scripts** rerun on the rows. `ahead.txt`, `cwnd.txt` and `predict.txt` come out byte for byte the same.
2. **Frames ahead, counted a second way** ([`ahead_by_landing.py`](ahead_by_landing.py) → [`ahead_by_landing.txt`](ahead_by_landing.txt)).
   It counts the frames that landed after the stop and before the wanted frame's first landing, instead of using the step's
   wait. This gives the same count by n in all 18 c55, c725 and f140 cells (measured).
3. **Loss** (measured): `path.lost` is 0 in every non-void L visit at c725, c55 and f140. That is 564 visits, not the page's 600 (m4).
4. **The links** (read, `against-today.mjs`): c55 has a 725 ms queue, so B is about 9.3 MB. W binds before the buffer
   does, as the page says. f140 has a 200 ms queue. W is `--send-window-bytes` 2097152 and 6291456 in the rows' flags.
5. **quinn's window accounting** (read, crates.io 0.11.19). `write_limit` is `(self.max_data - self.data_sent)
   .min(self.send_window.saturating_sub(self.buffered_data))`. `buffered_data` is "Total quantity of outgoing data
   retained in send buffers, including acknowledged data". `SendBuffer::buffered` is `unacked_len + front_trimmed`, so a
   chunk is held until all of it is acknowledged. None of the five patches touches `streams/state.rs`'s limit or
   `congestion/bbr`. The one that touches `send_buffer.rs` and `state.rs` only adds `unsent_len` and `unsent_bytes`. The
   page's bound follows from this: at most min(C, W) in the network plus the frame being written.
6. **The loop** (read, `link.rs` at `382e57a91e`). `room()` is `unsent_stream_bytes() < SHALLOW_SEND_BUFFER`, and `send`
   awaits `write_all_chunks` for the whole frame before returning. The list is read only between frames, as the page says.
7. **`bbr-bound`** (read, `loss_bound.rs`). `window()` is the inner window, min'd with `cap()` only once `inflight_hi` is
   set. `inflight_hi` is set only on the loss path. With no loss it passes quinn's window through unchanged.
8. **BBR's target** (read, `congestion/bbr/mod.rs`). `get_target_cwnd` is `gain × min_rtt × bw`. `calculate_cwnd` adds
   `max_ack_height` at full bandwidth. The page puts `gain × bdp` in code quotes, which reads as verbatim. The code says
   `gain as f64 * bdpf` (m5).
9. **Arithmetic redone (derived).**
   * R·m: 0.708 MB at c55, 0.335 MB at c725, 4.03 MB at f140.
   * C ÷ R·m: 3.6–3.7 at c55, 3.6–3.9 at c725, 3.8–4.1 at f230.
   * ⌈W ÷ F⌉ + 1: 4 for 6 MiB, 2 for 2 MiB.
   * F ÷ R at 103 Mbit/s: 0.167 s.
   * f140: 4 × 77.5 − 2 × 145 = +20 ms.
   * PR 1108's C = 2 R·m + 12 kB: 1.43, 0.68, 0.59 and 8.07 MB.
   * The handshake rule's W on all six links, and every worst-case cell but m1.
10. **PR 1108** (read) is open, `claude/bbr-bandwidth-sample` into `claude/release-v0`. Its review on file (FIX-2-REVIEW)
    gives "The ProbeBw window is 2 × BDP" and "The ack height is ≤ 12 kB, or 259 kB with 20 ms batches". At 259 kB, C at
    c55 is 1.67 MB, still under 2 MiB, so §3's conclusion holds either way (derived).
11. **LIST-IN-THEORY §4** as quoted: it matches the page's line 219–220, apart from the capital letter.

## Findings (none blocks)

* **m1, a wrong worst case.** In §4's table, 2 MiB at f140 gives 0.15 s. The formula (min(W, R·m + B) + F) ÷ R assumes
  the link's rate, but at f140 W < R·m, so W sets the rate (the page's own §2: 145 ms a frame). The worst case is then
  (W + F) × m_e ÷ W = 4.25 MB × 0.143 s ÷ 2.10 MB ≈ **0.29 s** (derived, with predict.py's m_e). That is the same as
  6 MiB's 0.29 s. So at f140, 2 MiB bounds nothing and costs fill. This is stronger against 2 MiB than the table reads.
  The worst-case column needs ÷ min(R, W ÷ m_e), not ÷ R. No other cell changes: every other W is at or above R·m.
* **m2, x at f140.** §2 gives the time to the first landing as 55 against 48 ms. From the rows it is 51 against 42 ms
  (medians, both counts, measured), +9 ms rather than +7. This gives +29 against the measured +23 and +28. The
  explanation stands, and the printed outputs do not carry x.
* **m3, a formula in the table.** The c55 L2 row says "W ÷ R + m ≈ 163 ms". The number is W ÷ R alone
  (2.097 ÷ 12.875 MB/s = 163 ms). W ÷ R + m would be 218 ms.
* **m4, counts.** The page says "600 L visits" without loss; it is 564 non-void visits. "115 Mbit/s" for 2 MiB at f140
  comes out as 117–119 by the page's own two forms (W ÷ 141 or 143 ms).
* **m5, a code quote.** `gain × bdp` is a paraphrase, not a quote (see item 8).
* **m6, the proposed LIST-DESIGN line.** "quinn's published BBR keeps C at 3.6–4 × R·m" holds for the end-of-visit
  medians on c725, c55 and f230 only. At f140 the medians are 19–50 MB, 5–12 × R·m: Startup held by W. The tails reach
  70–75 MB at c55 (`cwnd.txt`). The line should say "median, near and neighbouring links". A design page should not read
  it as a bound.

Each is a number or a wording in a theory page that LIST-W-ARMS does not run on. Under §Rules of this file ("one row
gathers such minors"), they are gathered, not given a fix row. m1's corrected figure is above, for LIST-W-ARMS and
LIST-DECISION-PAGE to use.

**Check before LIST-W-ARMS:** none beyond §5. Its prediction 5 (f140: 2 MiB −0.00 to −0.03 s on JUMPS) already carries
the W-limited rate through `predict.py`'s i = max(F ÷ R, F × m_e ÷ W). That is also why m1 does not reach it.

## For the owner, in plain words

The explanation is sound. When the reader stops on a frame, what has to arrive first is what the server has already
committed to the network, plus the one frame it is in the middle of writing. quinn's congestion controller lets about
four times the path's capacity into the network. On the cellular link to the neighbouring country, that is more than
2 MiB, so the send window is what holds the queue back there. I recounted the frames from the trial's own records and
got the same counts. I reread quinn's code and it does what the page says. The page's predictions for the next run
follow from its numbers.

One figure in its table of options is wrong, and it cuts against 2 MiB. On the far fast link, 2 MiB does not halve the
worst wait: it is about the same as 6 MiB (0.29 s), because a window that small also slows every frame down. The other
slips are small: a count, a timing off by a few milliseconds, and a formula label. The next run can go ahead as
planned.
