# A jump during a fill: what the asked frame waits behind, and whether the client's stop removes it

Protocol written 2026-12-22 by the session that built the change and the rig; the decision rule below is the brief's,
fixed before this session started. Rig: [`lab/htj2k-transports/`](../../../lab/htj2k-transports/README.md), *A jump
during a fill*. Behind it: [`exact-frames-under-loss.md`](exact-frames-under-loss.md) §11 (*measured*): a jump to a far
frame during a download shows in 1.8–3.9 s on this client and in 0.95–1.35 s on HTTP/2 and HTTP/3, clean links
included.

## 1 · The decision

Whether the TypeScript client stops, on a jump, the media streams of the fill's frames the new want dropped
(`stopFrames`, `client/transport/ts/frame-session.ts`, called by the downloader when a want leaves its run). Two
candidates, simplest first: **WT1** stops the frames in flight at the jump (`4bb4789f9`); **WT** also stops, at its
head, each such frame that arrives after the jump and before the next fill (`d6959ad1c`), added after the pilot (§2).
The rule is applied to each; the simplest that passes is proposed.

| outcome | leads to |
| --- | --- |
| **P**: J at least 100 ms sooner than today on every form, and neither F (the plain fill) nor S (the scroll) worse beyond the noise | proposed for the product: the draft PR goes to review |
| **N**: J not 100 ms sooner on some form | not proposed; the next change (the brief's "others") is the server's send window, only with the reason the client's stop is not enough |
| **W**: J sooner but F or S worse | not proposed as is; the cost is named and the stop narrowed |

The **noise** is the A/A rule of `lab/scripts/aa_rule.py` at `--bar 0.05`, run 2 confirming run 1, with today's client
twice (`WT0`, `WT0'`) as reference and A/A. "100 ms sooner" is the difference of medians, today's minus the change's,
in each run of each form.

## 2 · Where the wait goes

**Measured** (§11's counted rows, `lab/htj2k-transports/rows/counted/c40-run-1.jsonl`, `c150-run-1.jsonl`,
`r1-40-run-1.jsonl`, 10 jump visits each, read 2026-12-22): on every WT jump visit, frame 5 lands before frame 40 at
40 ms (2 of 10 `r1-40` visits: 5 and 6), and frames 5–6 or 5–7 at 150 ms. No H2 jump visit lands a fill frame before
frame 40. At `c40` WT's frame 5 lands 0.8–1.6 s after the ask and frame 40 at 1.8–2.8 s; frame 40 alone is 0.85 s of the
link (2 123 432 B at 20 Mbit/s, derived).

**Sources** (quinn-proto 0.11.19 and quinn 0.11.11, the versions in `Cargo.lock`, read 2026-12-22):

* The send window: `send_window: (8 * STREAM_RWND).into()` with `STREAM_RWND = MAX_STREAM_BANDWIDTH / 1000 *
  EXPECTED_RTT`, `MAX_STREAM_BANDWIDTH: u32 = 12500 * 1000; // bytes/s`, `EXPECTED_RTT: u32 = 100; // ms`
  (`src/config/transport.rs`): 10 000 000 B (derived); the server sets none (`TransportTuning::default`,
  `send_window: None`). A write is limited by `self.send_window.saturating_sub(self.buffered_data)`
  (`src/connection/streams/state.rs`, `write_limit`).
* A reset gives the window back: "Restore the portion of the send window consumed by the data that we aren't about to
  send" (`src/connection/streams/mod.rs`, `reset`). A peer's STOP_SENDING alone only records `stop_reason`
  (`send.rs`, `try_stop`); quinn resets when the stream is dropped: `Err(FinishError::Stopped(reason)) => { if
  conn.inner.send_stream(self.stream).reset(reason).is_ok()` (`quinn/src/send_stream.rs`, `Drop`). The server drops a
  stopped frame's stream both while writing it (`write_frame` returns the stop) and after (`stopped()` resolves, the
  task ends): `server/src/transport/link.rs`.
* Asks outrank every fill frame (`take_ask_priority`, `link.rs`); quinn sends the higher priority's data first.

**Theory, not measured.** The server writes fill frames until 10 MB are buffered unacknowledged, about four and a half
frames of 2.1 MB. An ask's frame is written into quinn only when the window has its room: it waits for about one
frame's bytes to be acknowledged (~0.85 s at 20 Mbit/s), then outranks what is buffered. J ≈ 0.85 + 0.85 s plus the
round trip, ~1.75 s at 40 ms: §11's 1.8 s. At 150 ms the queue overflows (§11) and acknowledgements come slower, so
the wait for room is longer. The HTTP/3 arm uses the same sender and is fast because aborting a `fetch` resets its
request stream, which returns the window.

**Pilot, 2026-12-22 (measured, not counted)**: run 51069583218 at `6da0e0e11`, `c40` and `c150`, two rounds, Chrome's
net log and the server's `link` debug lines on every visit (they slow it; no time from it is a result). In the net
logs of the `move` visits, several fill streams carry bytes at once well before the jump: at `c40` frame 5's stream
started 3.4 s and frame 6's 2.5 s before frame 4's last byte; at `c150` frames 5–9 were all in flight. Today's client
(`WT0`): frame 40's first byte comes 0.76 s (`c40`) and 1.0 s (`c150`) after the jump, and the fill frames in flight
take 2.1 MB (`c40`) and 5.5 MB (`c150`) of the link before frame 40's last byte. With the stop of frames in flight (the
pilot's `WT`, the client `WT1` runs below): frame 40's first byte at 0.28 s and 0.50 s, and at `c150` the stopped
frames' last bytes come 0.25 s after the jump, but fill frames the server had buffered and not yet started then start, and share the link with frame
40: 0.9 MB (`c40`) and 2.9 MB (`c150`) of them before frame 40's last byte. The server's log says the fill read frames
0–11 before the jump ended it (`fill_hits=12`) and no stop reached a frame while the server was writing it: every
frame stopped had been written into quinn whole. Rows and logs: artifact of that run, not committed (131 MB). J in
the pilot: that client 1.39 and 1.07 s against `WT0` 1.78 and 1.80 at `c40`; 2.32 and 2.37 s against 2.46–3.51 at `c150`;
H2 and H3 0.95–1.25 s.

**Theory, from the pilot.** Fill frames interleave on the wire although each later one ranks below the earlier: a
stream is held to the receive window the browser grants it, and quinn fills the rest of the congestion window from
the streams below (not measured: Chrome's per-stream window is not read here). The frames that started after the stop
are why `WT1` leaves most of the gap at 150 ms; stopping each at its head (`WT`) takes their bytes off the link one
round trip after they start.

**What the client's stop can reach.** Only frames whose stream has delivered its envelope head: the one being sent,
and any whose first bytes arrived. Frames buffered at the server but not yet sent have no stream the client sees. The
stop frees the frame in flight's unsent bytes (~2 MB at the ask, since the ask goes as frame 4 lands), which is the
room frame 40 needs; the frames buffered behind stay buffered and are sent after frame 40 (*theory*).

## 3 · Arms, kinds and metrics

One machine a form, `dbts_b1` frames 0–15 and 40, the relay at 20 Mbit/s with a 100 ms tail-drop queue, no loss, one
way 20 ms (`c40`) and 75 ms (`c150`) (§4 of `exact-frames-under-loss.md`), BBRv1 on every arm, as there.

| arm | client | server |
| --- | --- | --- |
| `WT0`, `WT0'` | the client before the change (`client/` at `3f1c108eb`, = `claude/release-v0` `aa8e4958e`), reference and A/A | the series-server at this branch's tip (unchanged) |
| `WT1` | the stop of frames in flight (`client/` at `4bb4789f9`) | the same |
| `WT` | this branch's client: the stop, in flight and at the head of a late arrival (`d6959ad1c`) | the same |
| `H2`, `H3` | the fetch carrier, as §5 there | nginx, the server's HTTP/3 path, as §5 there |

| kind | the visit | metric |
| --- | --- | --- |
| `plain` | the want 0–15 | **F**: dial → frame 15's last byte |
| `move` | at frame 4's landing the **want becomes frame 40**, as the viewer's jump does | **J**: the want's move → frame 40's last byte |
| `back` | as `move`, then at frame 40's landing the want becomes 5–15 | **B**: the want's return → the last of 5–15; the server→client packets the relay carried over the visit |
| `scroll` | the want `[k..15]`, `k` one up a second from the dial | **S**: dial → frame 15's last byte |

Ten counted rounds a run, two runs a form, six arms (`WT0`, `WT0'`, `WT1`, `WT`, `H2`, `H3`) and four kinds, arms in a Williams order (`lab/order.mjs`), 10 s idle between visits, a
fresh relay, server and browser a visit, visit timeouts from the pilot (3× the slowest arm's median).

## 4 · Predictions (theory), and what refutes each

| cell | prediction, median ratio `WT` ÷ `WT0` | refuted by |
| --- | --- | --- |
| J (`move`), `c40`, `WT1` | ×0.55–0.80 (the pilot's ×0.6–0.78) | a ratio above 0.85 in either run |
| J (`move`), `c40`, `WT` | ×0.50–0.65 (≈ 0.95–1.1 s, H2's) | above 0.75 |
| J (`move`), `c150`, `WT1` | ×0.65–0.85 | above 0.90 |
| J (`move`), `c150`, `WT` | ×0.35–0.55 | above 0.70 |
| F, both forms, both | ×0.97–1.03: a plain fill stops nothing | outside |
| S, both forms, both | ×0.95–1.03: a scroll stops a frame only when it passes it in flight | above 1.03 |
| B, both forms, both | ×0.75–1.0: frames 5–15 are fetched again either way, and the frames not stopped come late and are dropped | above 1.05 |
| server→client packets, `back`, both | within ±10 % of `WT0`: today's late frames, dropped, cost about what the stop's re-sent bytes cost | outside |

The informing kind `jump` (§11's ask, the want unchanged) is not run: the stop is not on that path, and the pilot's
stop of frames in flight reads 1.88 and 2.68 s there against 1.81 and 1.78 for `WT0` at `c40` (two visits, no claim).

## 5 · Fixtures and limits

`dbts_b1`, one series of one dataset, HTJ2K lossless, frames of ~2.1 MB; GitHub's `ubuntu-24.04` runners (4 vCPU),
headless Chrome as the runner has it; the relay's model, no loss, two round trips, 20 Mbit/s; BBRv1 on every arm. The
stop is the TypeScript client's alone: the WASM client does not stop (`docs/CLIENTS.md` §The seam), and nothing here
measures it. Nothing about a phone, a radio, loss, Firefox or Safari.

## 6 · Results

None yet.
