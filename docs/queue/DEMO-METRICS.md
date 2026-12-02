state: done
started: 2026-12-02 09:06 UTC
heartbeat: 2026-12-02 09:35 UTC
by: MeAYhEXW
outputs: claude/demo-metrics (from claude/eval-release d15ef333c), PR 470 (draft into claude/eval-release); rows lab/demo-metrics/rows/fill-1202.tsv
## Resume
Done. Review row DEMO-METRICS-REVIEW appended (12-02 10:30, latest 22:00).
## Result
* `?metrics=1` (off by default), both views: window held / held ahead, frames cached / read from cache, mean download
  (wireMs), decode, paint ms, Mbit/s in from the downloader's own bytes; round trip and loss only where WebTransport
  `getStats` exists. No wire message. PR 470.
* **Measured: Chromium 158 has no `WebTransport.getStats`**; there the panel says round trip and loss are not counted.
  Firefox has it, not run here. `navigator.connection.rtt` read 100 ms on loopback: not shown.
* Tests: unit tests, 16 mutants caught; `check.mjs --metrics` passes page and worker (headless Chromium 158, SwiftShader).
  Gate green but the decoders' docker rebuild (no daemon; decoders untouched); absence checks run by hand, ok.
* Timed (measured), interleaved vs `d15ef333c`, 16 rounds, synthetic 200-frame HTJ2K over loopback, 4-core host: fill
  medians page 280 parent / 274 off / 285 on ms, worker 328 / 329 / 322 (noise floor A2 275, 330): a tie, all under 30 ms.
  Limit: a ~0.3 s fill sees at most one poll; no phone, no real link.
* For the owner, plain words: add `?metrics=1` to the page address and a box shows, every second, how much is loaded
  around and ahead of you, what is saved on the device, how long frames take to download, decode and draw, and how fast
  data comes in; it costs the loading nothing measurable. Chrome does not let a page see round trip or loss, so the box
  says so there; Firefox does.
* Owner decision: round trip and loss in Chrome need a client first-byte stamp or the server's counts (a wire message);
  both next week's unless asked sooner.
