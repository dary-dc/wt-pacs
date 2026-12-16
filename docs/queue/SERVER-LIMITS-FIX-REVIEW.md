state: done
started: 2026-12-16 14:11 UTC
heartbeat: 2026-12-16 15:14 UTC
by: 94jnRcHV
outputs: claude/release-v0 214b2ce3a (merge of PR 549), 341c22ff8 (line doc); gate log docs/queue/SERVER-LIMITS-FIX-REVIEW/gate.log

## Plan
Decided: blind review of PR 549 (`claude/server-limits-fix` 28ac267bc) against SERVER-LIMITS-FIX's brief; merge into `claude/release-v0` `--no-ff` only with no blocker; done once the push's CI is read green.
1. Diff `claude/release-v0`...PR head: only `client/viewer/check.mjs` (the check's server flag) and docs; the product's 256 and 16 untouched.
2. The cause: re-read the fix's evidence (`docs/transport/evidence/admission.md` §2026-12-16) and reproduce here: viewer check `--phones` under CI's Chromium 141 on the release tip red, on the PR head green; the flag back at 16 red (the mutation).
3. Merge at the release tip `--no-ff`, gate `--brief` on the merged tree, push, read the push's CI.
Rules out: a code conflict (blocker), any other change in the diff (blocker), a red CI (blocker, fix loop).

## Resume

2026-12-16 15:04 UTC: 16:00 CI on 214b2ce3a running (gate runs 49825297452, 49825279953; image 49825279996); waiting; next: line doc update on claude/release-v0, ledger.py done
2026-12-16 14:53 UTC: 15:45 gate --brief green on 214b2ce3a (docker rebuild skipped by name: docker.io unreachable here); merge pushed to claude/release-v0; next: read the push's CI (gate.yml run on 214b2ce3a)
2026-12-16 14:46 UTC: 15:35 gate run 4 green to the decoders' docker rebuild (docker.io unreachable from here); rerunning gate --brief with docker hidden so it skips by name; next: push merge, read CI
2026-12-16 14:33 UTC: 15:10 gate run 3 stopped on this host's missing CI deps (xxhash, meson, nginx, xdotool), installed; rerunning gate --brief on 214b2ce3a; next: push merge, read CI
2026-12-16 14:28 UTC: 15:00 gate run 2: viewer check incl. --phones green under Chromium 141; stopped at stale-port.mjs (this host's PLAYWRIGHT_BROWSERS_PATH unset); rerunning gate --brief on 214b2ce3a; next: push merge, read CI
2026-12-16 14:22 UTC: 14:50 gate run 1 stopped at prerequisites (wasm pkg missing here, built); gate --brief rerunning on 214b2ce3a in /tmp/rv-merge under Chromium 141; next: push merge to claude/release-v0, read CI
2026-12-16 14:20 UTC: 14:40 cause confirmed (16 + idle 3 s green under Chromium 141; tip green under Chrome 158); merge 214b2ce3a at tip 6e07bbd00, no conflict, local branch rv-merge in /tmp/rv-merge; running scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/SERVER-LIMITS-FIX-REVIEW/gate.log under Chromium 141; next: push to claude/release-v0, read CI
2026-12-16 14:19 UTC: 14:35 reproduced under Chromium 141 (interleaved x2): PR head green, tip and flag-at-16 red at check.mjs:412; next: cause probes (16 + idle 3 s; tip under Chrome 158), then merge at tip --no-ff and gate
2026-12-16 14:12 UTC: 14:22 setup: playwright 1.56.1 in /tmp/pw156, transport wasm build in /tmp/rv-pr; next: --phones red/green/mutant runs
2026-12-16 14:12 UTC: 14:20 plan pushed; diff read (check.mjs flag + docs only); next: reproduce --phones under Chromium 141 on release tip 6e07bbd00 (red) vs PR head 28ac267bc (green) vs flag at 16 (mutant), in worktrees /tmp/rv-tip /tmp/rv-pr
2026-12-16 14:11 UTC: claimed. Next: the brief.

## Result

Done, no blocker. PR 549 (`claude/server-limits-fix` 28ac267bc) merged into `claude/release-v0` `--no-ff` at `214b2ce3a` (tip was `6e07bbd00`, no conflict); line doc `341c22ff8`. The push's CI on `214b2ce3a` read green: gate run 49825279953 (push) and image 49825279996 success. The pull_request gate for PR 509 on the same commit (49825297452) is red on `scripts/check_links.py`, `docs/worker-start.md`'s six paths: the known merge-preview red MAIN-MERGE owns, not this change.
Nothing else changed: the diff is one flag in `client/viewer/check.mjs` `host()` (`--max-sessions-per-address 64`, one pointer comment) plus `docs/transport/evidence/admission.md` §2026-12-16 and `docs/lines/release.md`; the product's 256 and 16 untouched.
Cause, measured here independently (blind; loopback, the gate's 3-frame grey-16 series, CI's Chromium 141.0.7390.37 from playwright 1.56.1, interleaved, 2 rounds): PR head `--phones` green 2/2 (~28 s); release tip red 2/2 and the flag mutated to 16 red 2/2, each at `fullScreen` `check.mjs:412` (`waitForFunction` 30 s timeout), as CI. Probes, 1 run each: bound 16 with `--max-idle-timeout-ms 3000` green under Chromium 141 (so the held sessions are released at the idle timeout, as the fix says); the tip under Chrome for Testing 158 green.
Gate `--brief` green on `214b2ce3a` under Chromium 141 (`docs/queue/SERVER-LIMITS-FIX-REVIEW/gate.log`), after this container's missing CI tools were installed; the decoders' docker rebuild skipped by name (docker.io unreachable from here; CI ran it green).
Fixtures and limits: one cloud container, 4 cores, loopback only; the idle-timeout cause shown by one probe run, not by a per-session server log; no reader load measured.
Minor, not a blocker: m1, SERVER-LIMITS-REVIEW's m1 still stands (`deploy/README.md:312` and `docs/transport/design.md:126` quote 64 and 1024; DOCS-PASS).

For the owner, in plain words: the fix is right and is now in the release branch, whose checks are green again. I checked it without trusting the fixer: with CI's older Chromium, the phone test fails without the fix and passes with it, and it also passes if the server just forgets closed pages sooner, which confirms the old browser leaves closed pages counted for about 30 seconds. Your limit of 16 per address is unchanged for real readers; only the test's own server allows 64.
