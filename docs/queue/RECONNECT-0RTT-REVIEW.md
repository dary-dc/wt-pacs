state: started
started: 2026-12-21 17:12 UTC
heartbeat: 2026-12-21 17:12 UTC
by: JGi7BcsF
outputs: (none yet)

## Plan

Decided: a blind review of PR 588 (`claude/reconnect-0rtt` b532f31fb), findings here, nothing merged, no code.
(1) Every verbatim quote re-fetched from its source (RFC 9000, 9001, 8446, the WebTransport-over-HTTP/3 draft at the
revision it names) and compared word for word. (2) Every source claim re-read at its tag: Chromium at the tag it names,
quinn / quinn-proto / rustls at the versions `server/Cargo.lock` pins. (3) Each band of (e) recomputed from the
2026-12-10 rows and `network-change.md` §4's arms. (4) Replay classes of (c) checked against `docs/WIRE.md`.
(5) design.md lines and line doc checked against CLAUDE.md §Docs. Severity: blocker (a wrong claim the owner would act
on), major, minor, nit. Blockers append `-FIX` and `-FIX-REVIEW` rows to the queue file.

## Resume

2026-12-21 17:12 UTC: claimed. Next: the brief.

## Result
