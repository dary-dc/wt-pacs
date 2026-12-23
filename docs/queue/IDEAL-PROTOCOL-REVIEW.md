state: done
started: 2026-12-23 16:51 UTC
heartbeat: 2026-12-23 16:56 UTC
by: pQjNwGFz
outputs: claude/work-ledger e848dc16d (findings; fix rows appended); reviewed claude/ideal-protocol 23c194d09, PR 763, not merged

## Plan

Blind review (§Reviews) of `docs/design/protocol.md` on `claude/ideal-protocol` (`23c194d09`, PR 763), a docs-only page.
1. Against the brief's items (1)-(5) and its plan: each gesture, each candidate's columns, the ADRs re-judged, sources, the table, the count, the x-per-byte, advocates.
2. Each code claim re-read in the code at the branch's base (65 asks after a jump, the double send on a jump, the line counts, WIRE.md's messages).
3. Each quote checked verbatim against its source (RFC 9110, RFC 9218, moq-transport-23, PS3.18); each number labelled; the 1.018x recomputed.
4. Links (`scripts/check_links.py`) and the line doc's size on a scratch merge onto `claude/release-v0`.
Findings in `docs/queue/IDEAL-PROTOCOL-REVIEW/findings.md`: blockers append FIX and FIX-REVIEW rows; else "ready to merge: branch, commit".

## Resume

2026-12-23 16:54 UTC: 2026-12-23 17:10 UTC: read the page against the brief; code claims, ADR and source quotes checked (RFC 9110/9218, moq-23, PS3.18 current=2026e verbatim); links and line doc on a scratch merge onto release-v0 f893d7743 green; gate stops at the wasm pkg prerequisite. Found B1 (the cancel ADR re-judged wrongly: C/B drop unwritten frames), M1 (count misses files). Next: findings.md, FIX and FIX-REVIEW rows, done blocked.
2026-12-23 16:51 UTC: claimed. Next: the brief.

## Result

Blind review of `docs/design/protocol.md` on `claude/ideal-protocol` at `23c194d09` (PR 763), docs only, code read at `f893d7743`; not merged: `docs/queue/IDEAL-PROTOCOL-REVIEW/findings.md`.
B1: §4 says the cancel refusal "stands under every candidate", but under C and B a new want replaces the last and the server drops frames it holds and has not written, which is the cancel `reject-server-cancel.md` refused; A keeps the refusal, C and B reverse it. The ordering ADR's generation-keying sentence is not answered.
M1: §5's count leaves out files that change (the WASM client's fill, the transport contract's clauses and rigs, server.rs's wire tests, client/telemetry's parser).
m1-m5, n1: B's 74 B with `have` is 64 B; C's example is 111 B, outside its range; "37 lab files" is 23 or 59 by the command; "queue row 249" in docs/; advocates were subagents of the writing session; for a step C sends one message as A does, with more bytes; a MoQ section number.
Checked right: every RFC 9110/9218 and MoQ-23 quote verbatim, PS3.18 quotes verbatim in the current (2026e) edition; every code citation; 38/45 B; 65 frames; 1.018x; links and line docs on a scratch merge onto release-v0. Gate: stops at the WASM pkg prerequisite here (gate.log).
Appended IDEAL-PROTOCOL-FIX (needs this row done) and IDEAL-PROTOCOL-FIX-REVIEW; nothing else waited on this review.
Fixtures: `dbts_a1`'s size only; nothing run.
For the owner: the proposal's main reasoning holds and its sources are quoted right, but it tells the team that the new messages keep our old "no cancel" decision, when they in fact undo it: replacing the wanted list makes the server drop frames it has not sent yet. That may well be right today, since it saves bytes, but the team should be told it, and the code count should include every file that changes. A short fix row does both before the team reads it.
