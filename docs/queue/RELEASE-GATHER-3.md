state: done
started: 2026-12-23 19:03 UTC
heartbeat: 2026-12-23 20:09 UTC
by: kcuzY5tr
outputs: claude/release-gather-3, 30c3a4c3f, draft PR 770

## Resume

2026-12-23 20:02 UTC: Result drafted; PR 770 body updated. Waiting on gate 51421265701 on 30c3a4c3f, then ledger done
2026-12-23 19:52 UTC: Gate green on c88b83f27 (51418146637) and 9f52c1777 (51419271400); release-browsers 51421265699 on 30c3a4c3f: fallback 9 cases ok, Chromium/Firefox 3/3 exact, WebKit picks ws, 3/3 exact received, painter 'WebGL2 is not available' (headed under Xvfb too). Next: gate on 30c3a4c3f (51421265701), then ledger done
2026-12-23 19:39 UTC: 30c3a4c3f: WebKit windowed under Xvfb (run 51419271343: WebKit headless picks ws itself, 3/3 received and exact, painter fails 'WebGL2 is not available'; Chromium without WT through nginx 3/3 exact client ws; Firefox 3/3; fallback green). Next: read gate c88b83f27/9f52c1777 and release-browsers on 30c3a4c3f, then done
2026-12-23 19:29 UTC: 9f52c1777: control's expectation fixed (Chromium without WT through nginx: client ws, 3/3 exact, run 51417627214, failed only on the check's expected client name). Next: read release-browsers and gate on 9f52c1777, then done
2026-12-23 19:23 UTC: c88b83f27: gate's personal-path check (runner home in the wifi branch's raw emulator.log) fixed; gate on 1c19188ec failed only there. Next: read gate on c88b83f27 and release-browsers on b271dce54 (WebKit logging), then done
2026-12-23 19:21 UTC: Run 51415644961 on 808596b0b: fallback green, Chromium and Firefox open the series (3/3 exact), WebKit without WT: no result in 120 s, no page error. b271dce54 adds a Chromium-without-WT control and WebKit logging; next: read its release-browsers run, the gate runs, then done
2026-12-23 19:12 UTC: 1c19188ec: line docs trimmed under 12288; draft PR 770. Next: read CI (gate on 1c19188ec, release-browsers 51415644961 on 808596b0b), then image.yml note, done
2026-12-23 19:11 UTC: 808596b0b: workflow release-browsers.yml (fallback check; Chromium, Firefox, WebKit-without-WT) pushed; mutants all caught (docs/queue/RELEASE-GATHER-3/mutants.md); local gate stops at prerequisites (no wasm-pack, not installed). Next: read CI runs on claude/release-gather-3 (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/release-gather-3), draft PR, done
2026-12-23 19:03 UTC: Merged 0ce7d16f4 and 9086453cb onto f893d7743 at 152e09a36 (one line-doc conflict in docs/lines/client.md, no code conflict); next: gate locally, mutants, draft PR, CI
2026-12-23 19:03 UTC: claimed. Next: the brief.

## Result

Gathered on `claude/release-gather-3` (draft PR 770 into `claude/release-v0`, not merged): `f893d7743` + `0ce7d16f4` (PRs 759, 766) + `9086453cb` (PRs 743, 746), merge `152e09a36`. One conflict, `docs/lines/client.md` (both edits kept), none in code. Added past the two merges: `release-browsers.yml` (this branch only), the line docs trimmed under 12 288 bytes, and the runner's home written `~` in the during-dial fix's raw `emulator.log` (the personal-path check failed on it).
Checks (*measured*, behaviour only, no time quoted): the whole gate green on `c88b83f27` (run 51418146637) and `9f52c1777` (51419271400), its deploy job building both images; and on the tip `30c3a4c3f` (51421265701). Fallback check on the gathered commit: 9 cases ok, "no WebTransport" fills over the WebSocket 40/40 exact (51421265699).
Browsers, one 3-frame 16-bit HTJ2K series on a GitHub Ubuntu runner, software rendering: Chromium through the deploy compose 3/3 exact over WebTransport; Firefox (Playwright's build, Xvfb) 3/3 exact over WebTransport; Chromium with WebTransport deleted through nginx on 443 picks `ws` itself, 3/3 exact.
WebKit (Playwright's Linux build, not Safari), WebTransport deleted: the page picks `ws` itself and receives 3/3 exact frames, but its painter fails "WebGL2 is not available" in the worker, headless and windowed under Xvfb, so the check reads no result: release-browsers stays red on that step. A fixture limit as far as is known (no WebGL2 in this WebKit's worker), not shown to be the product's: not run on Safari.
Mutants after the merge (local): `networkMoved` cleared after the re-dial's connect 2 failed, in `adopt` 4, never 6, the release's `downloader.js` 6; four `head.js` mutants each fail `crafted.mjs`. Logs: `docs/queue/RELEASE-GATHER-3/`.
Not run: `image.yml` (a push starts it on `claude/release-v0` only; not dispatched); the local gate (no `wasm-pack` here, not installed): CI's gate stands for it.
For the owner, in plain words: the commit for the next deploy is ready for review. A phone that changes network keeps its fast connection, and an older Safari (26.0–26.3) opens the viewer over the slower WebSocket path instead of failing. Both work in Chromium and Firefox and both fixes' tests still catch their bugs. Safari itself was not tried: the Linux stand-in for it fetched the pictures correctly but cannot draw them.
Owner decisions: whether to check the drawing on real Safari (a macOS runner, as the Safari rows did) before the deploy; merging PR 770 into `claude/release-v0`.
