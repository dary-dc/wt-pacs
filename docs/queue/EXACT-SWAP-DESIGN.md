state: done
started: 2026-12-06 09:11 UTC
heartbeat: 2026-12-06 09:15 UTC
by: VTfyQ5UK
outputs: claude/us-element 4f01cdfef (docs/design/us-element-exact.md, new; docs/design/us-element.md §4 one row); docs/lines/codecs.md here; no PR, not merged
## Resume
Done 2026-12-06 09:15 UTC. Nothing to resume. No review row appended (nothing built or measured, Amendment 22); the coordinator may add one.

## Result

1. **Page**: `claude/us-element:docs/design/us-element-exact.md`, options with a recommendation; nothing built or run. Rules read at
   `claude/release-2026-12-04` `abc59e2c7` (`docs/client/design.md` §Rules, `client/README.md` §Optimal quality, exact on request).
   Sources quoted verbatim, opened 2026-12-06: HTML (what a paused and a seeking video element shows) and video-rvfc (the callback,
   `mediaTime`, `presentedFrames`, best effort).
2. **Survive unchanged** (each **derived**): the check, the block on mismatch, *✓ Lossless* only on a checked paint, one exact ask in
   flight, the cache, the pair check. **Hold only while paused**: one picture for a frame asked exact (Amendment 13), its ahead decode,
   a lost exact frame shown not ready. **Change**: a press while playing pauses first; the store holds exact frames only.
3. **Four rules keep "asked exact is shown exact" while paused**: E1 never seek the video to a frame shown exact; E2 an opaque canvas
   hidden only on the video's own callback for the frame under the hand (`presentedFrames` advanced, `mediaTime` mapped to it);
   E3 that map, frame-exact per ELEMENT-STEP (owed); E4 the exact claim only while paused.
4. **Play** (options A-D): A the view during play (recommended); B cover by callback (rejected on the source: best effort); C our
   path for clips with an exact frame; D play by seeks. **Provisional**: ELEMENT-STEP and ELEMENT-COLOUR-MATCH can move it.
5. **Fixtures and limits**: none; text and sources only. `scripts/check_links.py` 0 unresolved, `check_personal_paths.sh` clean,
   `comment_budget.sh` ok on `4f01cdfef`; no gate (docs only).

**For the owner, in plain words.** Today one painter, ours, draws every picture, so a frame you asked lossless can simply never be
drawn as its AV1 view again. With element playback the browser draws the view itself, and the page only hears which frame was shown
after it was shown, and not reliably. While the clip is paused that is enough: if we never move the video onto a frame you made
lossless, and keep our lossless picture on top until the video reports the next frame, the view of a lossless frame never appears.
While the clip plays it is not enough: no rule we can write guarantees covering one 31 ms frame in time. So the recommendation is
lossless while paused, the AV1 view during play (the label already says *AV1 view* then). That changes your Amendment 13 for the
element, so it is your decision; keeping 13 whole means playing such clips through today's path (C) or frame by frame by seeks (D).

**Owner decision**: A (the view during play on the element) or keep Amendment 13 whole by C or D.
