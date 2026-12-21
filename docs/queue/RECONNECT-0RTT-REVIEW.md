state: done
started: 2026-12-21 17:12 UTC
heartbeat: 2026-12-21 17:18 UTC
by: JGi7BcsF
outputs: findings: claude/work-ledger docs/queue/RECONNECT-0RTT-REVIEW/findings.md (2abb24e21); PR 588 reviewed, not merged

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

Done 2026-12-21: blind review of PR 588 (`claude/reconnect-0rtt` b532f31fb), not merged. Findings: `docs/queue/RECONNECT-0RTT-REVIEW/findings.md`.
Held: every Sources sha256 matches a fresh fetch (5 RFCs, draft-17, Chromium 159.0.8154.59, QUICHE ac027f3065b8, the four crates
Cargo.lock pins); all 15 quotes verbatim; every code line re-read at its version (one off by one); (e)'s terms as network-change.md has them.
Blocker B1: "this server never does [a Retry]" is false: the accept loop retries an unvalidated dial once half of either admission
bound is taken (server.rs:129–131, WIRE.md says so). Past that point a token for the client's IP saves a whole round trip, and a
reconnect from a new IP pays the Retry today; with 0-RTT the Retry's token validates the address, so the 3x cap stops mattering and
0-RTT saves a full round trip for any frame size. (a), (c), (d) 3, (e) and the owner's section change.
Minor: m1 2–7 % is 2–8 % and a lower bound; m2 a queue-row name in docs/; m3 design.md's line drops two cases; m4 a line number; m5 an
unsourced "source" label. Four nits. RECONNECT-0RTT-FIX and its review appended. The line doc is left to the fix row (no branch of
this row's own). Gate not run: documents only, nothing merged.
In plain words: the page's sources are right and its main answer stands for a quiet server (0-RTT does nothing for the browser and
little for a native reconnect), but it missed that our server, when busy, makes every unknown client prove its address first, which
costs a round trip; there 0-RTT and address tokens are worth a full round trip each. The page must say so before the owner weighs it.
