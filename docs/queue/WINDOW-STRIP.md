state: done
started: 2026-12-03 15:10 UTC
heartbeat: 2026-12-03 16:33 UTC
by: 1xLRC1am
outputs: claude/window-strip be73614be (from claude/eval-release c5b811b9b), draft PR 481 into claude/eval-release; body docs/queue/WINDOW-STRIP/pr-body.md; rows lab/window-strip/rows/time-1203.tsv
## Resume
Done. Nothing left for this row; WINDOW-STRIP-REVIEW is due (PR 481, not to merge without the owner's word).
## Result
* `?strip=1`, off by default: a cell a frame along the picture's foot, ready to show / on this device / on the way /
  not asked for (colour and height), the reader's place marked, four counts "of N"; frames grouped evenly past 2 device
  px a frame. Read from the client's own state (store, store.owed, the consumer's new `kept`, fed by the downloader at
  the open, on each write and drop); works with ?window=v0 and every ?delivery=. Module loaded only when on.
* Tests: 16 unit mutants and 3 browser mutants killed; viewer check --strip (fill, v0, on demand) and --tabs' on-demand
  reopen (earlier visits' frames shown kept); gate --quick OK in 605 s on 76ceba4f0 (skips named in the PR body).
* Timed (measured; 24 interleaved rounds, A/A arm, 200 tiny HTJ2K frames over loopback, headless Chromium on SwiftShader,
  4-core cloud host, 25/s sawtooth): every cell a tie inside the A/A floor (first picture +0.1 [-14.4, +12.1] ms under a
  fill, fill +0.1 [-19.2, +13.5] ms, step-to-paint +0.0 [-0.1, +0.1] ms). Limits: fill ~0.3 s, so a long fill's scroll
  and v0's keep part are browser-checked, not timed; no real phone.

For the owner, in plain words: the page can now show, under the picture, where every slice of the series stands -
green and tall when it is decoded and can be shown at once, blue when its compressed bytes are already stored on this
device, amber when it has been asked for and is still coming, grey when nobody asked for it yet - with a white mark
where you are and the four totals below. Nothing is made up for the display: each colour comes from the same records
the viewer itself uses to decide what to paint and what to fetch, and the downloader now also tells the viewer what its
on-device store holds (including what a previous visit left), so a reopened series shows its stored slices at once.
It is off unless the address carries ?strip=1, and turning it on cost nothing we could measure: first picture, the
full fill and the time from a scroll step to its picture were the same as without it, within the run-to-run noise of
identical builds. What is not yet known: how it looks and costs on a real phone and during a long fill of a large
series. Owner decision: whether PR 481 merges into the release once WINDOW-STRIP-REVIEW has no blocker.
