# A jump during a fill: what the asked frame waits behind, and whether the client's stop removes it

Protocol written 2026-12-22 by the session that built the change and the rig; the decision rule below is the brief's,
fixed before this session started. Rig: [`lab/htj2k-transports/`](../../../lab/htj2k-transports/README.md), *A jump
during a fill*. Behind it: [`exact-frames-under-loss.md`](exact-frames-under-loss.md) §11 (*measured*): a jump to a far
frame during a download shows in 1.8–3.9 s on this client and in 0.95–1.35 s on HTTP/2 and HTTP/3, clean links
included.

## 1 · The decision

Whether the TypeScript client stops, on a jump, the media streams of the fill's frames the new want dropped
(`stopFrames`, `client/transport/ts/frame-session.ts`, called by the downloader when a want leaves its run).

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
| `WT` | this branch's client: the stop | the same |
| `H2`, `H3` | the fetch carrier, as §5 there | nginx, the server's HTTP/3 path, as §5 there |

| kind | the visit | metric |
| --- | --- | --- |
| `plain` | the want 0–15 | **F**: dial → frame 15's last byte |
| `jump` | §11's: at frame 4's landing frame 40 is **asked**, the want unchanged | J (informs: the stop is not on this path) |
| `move` | at frame 4's landing the **want becomes frame 40**, as the viewer's jump does | **J**: the want's move → frame 40's last byte |
| `back` | as `move`, then at frame 40's landing the want becomes 5–15 | **B**: the want's return → the last of 5–15; the server→client packets the relay carried over the visit |
| `scroll` | the want `[k..15]`, `k` one up a second from the dial | **S**: dial → frame 15's last byte |

Ten counted rounds a run, two runs a form, arms in a Williams order (`lab/order.mjs`), 10 s idle between visits, a
fresh relay, server and browser a visit, visit timeouts from the pilot (3× the slowest arm's median).

## 4 · Predictions (theory), and what refutes each

| cell | prediction, median ratio `WT` ÷ `WT0` | refuted by |
| --- | --- | --- |
| J (`move`), `c40` | ×0.45–0.65 (≈ 0.95–1.1 s against ≈ 1.8 s) | a ratio above 0.80 in either run |
| J (`move`), `c150` | ×0.30–0.55 | a ratio above 0.80 |
| J (`jump`), both | ×0.95–1.05: nothing is stopped on the ask path | outside |
| F, both | ×0.97–1.03 | outside |
| S, both | ×0.97–1.03 | outside |
| B, both | ×0.9–1.2: frames 5–15 are fetched again either way; the stopped frame's bytes are sent twice | outside |
| server→client packets, `back` | `WT` at most ~1 500 packets (one frame, ~2 MB) above `WT0` | more |

## 5 · Fixtures and limits

`dbts_b1`, one series of one dataset, HTJ2K lossless, frames of ~2.1 MB; GitHub's `ubuntu-24.04` runners (4 vCPU),
headless Chrome as the runner has it; the relay's model, no loss, two round trips, 20 Mbit/s; BBRv1 on every arm. The
stop is the TypeScript client's alone: the WASM client does not stop (`docs/CLIENTS.md` §The seam), and nothing here
measures it. Nothing about a phone, a radio, loss, Firefox or Safari.

## 6 · Results

None yet.
