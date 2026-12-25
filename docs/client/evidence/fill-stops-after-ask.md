# Can a fill stop after an ask made during it?

**Question:** The gate's `client/contract/ask-during-fill.html?client=downloader` was red once on CI (run 51697083194,
attempt 1, code of `claude/release-v0` `2b7610d05`): `the fill completes without being asked again (63 of 120)`, then
green on its rerun and on the release's own push. Does the downloader's fill stop after an ask made during it (a product
defect), or does only the test's wait end too soon (its timing)?

## Protocol (2026-12-25, before the first counted run)

**Decision.** Product defect → trace which side drops the rest of the fill, fix it by its design, a test that fails
without the fix. Test timing → the page's wait becomes an event, never a longer timer. Neither reproduced in 400 runs →
the page says, on a red, what it saw, and the gate's next red decides.

**Theory.** The page waits for 500 ms with no frame after the ask is served, then counts. The downloader asks for the
rest on the asked frame's envelope head (`docs/WIRE.md` §An ask during a fill); its stall watch re-dials only after
3 s with no byte (`deadlines.stallMs`). So a red at 63 means a pause of at least 500 ms after frame 63, 40-odd frames
after the ask: the rest was asked, ran, and stopped or paused. Predictions: *defect* — the rest never comes within 4 s
more, or comes only by a re-dial (the telemetry's `resumedAt` or `recycledAt` set); *timing* — the rest comes on the
same session within 4 s, with no re-dial, and the server's session line shows the cause (`lost`, `congestion_events`).

**Rig.** `lab/ask-during-fill-loop/run.sh 200 downloader`: `run_wire.sh`'s server and series (200 synthetic frames of
256 KiB, 2 MB send window, debug build), one server for every run, the page driven by `drive_page.cjs`, one row per
run in `rows.jsonl` with the page's log and the server's session lines. On a red, the page now waits up to 4 s more
and logs how many more frames came, the last twelve arrivals with their times, and the telemetry's re-dial stamps.
`.github/workflows/ask-during-fill-loop.yml` runs it on `ubuntu-24.04` twice: idle, and busy (one `yes` a core).
*Behaviour, not time:* a runner's times are not a phone's, and nothing here is quoted as a reader's wait.

## First run (2026-12-25, run 51732472239 at `d6d0d951e`)

*Measured.* `downloader` alone, 200 runs a leg: **idle 0 red of 200, busy 0 red of 200.** Busy, 14 of 200 sessions
lost packets on loopback (`lost` up to 705, `congestion_events` up to 12) and every fill still completed. Rows:
[`raw/fill-stops-after-ask-1.jsonl`](raw/fill-stops-after-ask-1.jsonl). Scope: one runner image, the synthetic series,
the debug server; the failing gate ran the page fifth on its server, after three refusal pages and the raw `ts` page.

## Second run, protocol (2026-12-25, before it)

The gate's order on one server, `ts downloader ws downloader-ws` each run (the WASM pair needs a `wasm-pack` build the
loop does not make), 200 runs a leg, idle and busy. Every downloader page now logs its longest pause between frames
after the ask, so a green run shows its margin to the 500 ms wait. *Prediction, timing:* some pause near 500 ms on a
runner; *defect:* a red whose rest never comes in the 4 s more, or comes by a re-dial.

## Second run (2026-12-25, run 51734628239 at `f1c93ea4d`)

*Measured.* **0 red of 1 600 pages** (800 a leg: 200 runs × `ts downloader ws downloader-ws`). The downloader's longest
pause between frames after the ask, in ms (n = 200 a cell):

| leg | carrier | median | p99 | max |
|---|---|---|---|---|
| idle | WebTransport | 16 | 102 | 145 |
| idle | WebSocket | 8 | 12 | 12 |
| busy | WebTransport | 27 | 46 | 295 |
| busy | WebSocket | 14 | 23 | 25 |

The 295 ms pause came in a session that lost no packet. Busy, 91 of the 400 QUIC sessions lost packets on loopback (58 of the 200 downloader ones); none was red.
Rows: [`raw/fill-stops-after-ask-2.jsonl`](raw/fill-stops-after-ask-2.jsonl). *Also measured*, by `gh api` over the gate's
100 runs from 2026-12-23 15:45 to 2026-12-25 05:00: of the 63 product jobs that reached the page, one was red, the one
above. Scope as the first run.

## Third run, protocol (2026-12-25, before it)

The WebTransport tail is the only margin under 4× the page's 500 ms wait. Where does it fall? The page now names the
frame the longest pause ended and its place after the ask. *Theory:* the downloader's re-ask on the asked frame's head
costs one round trip, so on loopback the pause at the rest's first frame is the round trip and the server's turn.
*Decides:* a long pause at the rest's start is the re-ask path (the product's, traced); one anywhere in the run is the
host's scheduling (timing). `downloader` alone, 300 runs a leg, idle and busy.
