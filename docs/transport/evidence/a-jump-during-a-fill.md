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

### The scroll, decided: a rerun (amended 2026-12-22, before its rows)

§6's first run left S `not conclusive` for both candidates (n = 10: `aa_rule.py`'s smallest decidable difference 6.55 %
at the A/A's sd 0.035, above the 5 % bar), so it did not decide §1's "S not worse beyond the noise". This rerun decides it,
nothing else.

* **Kind** `scroll` only; **arms** `WT0`, `WT0'`, `WT1`, `WT` (H2 and H3 are not in the rule); `WT` is `d6959ad1c`'s
  client, unpacked over `client/` by the workflow since the branch's tip reverted it (the server is the tip's, unchanged).
* **Forms** `c40` and `c150`, two runs each, **20 rounds a run** (`mdl` 4.4 % at sd 0.035, derived), arms in a Williams
  order (period 4: five squares a run); the rig, the 10 s idle and the visit timeouts of §3 unchanged.
* **Verdict** per form and arm: `aa_rule.py --confirm --bar 0.05` against `WT0`, `WT0'` the A/A, run 2 confirming run 1.
  `tie` or `better` on both forms: P stands for that arm. `worse` on a form: outcome W for that arm, its cost named and
  the stop narrowed, nothing proposed as is. `not conclusive`: P stays provisional on S, said so wherever it is claimed.
* **Prediction (theory)**: a tie, ×0.97–1.03, both arms, both forms. The want moves one frame a second, the fill lands one
  every ~0.9 s, so the frame a move drops has nearly always landed and the stop seldom fires. Refuted by a median ratio
  outside ×0.97–1.03 in either run, or by any `worse`. §6's first run already sits at its edge (`WT1` ×1.02 at `c40`, ×1.038
  at `c150` run 2).
* Rows: `lab/htj2k-transports/rows/jump-wait/scroll/`; `summary.md` and `aa/` from `jump_wait_summary.py` as in §6.

## 5 · Fixtures and limits

`dbts_b1`, one series of one dataset, HTJ2K lossless, frames of ~2.1 MB; GitHub's `ubuntu-24.04` runners (4 vCPU),
headless Chrome as the runner has it; the relay's model, no loss, two round trips, 20 Mbit/s; BBRv1 on every arm. The
stop is the TypeScript client's alone: the WASM client does not stop (`docs/CLIENTS.md` §The seam), and nothing here
measures it. Nothing about a phone, a radio, loss, Firefox or Safari.

## 6 · Results, 2026-12-22 (measured)

Run by the session that built the arms and wrote this page (a limit: no blind run). Counted run 51080786196 at
`e1b08c51a`, every row citing the page at `e939c902b`; each form and run one job on its own GitHub-hosted
`ubuntu-24.04` runner (4 vCPU), the four jobs at once, nothing compared across machines; headless Chrome
158.0.8127.88. 960 visits, 10 rounds × 6 arms × 4 kinds a job; 0 `TIMEOUT`; 1 `VOID` (`c150` run 2 round 5, H3
`move`: relay guard p99 1.33 ms). The busiest core over a visit: median 0.11, max 0.43. As in §11 of the exact-frames
page, at 150 ms every QUIC visit overflows the relay's queue and every H2 visit too (a few hundred packets); at 40 ms
6–9 of 20 WT `move` visits do. Rows: `lab/htj2k-transports/rows/jump-wait/` (`FORM-run-N.jsonl`; `summary.md` and
`aa/` recomputable: `python3 lab/htj2k-transports/jump_wait_summary.py OUT rows/jump-wait/c*-run-*.jsonl`); the
pilot's rows in `pilot/`.

**Medians in s, runs 1 / 2; ratio to `WT0`; `aa_rule.py --confirm` against `WT0` with `WT0'` as A/A** (`B` better,
`T` tie, `n` not conclusive, `W` worse):

| form | metric | `WT0` | `WT1` | `WT` | H2 | H3 | `WT1` · `WT` · H2 · H3 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c40` | J | 1.85 / 1.81 | 1.15 / 1.09 (×0.60–0.61) | 1.16 / 1.08 (×0.59–0.64) | 0.95 / 0.96 | 1.02 / 0.98 | B · B · B · B |
| `c40` | F | 14.46 / 14.53 | 14.42 / 14.41 | 14.40 / 14.41 | 14.73 / 14.72 | 14.43 / 14.50 | T · T · W · T |
| `c40` | S | 14.89 / 14.88 | 15.19 / 15.17 (×1.02) | 15.61 / 14.91 (×1.00–1.01) | 15.70 / 15.69 | 15.66 / 15.69 | n · n · n · n |
| `c40` | B | 13.18 / 13.43 | 11.54 / 11.62 (×0.86–0.87) | 9.93 / 9.97 (×0.74–0.76) | 10.12 / 10.12 | 9.96 / 9.94 | B · B · B · B |
| `c150` | J | 3.33 / 3.07 | 2.41 / 2.30 (×0.73–0.79) | 1.50 / 1.49 (×0.46–0.49) | 1.06 / 1.06 | 1.21 / 1.24 | B · B · B · B |
| `c150` | F | 15.04 / 14.88 | 15.04 / 14.88 | 14.99 / 14.91 | 15.74 / 15.75 | 14.93 / 15.52 | T · T · W · T |
| `c150` | S | 18.26 / 17.90 | 18.10 / 18.52 (×1.01–1.04) | 18.10 / 17.82 (×0.98–0.99) | 15.20 / 15.12 | 15.99 / 16.06 | n · n · B · B |
| `c150` | B | 10.75 / 11.35 | 10.90 / 11.04 (×0.99–1.00) | 10.13 / 10.12 (×0.89–0.94) | 10.42 / 10.42 | 10.20 / 10.20 | n · B · B · B |

J sooner than `WT0`, difference of medians: `WT1` 696 / 721 ms at `c40`, 924 / 769 ms at `c150`; `WT` 686 / 726 and
1 825 / 1 577 ms. The server→client packets of a `back` visit, ratio to `WT0`: `WT1` ×0.87 (`c40`) and ×0.95–0.96
(`c150`), `WT` ×0.78–0.88 and ×0.90–0.91: the stop sends fewer packets, not more. This is a proxy for the brief's count, the bytes
of a stopped frame sent again: the rows hold the relay's packets of the whole visit, not bytes per frame, so the re-sent
bytes are not separated from the late frames today's client takes whole (not measured).

**The rule** (§1): both candidates pass on both forms (J at least 0.69 s sooner in every run, `better`; F `tie`; S
`not conclusive` in this run, n = 10, which did not decide it: a `tie` for both on both forms in the rerun below, n = 20). **Outcome P.** By §1 the simpler, `WT1` (the stop of frames in flight,
`4bb4789f9`), is proposed; the branch's tip is that client (`d6959ad1c` reverted). `WT` (frames arriving after the jump
stopped at their head too) is a further 0.85 s at `c150` and ties `WT1` at `c40`; its back is ×0.89–0.94 where `WT1`'s
is not decided: the owner's choice, one commit.

**Against §4's predictions** (median ratios, each run): J holds in all four cells (`WT1` `c40` 0.60–0.61, `c150`
0.73–0.79; `WT` `c40` 0.59–0.64, `c150` 0.46–0.49). F holds (0.994–1.001). S is **refuted** in one cell, `WT1` at `c150` run 2 (×1.038,
above 1.03); it holds in the other seven, and in all eight of the rerun below. B holds, `WT` at `c40` a little below the band (×0.74). Packets miss at `c40` (`WT1` ×0.87, `WT` ×0.78–0.88,
not ±10 %): today's client takes the late frames whole and drops them, which costs more than the stop's re-sent frame.

### The scroll rerun, 2026-12-22 (measured)

Run by the same session as above (not blind). Counted run 51110716553 at `5bffbbe85`, every row citing the amended page at
`d060f42f0` (on the remote before the run's commit); one job a form and run on its own `ubuntu-24.04` runner, the four at
once; Chrome 158.0.8127.88. 320 visits, 20 rounds × 4 arms a job, kind `scroll` only; 0 `VOID`, 0 `TIMEOUT`, no failed or
inexact frame. The busiest core over a visit: median 0.08–0.28, max 1.0 in one `c150` visit, 0.5 or under in every other.
The relay's queue overflowed in all 160 `c150` visits and 34 of 160 at `c40`, as in the first run. Rows:
`lab/htj2k-transports/rows/jump-wait/scroll/` (`summary.md`, `aa/`).

| form | `WT0` | `WT0'` (A/A) | `WT1` | `WT` | `aa_rule.py --confirm --bar 0.05`, `WT1` · `WT` |
| --- | --- | --- | --- | --- | --- |
| `c40` | 14.89 / 14.88 | ×1.000 / ×1.000 | 15.17 / 15.17 (×1.019 / ×1.019) | 14.91 / 14.92 (×1.002 / ×1.001) | tie · tie (sd 0.035, mdl 4.4 %) |
| `c150` | 18.22 / 17.78 | ×0.995 / ×1.006 | 18.24 / 18.17 (×0.999 / ×1.022) | 17.72 / 17.97 (×0.974 / ×0.999) | tie · tie (sd 0.027, mdl 3.3 %) |

Medians of S in s, runs 1 / 2, and the median ratio to `WT0` by round. **S is a tie for both candidates on both forms:
outcome P stands, for `WT1` and for `WT`.** Against the rerun's prediction (×0.97–1.03): it holds in all eight cells.
`WT1` ends a scroll at `c40` 0.28 s later in each run (×1.019), here and in the first run (×1.02): inside the 5 % bar, so
the rule calls it a tie; `WT` does not show it (×1.00). *Corrected 2026-12-22:* this said "why `WT1` alone does is not
explained"; it is a reproduced cost of that stop, no stop falling on a wanted frame (§7). §7's visits show an asked
frame crossing the link twice in `WT1` and, less, in `WT`, so why `WT` does not pay it is not explained (§7, outcome X
for that difference).

**Where the wait goes, now.** Of today's gap to H2 (0.85–0.90 s at `c40`, 2.0–2.3 s at `c150`) the stop closes 0.70–0.72 s
at `c40` and, at `c150`, 0.77–0.92 s (`WT1`) or 1.58–1.83 s (`WT`). What is left to H2 (`WT` 0.12–0.21 s at `c40`, 0.43–0.44 at `c150`) is not
separated here (*theory*: the frames the server had buffered and not started reach the client a round trip after the
jump and are stopped a round trip later, and the asked frame's room in the send window).

**Limits.** One series, `dbts_b1`; two clean forms of the relay's model at 20 Mbit/s; BBRv1; runners, not a phone;
Chrome 158 only; the TypeScript client only (the WASM client does not stop, `docs/CLIENTS.md` §The seam); a
`move` is a want of frame 40 alone, where the viewer's want is a window around it, so a frame in flight inside that
window is kept and goes on taking the link (not measured). The run was not blind (§6's first line).

**For the owner, in plain words.** When the reader jumps to a far image while a series is loading, our viewer kept
downloading the images it had already started and showed the new one only after them. Now it tells the server to
stop those images, and the jump shows about 0.7 s sooner on a short round trip and 0.8–0.9 s sooner on a long one,
at no cost to a normal load. A slow scroll on the short round trip ends 0.28 s later (15.2 s instead of 14.9 s) in all four
runs: not noise, but a real cost of this stop. We looked for its cause (§7): the stop never drops an image the scroll
still needs, and after it some images come down twice, but that happens too, a little less, with the next commit, so
we cannot yet say why the 0.28 s is there. Stopping also the images that start arriving just after the jump (one more
commit) measured a scroll tied with today's, without the 0.28 s, and brings the long round trip's jump to 1.5 s,
close to an ordinary web server's 1.1 s; that commit is your choice. No
server change was needed.

## 7 · The scroll's 0.28 s under `WT1` at `c40`

Opened 2026-12-22 by a session that built neither candidate nor the rig, before any visit of its own. **Decides**
whether `WT1` costs a `c40` scroll for a cause the client can remove, and what the owner is told when choosing between
`WT1` and `WT`. **Outcomes:** **R**, a stop fires on a frame the scroll still wants: fixed behind its test, mutated,
and the scroll rerun as §6's rerun ran, against `WT0`; **I**, a cost inherent to the stop of frames in flight alone:
named, and the owner's choice carries it; **X**, not found: said so, with what was ruled out.

**The rows already held (measured, read 2026-12-22;** §6's rerun, `rows/jump-wait/scroll/c40-run-{1,2}.jsonl`, 40 visits
an arm). A frame's absence from `lastByte` is a stop (the page records any frame's first delivery, wanted or not):

* `WT1` and `WT` stop the same frames: frame 0 (38 and 36 of 40 visits; it would land at 1.08 s, the want leaves it at
  1.0 s) and frame 2 (29 and 30; it would land at 3.03 s, the want leaves it at 3.0 s). No stop of a frame the scroll
  still wants shows in any row: every frame 1 and 3–15 lands in every visit of both.
* Two modes in every arm: S at 14.8–15.2 s, and S at 15.4–18.1 s. In `WT1` the slow mode (11 visits) is exactly the
  visits where frame 2 is not stopped and lands whole at 3.6–5.0 s, after the want left it: a late arrival, which `WT`
  stops at its head. `WT0` and `WT0'` show the slow mode too (15 and 14 visits), so it is not the stop's (not separated).
* In the fast mode, `WT1`'s S is 15.15–15.20 s and `WT`'s 14.79–14.94 s with the same frames stopped; frame 3 lands
  0.09 s later than `WT`'s and frame 6 0.24 s later, the rest keep that 0.28 s. The relay carried 26 431 server→client
  packets in `WT1`'s fast visits (median), 26 113 in `WT0`'s and 26 029 in `WT`'s; no packet overflowed in any of them.
  At `c150`, all visits: 30 486, 30 109 and 29 663. `WT1` receives two frames fewer whole and the link carries about
  320–400 packets more, ~0.4 MB at the rows' ~1.3 kB a packet, ~0.17 s of 20 Mbit/s (*derived*): about the gap.

The rows do not say which frame those bytes belong to. **Net-log visits (behaviour only, no time from them is a
result):** form `c40`, arms `WT0`, `WT1`, `WT`, kind `scroll`, four rounds, Williams order, §3's rig, `--netlog` (Chrome's
net log and the server's `link` debug lines, which slow a visit), as the workflow's `pilot` mode on
`claude/jump-wait-scroll-cost`. Read per visit: each QUIC stream's frame (its envelope head), bytes received, whether
the client stopped it and when, and what the server wrote, ended or re-sent.

**Prediction (theory).** The fast mode's extra ~0.4 MB in `WT1` are bytes of a frame the want no longer holds or the
client already holds (a second copy, or a fill frame arriving after the stop), which `WT` stops at its head and `WT0`
does not receive because the run it belongs to is not cut short. Outcome **I** if so (the late arrivals are what `WT`
adds), **R** if a stop lands on a frame the scroll still wants. **Refuted** if, in `WT1`'s fast-mode visits, no stream
carries more than 0.2 MB to frames neither wanted nor first copies, or if `WT0` receives the same bytes.

### Results, 2026-12-22 (behaviour, not time)

Run 51127097771 at `603bf1af0`, every row citing this section's protocol at `296b14d65` (on the remote before the run);
one `ubuntu-24.04` runner, Chrome 158.0.8127.88; 18 visits, six rounds × `WT0`, `WT1`, `WT` in a Williams order, kind
`scroll` (six, not the protocol's four: `--rounds 6` in `jump-wait-scroll-cost.json` at `603bf1af0`, set after the
protocol and before the run, and not recorded in it; more visits, the same arms, order and kind), no `VOID`, no `TIMEOUT`. The net log slows a visit: 11 of 18 overflowed the relay's queue, against none of
`WT1`'s fast-mode visits in §6's rerun, so no S here is a result. Rows, the server's logs and each stream of each visit
(`netlog_streams.py`'s table): `lab/htj2k-transports/rows/jump-wait/scroll-cost/`; the net logs are the run's artifact,
not committed (24 MB). A stream's frame is read by its size (each of frames 0–15 has its own, from `WT0`'s fill).

Each frame's two copies, by visit (first–last byte at the client, s; "whole" when the stream ended with the frame's
size; the copy that landed first marked ¹). The last column is the bytes of a frame's later copy received after its
first copy was held, frames 1 and 2 summed, ask's copies · fill's copies (*derived*: uniform rate within a stream;
this section's review reproduced it with its own script):

| arm · round | frame 0 stopped (client), s | fill frames read (server) | frame 1, fill's (11) | frame 1, ask's | frame 2, fill's (15) | frame 2, ask's | MB after held: ask's · fill's | S (slowed), s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `WT0` 0 | no | 5 | whole, to 15.30 | 27, 1.05–2.02¹ | 0.74 MB, to 15.60 | 31, 2.02–2.90¹ | 0 · 2.44 | 14.94 |
| `WT0` 1 | no | 5 | whole, to 6.08 | 27, 1.34–2.78¹ | whole, to 16.06 | 31, 2.38–3.73¹ | 0 · 2.78 | 15.46 |
| `WT0` 2 | no | 5 | whole, to 3.04 | 27, 1.54–2.92¹ | whole, to 16.16 | 31, 2.65–3.96¹ | 0 · 1.68 | 15.58 |
| `WT0` 4 | no | 5 | whole, to 2.66¹ | 27, 1.40–3.24 | whole, to 16.23 | 31, 2.87–4.08¹ | 0.67 · 1.59 | 15.84 |
| `WT0` 5 | no | 5 | whole, to 3.09 | 27, 1.47–3.08¹ | whole, to 16.44 | 31, 2.71–3.93¹ | 0 · 1.62 | 16.01 |
| `WT1` 0 | 0.887 | 6 | whole, to 2.09¹ | 31, whole, 2.23–3.92 | whole, to 4.71¹ | 35, whole, 3.52–4.97 | 2.49 · 0 | 16.71 |
| `WT1` 2 | 0.890 | 6 | whole, to 2.08¹ | 31, whole, 2.22–4.32 | whole, to 4.31¹ | 35, whole, 3.51–5.69 | 3.46 · 0 | 17.52 |
| `WT1` 3 | 0.874 | 7 | whole, to 1.76¹ | 31, whole, 1.90–2.91 | stopped at 2.87, 0.89 MB | none | 2.12 · 0 | 15.18 |
| `WT1` 5 | 0.887 | 6 | whole, to 2.81¹ | 31, whole, 2.95–5.48 | whole, to 4.13¹ | 35, whole, 4.40–6.32 | 4.24 · 0 | 17.70 |
| `WT` 0 | 0.875 | 5 | 0.94 MB, to 3.40 | 27, 1.01–2.03¹ | none | 31, 2.03–2.91¹ | 0 · 0.38 | 14.80 |
| `WT` 2 | 0.885 | 6 | whole, to 2.02¹ | 31, stopped at its head, 1.50 MB, 2.16–3.07 | whole, to 4.10¹ | 35, whole, 3.21–4.78 | 2.41 · 0 | 16.35 |
| `WT` 3 | 0.883 | 6 | whole, to 2.02¹ | 31, stopped at its head, 1.50 MB, 2.17–3.06 | whole, to 4.02¹ | 35, whole, 3.20–4.61 | 2.39 · 0 | 16.69 |
| `WT` 4 | 0.889 | 6 | whole, to 2.16¹ | 31, stopped at its head, 1.50 MB, 2.30–3.27 | whole, to 4.16¹ | 35, whole, 3.41–4.82 | 2.49 · 0 | 16.44 |
| `WT` 5 | 0.884 | 6 | whole, to 1.89¹ | 31, stopped at its head, 0.35 MB, 2.03–2.17 | whole, to 9.82 | 35, whole, 2.17–3.70¹ | 0.35 · 1.32 | 15.90 |
| `WT` 1, `WT1` 1 and 4, `WT0` 3 | no: frame 0 lands at 0.88 s, before the move | 15 | whole, to 1.76¹ | none | whole, to 2.64¹ | none | 0 · 0 | 16.83–16.84 |

**What it shows (measured, these 18 visits).** No stop fell on a frame the scroll still wanted: every stop was of frame
0 at the first move, of frame 2 at the third, or of a copy of a frame already held. The client's stop of frame 0
(0.874–0.890 s) came before frame 0's last byte reached it (0.880–1.026 s), but the server had already written all of
it (the reset's final size is the whole frame), so the stop frees nothing; once its stream ends the server's fill goes
on past it ("counts it served (a fill goes on past it)", `docs/WIRE.md`) and reads a sixth frame (a seventh in `WT1`'s
round 3) in every stopped visit but `WT`'s round 0. What the logs separate:

* **Frame 1.** In `WT1` the fill's copy lands first and the ask's copy then crosses whole, 2.12 MB, in 4 of 4 stopped
  visits. `WT` stops that copy at its head, but quinn keeps sending what the server had buffered until the server drops
  the stream (§2's sources), so 0.35–1.50 MB of it cross (4 of 4). In `WT0` the ask's copy lands first in 4 of 5.
* **Frame 2.** In both stopping arms the fill's copy lands first and the ask's copy crosses after it: `WT1` 0.37–2.12 MB
  after the frame was held (rounds 0, 2, 5; round 3 stopped frame 2), `WT` 0.89–0.99 MB (rounds 2–4). `WT0`'s ask's
  copy lands first in 5 of 5.
* **Per stopped visit**, ask's copies after held: `WT1` 2.1–4.2 MB, `WT` 2.4–2.5 MB (rounds 2–4) and 0.35 MB (round 5),
  `WT0` 0–0.67 MB.

What they do not separate: `WT1` and `WT` differ by degree, not by kind (`WT1`'s round 3, 2.12 MB, is below `WT`'s
rounds 2–4). The visits are slowed, so how many of these bytes land in S, and whether `WT1`'s difference from `WT`'s
(−0.4 to +1.8 MB a visit) is the 0.28 s, cannot be read from them; nor why `WT`'s scroll ties `WT0` (×1.00, §6).

**The protocol's refutation clause**, "or if `WT0` receives the same bytes": met in part. `WT0` receives a second copy of
frame 1 whole in 5 of 5 visits and of frame 2 in 4 of 5 (0.74 MB of it in round 0), 1.6–2.8 MB a visit after the frame
was held (*derived*), the same order as `WT1`'s 2.1–4.2 MB. Its second copies are the fill's, not an ask's, and frame
2's ends at 15.6–16.4 s, at or after S. The reading by rank (*theory*: a fill's copy, ranked below every ask, takes only
the room the asks leave, where an ask's copy goes ahead of the frames the scroll wants next) is kept because it is the
one difference in kind between `WT0` and the stopping arms these logs show; it does not separate `WT1` from `WT`, whose
later copies are asks' in both.

**Outcome, with its scope** (*derived* from the above with §6's rows; nothing rerun). **Not R**: no stop fell on a
wanted frame. **I** for `WT1` against `WT0`: the 0.28 s is the stop's own cost (§6; the stop is the arms' one
difference), and its visits show a candidate mechanism, an ask's copy crossing after the fill's copy landed (2.1–4.2 MB
a visit, against `WT0`'s 0–0.67). **X** for `WT1` against `WT`: `WT`'s visits show the same mechanism, less of it
(0.35–2.5 MB), and its scroll ties; what makes the difference is not found. Ruled out: a stop on a wanted frame; a
second ask's copy only `WT1` sends. Two client changes would cut the ask's copies in both arms, neither built nor
measured (*theory*): not stopping a frame whose envelope says few bytes are left, or dropping an ask whose frame has
landed from the fill. The owner's choice between `WT1` and `WT` carries the measured scroll, `WT1` 0.28 s later at
`c40` and `WT` a tie, with its reason not known.

**Limits.** One runner, one form (`c40`), 18 visits slowed by the net log (11 overflowed the queue), four `WT1` visits
with a stop; the stream's frame read from its size (a stopped one's from its reset's final size); frames 1 and 2 only
(the fill's later copies of frames 3 and 4, whole in `WT1` and `WT` and never whole in `WT0`, land at 15.5–18.2 s and are not
counted); the server's buffered bytes read from its fill count, not from quinn. Behaviour only: no time here is a
result.

## 8 · The stop under a keep part, and on the product's viewer

Protocol written 2026-12-22, pushed before its first counted visit, by the session that built the change. Behind it:
`docs/client/evidence/keep-ahead-depth.md` §7 on `claude/keep-ahead-depth` `155ce6e33` (*derived*): under
any keep part (`keepMs` > 0) the stop spared the whole keep order, every frame past the decode part, so it stopped no keep
frame; and on the product's viewer the jump went to its slow mode with a stop of either kind 29 of 48 times, without
15 of 40 (§7.1 there, Fisher one-sided p 0.03).

**The change** (`1c52edcab`, `client/transport/downloader.js`, `keepReach()`; gone with the call by the outcome below): the stop spares the decode part, the whole groups of the
keep order's head that goodput × `keepMs` covers (what the keep part fetches), and what an ask waits on; past that reach
it stops the keep part's frames in flight. Under *nearby* (`keepMs` 0) it is the stop as before. Its test
(`downloader.test.mjs`, *a jump stops the keep part past its reach*) fails on the parent `c795c2248` and with the reach not
widened to whole groups.

**The decision.** Whether the stop belongs in the product at all, judged on the product's viewer.

| outcome | when | leads to |
| --- | --- | --- |
| **KEEP** | `S` against `N` and `WC` against `W` each no worse on JUMP (below) | the stop, capped, stays proposed with PR 632 |
| **NEARBY** | `S` no worse, `WC` worse | the stop stays proposed; under a keep part its cost is named and a fix row appended |
| **DROP** | `S` worse | the stop is not proposed for the product's viewer; the call is removed from the downloader, the reason named |

*No worse on JUMP*: the arm's median less the reference's at most the larger of 30 ms and the A/A gap (`N2`'s median
less `N`'s, absolute), **and** its count of visits in the slow mode (a JUMP wait of 900 ms or more, between §7.1's two
modes) at most the reference's plus the larger of 2 and the A/A count gap (`N2`'s less `N`'s, absolute).

**Arms** (three client trees, one server; the stop changes no server file):

| arm | client | preset |
| --- | --- | --- |
| `N`, `N2` | `c795c2248` with the `stopFrames` call removed (`lab/jump-stop-viewer/no-stop.patch`): no stop; reference and A/A | *nearby* |
| `S` | `c795c2248`: the stop (under *nearby*, the same as the capped one) | *nearby* |
| `W` | the no-stop tree | *wider* |
| `WS` | `c795c2248`: the stop sparing the whole keep order | *wider* |
| `WC` | this branch: the capped stop | *wider* |

**Rig** as `keep-ahead-depth.md` §4 (`lab/jump-stop-viewer/run.mjs`, from `claude/keep-ahead-depth`
`155ce6e33` `lab/keep-ahead-depth/run.mjs`): the product's viewer, worker view, a fresh headless Chromium a visit; both planes through
`lab/scripts/link_impair.py` on core 3 (20 ms one way, 20 Mbit/s, a 170-packet queue, no loss), the driver and browsers
on cores 0 to 2; series `dbts_b1-q8-g8` (n 50, W 15, groups of 8). Cells **JUMP** (0.5 s after the decode part is held,
to frame 49; its wait) and **SCROLL** (3 s still, 1 to 49 a step 100 ms after each frame shows; summed wait, reported
only). **16 rounds**, the six arms in `lab/order.mjs`'s Williams order a cell a round, 192 visits; a visit the relay
timed late is void and left out. One smoke round first (round 0, `rows/smoke.jsonl`, not counted, to check the rig);
the counted rounds are 1 to 16, rows `lab/jump-stop-viewer/rows/rows.jsonl`, summary by `summary.py` there.

**Predictions** (*theory*, from the pooled rows behind this section). `S` worse than `N` on the slow-mode count by 3 of
16 or more, and on the median by 150 ms or more: **DROP**. `WC` and `WS` within the noise of each other (at 20 Mbit/s
the reach of 10 s is about the whole rest of `dbts_b1`, so the cap spares what the uncapped stop spares) and both worse
than `W`. SCROLL within the noise across `N`, `S` (*nearby*) and across `W`, `WS`, `WC` (*wider*). *Refuted* if `S` is no
worse than `N` (then KEEP or NEARBY), or if `WC`'s JUMP is sooner than `WS`'s beyond the noise (then the reach is not the
whole rest here).

**Shared with the jump's slow mode.** Why a jump reaches its slow mode at all, in every arm, is the subject of its own
diagnosis on `claude/jump-slow-mode`; this section counts the mode and does not explain it, and names a cause only once
that diagnosis has.

### Results, 2026-12-22 (measured)

From `819153f2f` (this section's protocol, pushed before the smoke and the counted visits); rows
`lab/jump-stop-viewer/rows/rows.jsonl`, rounds 1 to 16, 192 visits, 190 kept (two SCROLL visits void by the relay's
self-timing, `N` round 4 and `N2` round 8; none failed); summary `rows/summary.txt` by `summary.py`. Medians of 16.

| cell | `N` | `N2` (A/A) | `S` | `W` | `WS` | `WC` |
| --- | --- | --- | --- | --- | --- | --- |
| JUMP, ms | 722 | 579 | 1 051 | 1 241 | 666 | 664 |
| JUMP, in the slow mode (≥ 900 ms), of 16 | 7 | 6 | 11 | 11 | 6 | 5 |
| JUMP, the fast mode's median, ms | 567 | 568 | 561 | 642 | 657 | 649 |
| SCROLL, ms (15 for `N`, `N2`) | 3 660 | 3 547 | 3 532 | 2 226 | 2 251 | 2 196 |
| MB, JUMP | 11.0 | 11.0 | 11.9 | 12.9 | 12.4 | 12.4 |

JUMP's noise by §8: 144 ms on the median (`N2`'s gap), 2 on the slow-mode count. **By the rule: `S` against `N` +328 ms
and +4: worse; `WC` against `W` −576 ms and −6: no worse (`WS` the same). Outcome DROP.**

Against the predictions: `S` worse than `N` by 3 or more and 150 ms or more, **met**; `WC` and `WS` within the noise of
each other, **met** (664, 666: at 20 Mbit/s the reach is the whole rest, as §7 there said); both worse than `W`,
**refuted** (both better, by the same 5 to 6 visits in the slow mode); SCROLL within the noise in each preset, **met**.

**Why the letter is not the reading** (*derived* from these rows). The stop moved the slow-mode count +4 under *nearby*
and −6 under *wider*: opposite signs, each of a size two arms that are the same reach by chance at 16 visits and a share
near one half (Fisher one-sided: `S` against `N` p 0.14, `W` against `WC` p 0.04, two comparisons). Pooled, the arms with
a stop went to the slow mode 22 of 48 times, those without 24 of 48 (p 0.73 for "more with the stop"); with the two runs
behind §8, 51 of 96 against 39 of 88 (p 0.15). The fast mode is the same with and without the stop in each preset (561
against 567 ms; 649 and 657 against 642), and *wider*'s fast mode is 75 to 90 ms behind *nearby*'s with the cap or
without. The §8 rule's slow-mode floor (the A/A count gap, at least 2) is below what a share near one half moves at 16
visits (an sd of about 2.8 between two such arms, *derived*): written before the rows, kept, and named here as the
rule's weakness. So: **no effect of the stop on the jump is shown on the product's viewer, either way**; the slow mode
reaches every arm about half the time and decides each median, and its cause is the jump's slow-mode diagnosis's
(`claude/jump-slow-mode`), not named here.

**What lands, and what follows.** By the rule the outcome is **DROP**, and as §8's table says, the call is removed from
the downloader (`2d3613cb3`): the diff from `c795c2248` is `lab/jump-stop-viewer/no-stop.patch`, the stop's downloader
tests go with it, and the TypeScript session's `stopFrames` and its contract clauses stay, with no caller in the
downloader. The stop is not proposed for the product's viewer: PR 632's case for it rests on the stand-in page (§6), and on
the viewer it showed no gain on the jump in either preset. *Corrected 2026-12-22, by this section's review:* this
paragraph said "the cap (`keepReach()`) lands behind its test" and "the call stays on this branch and the choice is the
owner's", reading the brief's two steps as exclusive. They are in sequence: the cap landed at `1c52edcab` behind its
test (mutated, killed), then §8's rule decided whether the stop stays at all, and it does not.

**Scope.** One series, `dbts_b1-q8-g8` (50 frames of 2560×3328, W 15, groups of 8; this build's bundle 23 208 296
bytes); one link through the relay (20 Mbit/s, 40 ms round trip, a 170-packet queue, no loss); one 4-vCPU cloud container,
the browsers on three cores with software AV1 decode, the relay on the fourth; headless Chromium, a fresh browser and
empty cache each visit; the TypeScript client only. No phone, no radio, no loss; times are this container's, compared
only between interleaved arms.

**In plain words, for the owner.** The "stop what the jump no longer wants" change was checked on the real viewer, 16
jumps per setting. With today's setting the jumps with the stop were slower more often; with *wider* they were faster
more often, by about as much. Put together, the stop makes no difference to how long a far jump takes on the viewer: about
half of all jumps, with it or without, take the slow path of 1 to 2 seconds instead of about 0.6, and that slow path is
what is being diagnosed separately. The stop was also fixed so that, with *wider*, it really does stop downloads ahead
that the jump left far behind; on this link it made no measurable change. The rule written before the test says that
when the stop does no better on the viewer it comes out, so the viewer's downloader no longer calls it; the session keeps
the ability to stop a frame, unused. PR 632's stop is not proposed for the viewer.
