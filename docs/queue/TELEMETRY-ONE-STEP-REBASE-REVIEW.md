# TELEMETRY-ONE-STEP-REBASE-REVIEW

state: done
started: 2026-12-09 02:41 UTC
heartbeat: 2026-12-09 02:59 UTC
by: maLBi9sE
outputs: findings in this file; rows in docs/queue/TELEMETRY-ONE-STEP-REBASE-REVIEW/ (gate-quick-51bfb03ff.txt, check-51bfb03ff.txt, check-mutant-no-websocket.txt); nothing pushed to the branch, not merged (a gather carries it)
## Resume
2026-12-09 02:41 UTC: claimed. Next: review claude/telemetry-one-step-v0-2 at 51bfb03ff against claude/release-v0 4c07d34da and the reviewed claude/telemetry-one-step-v0 e6071d06c: the merge's diff, 0d4d9e764 (check.mjs WEBSOCKET), 351186c88 (n3, n4), the old names, the client tests, check.mjs, the gate.
2026-12-09 02:58 UTC: read. The merge 3ac4ede95 clean; the old names at the same places as on e6071d06c but for n3/n4 corrected; the release's two commits since 4c07d34da (78c0175e9, 1eb506963, docs/lines only) conflict with 51bfb03ff in docs/lines/client.md only (both bullets kept). Prerequisites set (nginx from apt, wasm-pack 0.15.0, transport WASM built, vendor fetched, a venv of ingest/requirements.txt). Next: PYTHON=/tmp/.../venv/bin/python scripts/gate.sh --quick on 51bfb03ff in a worktree, then node lab/visit-report/check.mjs. If this session ends: re-run both from a fresh worktree of 51bfb03ff.
2026-12-09 02:59 UTC: done. gate --quick OK on 51bfb03ff; check.mjs 48 of 48; the mutant (WEBSOCKET dropped) fails it. Nothing left to resume.
## Result

Blind review of `claude/telemetry-one-step-v0-2` at `51bfb03ff` against `claude/release-v0` `4c07d34da` (its base) and today's tip
`1eb506963`, and against the reviewed `claude/telemetry-one-step-v0` `e6071d06c`. **No blocker. One new minor (n6); one merge note for the gather; M2 carried.**

1. **The merge** `3ac4ede95` has no conflict; of the release's 49 commits since `77ee2a51e`, seven files overlap the branch's (`README.md`,
   `downloader.js`, `client/viewer/check.mjs`, `viewer.js`, `deploy/README.md`, the nginx template, `gate.sh`); each release change is kept on
   the tip (the WebSocket URL in the dial, `CHROME_ARGS`, `--allow-origin`, the certificate renewal), and the old names occur at the same
   places as on `e6071d06c` but for the five lines n3 and n4 corrected (*derived*, `git grep` diffed between the two tips).
2. **`351186c88`** (n3, n4) is right: each new name is the code's (`consumer.js` line 93 `telemetry`, `view.js` line 150, `index.html` line 118 `#telemetry`).
3. **`0d4d9e764`** is right and needed (*measured*): `lab/visit-report/check.mjs` **48 of 48** on the tip; with `WEBSOCKET: ""` removed it fails
   at once, nginx `unknown directive "${WEBSOCKET}"`. The claim "the same on `claude/release-v0`" holds and understates: the release's
   `check.mjs` also lacks `HTTP_LISTEN` (fixed on the branch by `40fc34e16`), so the check cannot run on the release until this branch is gathered.
4. **Gate** `scripts/gate.sh --quick` **OK** on `51bfb03ff`, 60 steps, about 766 s summed, `PYTHON` a venv of `ingest/requirements.txt`; skips by name in the log.
5. **n6 (new, minor)**: `docs/design/api-v0.md`, the page the owner reads for goal 2, names the downloader message and method `metrics` at lines
   41, 42, 44, 47, 68, 69, 78; on this branch the code says `telemetry`. Right on the release today, stale the moment the gather merges this
   branch: the gather (or API-V0-D1, which edits that page) renames them in the same merge.
6. **For the gather**: merging into today's `1eb506963` conflicts in `docs/lines/client.md` only (`In flight`: the release's new "two APIs"
   bullet against this branch's telemetry bullet); keep both. That bullet still says "its re-review owed", answered on 12-07: drop the clause.
7. **Carried**: M2, the owner's (a kept *Don't send* against `?telemetry=1`); n2 and n5 as the 12-07 review gives them.

*Fixtures and limits*: one cloud container, headless Chromium (SwiftShader), nginx 1.24 from apt on loopback, 24 grey 16-bit HTJ2K frames
(48 checks); no phone, no real link, no Firefox or WebKit; nothing timed; not re-run: the product mutants (no product code changed since
`e6071d06c`, where 17 were killed), the full gate (decoders' rebuild, absence checks, dependency audit).

**For the owner, in plain words.** The telemetry switch was carried onto today's V0 branch again, and I checked that carry without reading
its author's reasoning first. Nothing of V0 was lost, the five renamed document lines now match the code, the quick gate passes and the
telemetry check passes 48 of 48. The one fix it made to the check is real: without it the web server refuses its settings file and the
check cannot start, and that is also true on V0 today. One page you are reading this week, the API page, still calls the telemetry
message "metrics" in seven places; that is correct on V0 now and becomes wrong once this branch is merged, so whoever merges it should
rename them in the same step. Your earlier question stands: should a browser where someone once pressed *Don't send* ignore a `?telemetry=1` link?
