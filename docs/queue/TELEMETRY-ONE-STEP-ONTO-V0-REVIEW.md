state: done
started: 2026-12-07 17:07 UTC
heartbeat: 2026-12-07 17:35 UTC
by: 8iLupM49
outputs: findings in this file; rows in docs/queue/TELEMETRY-ONE-STEP-ONTO-V0-REVIEW/ (gate-quick-e6071d06c.txt, check-v0.txt, probe-v0.txt and its script); not merged (a later gather carries the branch)
## Resume
Claimed 2026-12-07 17:07 UTC. Plan: blind review of claude/telemetry-one-step-v0 (e6071d06c) against claude/release-v0 and against 9e3e25166: each of the five
conflicts' resolutions read line by line; nothing of the release undone; B1's case (one send a visit, a kept Send, a Send after the fill, the
address) re-run; gate --quick.
2026-12-07 17:14 UTC: the five conflicts read with git show --remerge-diff 88a5965f0; every line the tip removes from release-v0 that the release added after
the base abc59e2c7 listed (a rename each). Two stale names found (docs/ARCHITECTURE.md's metrics message, docs/design/phone-screen.md's #metrics).
gate --quick running on e6071d06c in a worktree (nginx from apt, wasm-pack, the WASM client built, the vendor fetched, series-server built).
Next: lab/visit-report/check.mjs (B1's lines), then the Result. If this session ends: re-run both from a fresh checkout of e6071d06c.
2026-12-07 17:20 UTC: first gate run stopped at ingest/coded-frames/merge_test.py for a missing python module (the container's, not the branch's); re-run with PYTHON=.venv/bin/python (ingest/requirements.txt). The telemetry logic in viewer.js and controller.js reads identical to 9e3e25166 but for the merged lines. Next: the gate's end, then check.mjs and the fix review's probe (kept Send, 4 visits at 24 frames) on the tip.
2026-12-07 18:05 UTC: gate --quick OK on e6071d06c (58 steps, 713 s); check.mjs 48 of 48; the fix review's probe 4 of 4. Done; nothing left to resume.
## Result

Blind review of `claude/telemetry-one-step-v0` at `e6071d06c` (merge `88a5965f0` and four commits after it) against `claude/release-v0`
`77ee2a51e` (unmoved since) and against the reviewed branch `9e3e25166`. **No blocker. Three new minors; n2 and M2 carried.**

**Every conflict read line by line** (`git show --remerge-diff 88a5965f0`). `controller.js`, fields: the release's `#failedChecks`, `#rewant`,
`#retryMs` kept; the branch's `#lostOnce` and `#exactRetryMs` absent from the whole tree (grep), so nothing points at them. `#fetchExact`: the
release's single ask with `#wait` on a lost ask kept whole; the branch's two lines added at the same places as on the branch (`#timeDecode(info)`
after the answer, `#delivered(i, true)` beside `#hold`); the telemetry's 14 call sites in the file the same as on `9e3e25166`. `viewer.js`:
`makeRoom` and both observers kept, the branch's visit fields taken; the telemetry code otherwise byte-identical to `9e3e25166`.
`web-files.sh`: `dial-link.js` kept, `telemetry.js` in place of `visit-report.js`. README: both clauses joined.

**Nothing of the release undone** (*derived*): every line the tip removes from `77ee2a51e` that the release added after the base `abc59e2c7`
was listed by script; each is a rename of `?metrics`, `#metrics`, `--metrics`, `--visit-report` or `visit-report.js` to the telemetry names,
the logic unchanged. The release's new withheld path (`#failedCheck`) counts the frame and leaves it out of `allViewableMs`, as a frame
never painted should be.

**B1's case re-run** (*measured*): `lab/visit-report/check.mjs` 48 of 48 on the tip, which holds one send a visit, the *Send* after the fill
sending at the press, the kept *Send* sending once, the address sending at the fill and once more at the hide. The fix review's probe re-run
(`probe-v0.mjs`, its nginx given `HTTP_LISTEN` as `40fc34e16` gives the check): **4 of 4** kept-*Send* visits at 24 frames sent one line while
visible and two in all (fills 142 to 210 ms). Not re-run: the mutants (the build row ran them on this tip, 11/11 and 6/6), the 600-frame arm.

**Gate** `--quick` OK on `e6071d06c`, 58 steps, 713 s, with `PYTHON` a venv of `ingest/requirements.txt` (a first run stopped at
`merge_test.py` for want of `xxhash` in the container); skips by name in `gate-quick-e6071d06c.txt`.

**New minors, not blocking.** n3: `docs/ARCHITECTURE.md` line 491 lists a downloader message `metrics` "for `?metrics=1`"; it is
`telemetry` now (`consumer.js` line 93), from the branch, missed by every earlier row. n4: `docs/design/phone-screen.md` line 67 names the
panel `#metrics`; it is `#telemetry` (`index.html` line 118); the merge renamed three design pages but not this one. n5:
`lab/viewer/frame-copy.mjs` reads `decodeMs` as the first kind the panel lists, so it means the view's mean when views decode, where it
was every decode's; the same on its AV1 fills, which decode views alone, but a row comparing old and new rows should know. **Carried**: n2
(an *off* during the fill send's one worker round trip still sends once; theory) and **M2, the owner's** (a kept *Don't send* against
`?telemetry=1`; the reviews recommend the kept *no* wins).

*Fixtures*: one cloud container, headless Chromium (SwiftShader), nginx 1.24 on loopback, 24 copies of the contract's grey 16-bit HTJ2K
frame (48 checks; 4 probe visits). No phone, no real link, no Firefox or WebKit; nothing timed; the dependency audit and the decoders'
rebuild not run (--quick).

**For the owner, in plain words.** The telemetry switch was merged by hand into the V0 branch, because both had changed the same lines. I
read each of those places again, without the merger's notes first: every V0 fix is still there (the exact frame asked again after an
outage, the early dial, the preloaded code, the frames withheld when their check fails), and the telemetry lines sit where they sat on
the reviewed branch. The fix for the skipped "finished loading" report still works on V0: four remembered-*Send* visits, one report each
while on screen. The quick gate passes. Three documents still use the old name in one line each, harmless and easy to correct when the
branch is gathered. Your question stands: should a browser where someone once pressed *Don't send* ignore a `?telemetry=1` link?
