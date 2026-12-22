state: blocked
started: 2026-12-22 01:57 UTC
heartbeat: 2026-12-22 02:00 UTC
by: y9hK4Bt6
outputs: findings docs/queue/SAFARI-SESSION-REVIEW/findings.md (8a88a7e2d), PR 607 reviewed, not merged

## Plan

Decides: is PR 607 (claude/safari-session, 3c1407605) a measurement that stands as written, or does it need a fix row.
Checks, by §Reviews of queue-measure-2026-12-22.md, each from the branch and run 50935132395, not from the result's prose:
1. Page pushed before the first counted run: 2a2c320e9's commit time and push against the run's created_at; page unchanged after it.
2. Rows are what the page says: the committed rows against the page's arms, rounds, order (seeded, interleaved) and fields; the run's artifact against the committed rows.
3. Recompute every number in the evidence file from the rows (frames exact, stall frame, bytes, rounds).
4. Claims inside fixtures: loopback, two macOS runners, Safari version, no iPhone claim, no runner time quoted as a phone's.
5. Any arm below its best: WebSocket vs WebTransport set up equally; the stall not an artefact of the macOS build substitution or the driver.
6. Code: lab/ and workflow within the file's CI rules (push trigger on own branch, contents: read, no secret, pinned actions); nothing outside the brief changed.
Outcome: no blocker -> "ready to merge: branch, commit" (not merged, per the row); blockers -> append SAFARI-SESSION-FIX and -FIX-REVIEW.
Findings in docs/queue/SAFARI-SESSION-REVIEW/findings.md.

## Resume

2026-12-22 01:57 UTC: claimed. Next: the brief.

## Result

blocked on one blocker, as §The review fix loop asks: PR 607 (claude/safari-session at 3c1407605) reviewed blind; not merged.
Holds: page 2a2c320e9 on origin before counted run 50935132395; committed rows match both run artifacts (logs differ only by stripped ANSI colour); every number recomputes; claims inside the fixtures; CI rules kept; comment budget passes.
B1: the evidence says the media rides one stream, but the server opens one uni stream per frame (server/src/transport/link.rs:132). Its logs split the stalls (measured): macOS 15 waited to open frame 7's stream ("open uni", the peer's stream credit, derived from wtransport 0.7.2 source); macOS 26 waited writing ("write frame", byte credit).
So on macOS 15 the bound is likely about 7 frames a session, whatever their size; "recycleAtBytes under 7 MiB" (verdict, T9, owner question) is the wrong unit.
m1 the seeded order put the three wt rounds together; m2 the stripped colour codes are unstated; m3 the field quoted unnamed.
Appended SAFARI-SESSION-FIX (correct in place; a pre-registered 128 KiB-frame rerun splits count from bytes) and SAFARI-SESSION-FIX-REVIEW; no row waited on this review.
Line doc not touched: this row owns no branch; the fix row updates docs/lines/transport.md on claude/safari-session.
Fixtures: two GitHub macOS runners, Safari 27.2, loopback, 1 MiB synthetic frames; no iPhone.
Findings: docs/queue/SAFARI-SESSION-REVIEW/findings.md.
Plain words: Safari on a Mac does freeze, but on macOS 15 it seems to run out of "new picture" slots after about 7 pictures, not out of megabytes; reconnecting by size would not fix it, so the fix row measures smaller pictures before anyone picks a setting.
Owner: nothing yet; the recycling question waits on the fix row's unit.
