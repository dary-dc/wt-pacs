state: done
started: 2026-12-25 20:56 UTC
heartbeat: 2026-12-25 21:05 UTC
by: d3TV8K28
outputs: PR 918 reviewed at d19eb0d86: blocker B1; findings docs/queue/ADMISSION-PER-ADDRESS-WHEN-CROWDED-REVIEW/

## Plan

Blind review of PR 918 (`claude/admission-when-crowded` d19eb0d86 into `claude/release-v0`).
1. Read the diff against the brief: option (1) or (2), the reasoning for (2) rejected checked against the code (retry, bound in all).
2. Rerun the server tests named in the Result; redo the two mutants (crowded always, crowded never) and see the new tests fail.
3. Check the retry's test unchanged; nothing outside the brief changed; look for a simpler form.
4. Browser (loopback): 17 pages from 127.0.0.1 on the branch's server, uncrowded (all admitted) and crowded (17th refused past 16).
5. scripts/gate.sh --brief (CI on PR 918 read if it ran); line-doc size on the merged tree.
Ends "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-25 21:02 UTC: server lib 195 pass at d19eb0d86; 3 mutants (crowded true/false/>) each fail the new server test; next: browser probe 17 pages (scratchpad probe17.cjs), gate
2026-12-25 20:57 UTC: diff read (admission.rs, server.rs tests, docs); next: cargo test -p series-server admission in worktree /home/user/rev at d19eb0d86, then mutants, browser 17 pages, gate
2026-12-25 20:56 UTC: claimed. Next: the brief.

## Result

Blind review of PR 918 (`claude/admission-when-crowded` d19eb0d86, merge base = `claude/release-v0` f238db911): **one blocker, not ready to merge**.
Code: option (1) as briefed; `cargo test -p series-server --lib` 195 pass; three mutants of `crowded` (always, never, `>`) each fail the new server test; the retry's test untouched and passing.
Browser (headless Chromium 159, 17 tabs from 127.0.0.1, one WebTransport session each, bare page not the viewer, two runs an arm interleaved): branch at defaults 17/17 open; branch with 32 places in all, the 17th refused; parent refuses the 17th in both.
B1: CI's `deploy` job is red on d19eb0d86: gate.yml's nginx step still expects one reader's 17th WebSocket refused; it is now admitted (uncrowded). The telemetry step after it did not run. Gate jobs green. The work's "CI did not run" is wrong (m1); m2 a README clause.
Fix rows appended: ADMISSION-PER-ADDRESS-WHEN-CROWDED-FIX and its review. Findings, script and raw rows: `docs/queue/ADMISSION-PER-ADDRESS-WHEN-CROWDED-REVIEW/`.
For the owner: the change works: on an idle server one office can now open a 17th page, and a half-full server still holds each address to 16. But a check in the deployment test still expects the old refusal and fails, so the branch needs that check updated before it merges.
