state: done
started: 2026-12-22 00:03 UTC
heartbeat: 2026-12-22 00:29 UTC
by: fRJMes23
outputs: claude/in-flight-on-release 16d3d984f (§5 fbbe4295c), PR 599 (draft, into claude/release-v0), CI gate green run 50932224153

## Resume

2026-12-22 00:19 UTC: waiting on CI's gate for claude/release-in-flight-on-release 16d3d984f; then ledger done with PR 599
2026-12-22 00:09 UTC: PR 599 open (draft); line doc at HEAD; next: read CI's gate on claude/release-in-flight-on-release, then ledger done
2026-12-22 00:08 UTC: §5 redone at fbbe4295c on claude/in-flight-on-release (also pushed to claude/release-in-flight-on-release for CI's gate); next: local gate --quick --no-browser, draft PR into claude/release-v0, done
2026-12-22 00:06 UTC: all of §5's code claims re-read at claude/release-v0 aa8e4958e (client/transport and server/src/transport unchanged since f76188be3) and quinn-proto 0.11.19 (connection/mod.rs lines moved by 3; reset conditioned on peer_completed_address_validation, true on a server); writing §5 next on claude/in-flight-on-release
2026-12-22 00:03 UTC: claimed; branch claude/in-flight-on-release from claude/migration-docs-review 45954012a (the reviewed state of PR 592); next: re-read §5's code claims at claude/release-v0 aa8e4958e and quinn-proto 0.11.19, rewrite (c)
2026-12-22 00:03 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22. §5 of `docs/transport/evidence/migration-mechanics.md` (data in flight) is redone against `claude/release-v0` `aa8e4958e` and quinn-proto 0.11.19, the release's pin. It is on `claude/in-flight-on-release` `16d3d984f` (§5 in `fbbe4295c`), branched from `claude/migration-docs-review` `45954012a`, in draft PR 599 into `claude/release-v0`. CI's gate is green: run 50932224153 on `claude/release-in-flight-on-release`. The local gate stops at its prerequisites in this container because the WASM client is not built. `check_links` shows 3 unresolved before and after the change. Theory only; nothing was run.
Every code claim is cited by file and line at `aa8e4958e`. The release's `client/transport/` and `server/src/transport/` are unchanged since `f76188be3`. quinn's lines are moved to 0.11.19, and the reset of `pto_count` now states its condition (always met on a server).
(c) is rewritten for one stream a frame with asks ranked first (*derived*):
- A frame can be overtaken only in the round trip before the old tail is declared lost. An ask whose tail was lost can be overtaken too.
- After that, the order is lost asks, then new asks, then lost fill frames, then the rest.
- The client keys every frame by index.
- The one assumption about order (the next fill starts when the run's last frame lands) then sends the overtaken frame twice. The second copy is dropped, and the next run waits one frame's bytes behind it. Nothing breaks.
The first text's reading of the shared stream is corrected in place with a dated note. `design.md`'s line and the transport line doc are updated.
For the review: §3 (lines 166 and 213) still says the server ships quinn-proto 0.11.18, and `client/transport/ts/session.ts:70–71`'s comment still names "shared mode". Both are outside this row.
In plain words: after a move, for about one round trip a later picture can arrive before one caught mid-way, even one the reader asked for. After that, the asked pictures come first again. A picture is never delivered twice or scrambled. At worst one picture is sent twice, which costs that picture's time on the new network.
