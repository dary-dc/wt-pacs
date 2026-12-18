state: done
started: 2026-12-18 13:34 UTC
heartbeat: 2026-12-18 13:37 UTC
by: u1EF52vT
outputs: claude/on-demand-limits 71d4e0234, PR 567

## Resume

2026-12-18 13:36 UTC: docs on claude/on-demand-limits 5531ae035 pushed (design.md known limit + open question; 256/16 in deploy/README and transport/design); next: gate --quick --brief, draft PR, line docs, done
2026-12-18 13:34 UTC: claimed. Next: the brief.

## Result

Done, docs only: `claude/on-demand-limits` 71d4e0234, draft PR 567 into `claude/release-v0`, not merged.
`docs/client/design.md` §Known limits gains on demand's fast scroll; §Open gains *On demand past the decoder's rate*
(options a late frame painted when nearer, passed frames let go, decode around the reader from kept copies; decided by a
timed scroll over kept frames at several speeds). *Derived*, re-run on release-v0 18c8bbb6f's controller in node
(`docs/queue/ON-DEMAND-LIMITS/fast-scroll.mjs` and `.out`; fixtures: a synthetic 64-frame 3×2 series, a stub downloader,
the five late decodes chosen, not measured): steps 0 to 40, frames 3, 9, 17, 26, 33 late, then 40 → painted 40 alone,
held all six. No test added: `controller.test.mjs` *a frame of a replaced want is kept* already makes the claim in small.
Session limits 256 and 16 (`admission.rs:8–9`): 64 → 16 at `deploy/README.md` (two lines), 1024/64 → 256/16 at
`docs/transport/design.md`; dated history and the check's own `--max-sessions-per-address 64` kept; a `deploy/README.md`
§What goes wrong entry: the 16 shared behind one public address, an abrupt close holds its place until the session is
seen idle (WebTransport: `--max-idle-timeout-ms`; the WebSocket through nginx not measured). Checks: link check 3
unresolved, the parent's same 3; controller tests 75/75; the full gate not run (no code), CI read after the push.
For the owner: on demand asks only the frame under your hand; scroll faster than frames decode and the ones in flight
still finish, are not shown because you have moved on, and stay in memory. That is now written down, with three ways to
fix it and the run that would choose; the deploy notes now quote the real 16-per-address and 256 limits.
