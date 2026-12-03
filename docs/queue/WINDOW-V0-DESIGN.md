state: done
started: 2026-12-02 02:47 UTC
heartbeat: 2026-12-02 02:55 UTC
by: cBcNuV3z
outputs: claude/window-v0 8b469b176 (docs only: docs/client/evidence/ask-model.md §12, a pointer in docs/client/design.md, docs/lines/client.md)

## Resume

Done. Next: WINDOW-V0-DESIGN-REVIEW (a session that is not cBcNuV3z) reviews ask-model.md §12 on claude/window-v0.

## Result

* **Design** (theory only, nothing built or timed): one order of the series' groups around the reader, direction first
  once two steps agree, today's rank (and its rock margin) when dwelling. Its first W frames (256 MiB) are decoded; the
  next ones, up to G·T bytes (G the session's measured goodput, T = 10 s, assumed), are fetched and kept as coded bytes
  in PR 458's cache, undecoded. The fill is the case where that reaches the series' end. Three rules: a group kept or
  decoded whole, by its keyframe; the keep part asked one group a run; the keep part starts only after the opening run.
* **Removes** fill mode, `?fill=0`, and what is left of the asks-during-fill path after PR 461 and the view's removal.
  No wire or server change. Build estimate ~40 lines in the downloader plus a few in the controller and store.
* **Premise questioned**: "a group's frames after its keyframe are small" is not measured for the view; the one related
  row (lossless crops) puts a DBT keyframe at ~1.1 inter frames (derived), so overfetch is counted at the mean frame.
* **The price** (derived): a jump outside the keep part while it runs waits up to one group's bytes more (+0.33 s CLEAN,
  up to +4.9 s at 6 Mbit/s for dbts_b1's view); the swap rule counts it as a regression, no exception.
* **Predictions** per cell and the **swap rule** are in §12.5 and §12.6, written before any run.
* Fixtures and limits: none opened; bytes and windows from FIXTURES.md and cache-plan.md §11.2 (dbts_b1, the largest
  fixture; dbts_a1; dbts_c1, its view bytes not read; us_liver as the clips' stand-in); rates are the lab relay's lines
  and goodputs derived from earlier rows on one cloud host; no phone, no radio, no reader data.
* No owner decision needed before the build; T = 10 s is an assumption the timed cells can bound.

*For the owner:* today, a series too big to hold decoded (the dbts_b1 view keeps 15 of 50 slices) downloads only
those 15 and waits for the rest until you scroll there, which is the pause measured on LTE. The new rule ranks every
slice by how soon you can reach it, decodes the nearest 15 as today, and keeps downloading the next ones as compressed
bytes into the cache (half a megabyte a slice, not 17), up to ten seconds of the link. On home Wi-Fi that is the whole
view in about two seconds, the old fill under the same rule; on a slow link it is a stretch ahead of you that moves as
you scroll. The first picture should not change; the scrolling pauses on LTE should go; a far jump during the download
can wait up to one group longer. It becomes the release's default only if nothing gets slower and something gets faster.
