state: done
started: 2026-12-21 18:07 UTC
heartbeat: 2026-12-21 18:10 UTC
by: UjYKoT7J
outputs: claude/reconnect-0rtt d90d0e217, PR 588

## Resume

2026-12-21 18:09 UTC: 2026-12-21 18:25 UTC: B1, m1-m5, n1-n4 closed on claude/reconnect-0rtt 5a4ce1930 (evidence page, design.md line, line doc). Next: gate --quick, PR 588 body, done.
2026-12-21 18:07 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: RECONNECT-0RTT-REVIEW's findings closed on `claude/reconnect-0rtt` (PR 588, draft, not merged) at `d90d0e217`.
B1: the false "this server never does [a Retry]" corrected in place; past half of either admission bound (128 in all or 8 an
address by default) an unvalidated dial is retried (`server.rs:129–131`, source). Added, each labelled: (a) four crowded rows
(3 round trips today; 2 with a token or with 0-RTT; 1 with both), resting on RFC 9000 §8.1.3 and §17.2.5.3 (verbatim, fetched
2026-12-21) and quinn-proto 0.11.19 `token.rs:162/186`, `endpoint.rs:664/1212`, `connection/mod.rs:2527`; (c) a replay past half
a bound gets a Retry and no slot; (d) 3 and (e): past half a bound `T0 = R` for any frame, `2R` with a token (49–111 / 98–222 ms
on mobile, derived); the owner's section. m1 2–8 %, a lower bound; m2 the evidence file in place of a row name; m3 design.md's
line names every case; m4 `:530`; m5 the fetch() pool's later 0-RTT labelled theory; n1–n4 as found (n4: the uncited file dropped
from Sources). Line doc and PR body updated. Gate not run: the container lacks the built WASM client (prerequisites step);
`check_links.py` shows no new unresolved path. Fixtures: as the page's, no crowded server run; the 3x and 0-RTT-after-Retry
server path is theory.
In plain words: the page now says that when our server is busy it makes new clients prove their address first, costing a round
trip, and that there 0-RTT and address tokens are each worth a full round trip for a native app; for the browser nothing changes.
