state: done
started: 2026-12-05 18:06 UTC
heartbeat: 2026-12-05 18:46 UTC
by: WTop4q3T
outputs: findings in this file; mutants and the gate's tail in docs/queue/PHONE-SCREEN-DEFECTS-REVIEW/ (this branch); claude/phone-screen-defects untouched at 7f09baa88; not merged
## Result
Read abc59e2c7..7f09baa88 whole (4 commits: index.html one line, viewer.js the --counts observer and makeRoom, check.mjs --phones, three docs), blind: this session wrote none of it. **No blocker.**
1. **The fix holds (measured).** check.mjs --phones green on 7f09baa88 (24 phone cases, strip off and on, 28 s); --strip green in its three arms (fill, --window v0, --fill 0), which covers the desktop's narrow folded bar that makeRoom now also serves.
2. **Mutants** (mut.sh, mutants.txt; each applied alone to the tip): the --edge back to a fixed 20 px, 7 failures; the counts' observer out, 7; the fix reverted to abc59e2c7, 7; #metrics' right edge out, 6 (the author's 8: a different form of the same mutant). Killed, so the new claims bite.
3. **Survive, minor**: (a) makeRoom without view.resize: the picture's CSS box is claimed, not its backing size, so a picture drawn at the old height after the counts' first wrap at 320 px would pass. The author said so. Worth one claim later (the canvas' backing height against its box), not a blocker: the call is the one the desktop's --bar already relied on. (b) The empty-box guard (!countsEl.clientHeight) out: green; its effect, one resize instead of two, is shown by the author's jumps.mjs only.
4. **Pre-existing, outside the diff**: the desktop's --bar observer replaced by nothing leaves --strip and --phones green, so the narrow desktop's folded-bar height is claimed by no check (not run at the base; the refactor keeps its behaviour).
5. **Nit**: docs/lines/client.md names the queue row in docs/ (CLAUDE.md §Docs' last line); the same paragraph already names others, so the coordinator's call.
6. **Gate**: scripts/gate.sh --quick green on 7f09baa88, 607 s, PYTHON=.venv/bin/python from ingest/requirements.txt; skips listed in gate-7f09baa88.txt (no decoders' rebuild or absence checks, no ingest build, no nginx, no Firefox, no lavapipe, no fetched stacks).
**Fixtures and limits**: the contract's 16-bit grey frame three times (run_check.sh's series), loopback, headless Chromium on SwiftShader with touch emulated, DPR 1. Not tried: a real phone, an iPhone, a tablet, Firefox, text scaling, four-digit counts; the author's 515-frame runs not repeated.

**For the owner, in plain words.** On a phone with the strip on, the small counts above the strip's line could wrap to a second line and cover the panel's buttons and the bottom of the picture. The fix measures how tall the counts really are and moves the picture and the panel up by that much. I re-ran the phone checks and they pass; I then broke the fix on purpose four ways and each time the checks caught it, so they really test it. Two small things the checks do not catch (the picture's pixel size being refreshed after it shrinks, and a guard that avoids one extra resize) are safe as written and worth a test later. Nothing blocks it: RELEASE-1207 can carry the branch. Seen in an emulated phone only.
## Resume
Done 2026-12-05 18:46 UTC. Nothing owed by this row; RELEASE-1207 takes claude/phone-screen-defects at 7f09baa88.
