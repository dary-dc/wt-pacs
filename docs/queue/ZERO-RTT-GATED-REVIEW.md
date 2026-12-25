state: done
started: 2026-12-25 15:33 UTC
heartbeat: 2026-12-25 15:43 UTC
by: ZqEWeP7R
outputs: docs/queue/ZERO-RTT-GATED-REVIEW/ (findings, mutants); verdict on PR 857 e94c4dd4e

## Plan

Blind review of PR 857 (`claude/zero-rtt-server-cost`, tip e94c4dd4e) against ZERO-RTT-GATED's brief and plan, per §Reviews.
(1) Merge: release-v0 851d5130c and gate-on-release-prs 850e867ae are ancestors; the serve_raw conflict read as a union.
(2) Gate: CI's check-runs at the tip read by gh api; locally the server tests with both features (no WASM toolchain here: named, not installed).
(3) Mutants: the six 0-RTT tests' five mutations redone here on the tip, each must fail a test.
(4) The cause cell: rows recomputed from docs/transport/evidence/zero-rtt-server-cost/{cause,clock}/; protocol commits precede the rows' commit; claim inside the fixtures; the BBR ProbeRtt cause checked against quinn 0.11.19's source.
(5) Attacker's read: every path an early (0-RTT) message reaches in server code: what it may ask, what it costs, replay, amplification, state held, before the handshake confirms.
(6) Simpler form looked for; nothing outside the brief changed (diff against the merge base).
Ends "ready to merge: branch, commit" or the fix rows appended to queue-measure-2026-12-22.md. Not merged (row: not merged).

## Resume

2026-12-25 15:42 UTC: 16:05: findings + mutants pushed (docs/queue/ZERO-RTT-GATED-REVIEW/); verdict ready to merge e94c4dd4e, m1-m3 minor. Next: done.
2026-12-25 15:36 UTC: 15:50: plan pushed; reading PR 857 at e94c4dd4e (code, page §Replay); server tests building. Next: tests, mutants, sources, attacker read.
2026-12-25 15:33 UTC: claimed. Next: the brief.

## Result

Done 12-25: a blind review of PR 857 (`claude/zero-rtt-server-cost`) at `e94c4dd4e`. **Ready to merge: `claude/zero-rtt-server-cost`, `e94c4dd4e`.** Not merged: taking 0-RTT is the owner's decision. Findings are in `docs/queue/ZERO-RTT-GATED-REVIEW/findings.md`.
Checked:
* Both merges are in the tip, and nothing outside the brief changed.
* CI is green at the tip on product, lab, native, parts and deploy.
* Server tests pass here, 197 and 203 with telemetry. The full local gate was not run: this container has no WASM toolchain.
* Six mutants were redone, each killed (`mutants.txt`).
* Both protocols were committed before their rows, and the rows are interleaved. The two tables recompute to the digit.
* The BBR ProbeRtt cause was confirmed in quinn-proto's source (`is_min_rtt_expired` is `true` until a first ProbeRtt). The page's rustls, quinn and wtransport sources were read.
Attacker's read (*derived*): no code defect. Before the handshake an early message can only ask for frames. Anything else ends the session, the gate stays shut on a connection that never completes, and only the control stream is read.
Minors, no fix row:
* m1: §Replay counts only replayed flights. A reader can mint two early flights per dial and send them from forged addresses. That evades the per-address bound, but not the Retry at 128 sessions. The memory ceiling stays below the existing 256 × 10 MB; reaching it takes one address instead of 16.
* m2: design.md quotes a 0.65 `R` gap; a second run measured 0.34 `R`.
* m3: the WebTransport ALPN's early data is untested.
For the owner: the code does what the page says, and every test catches the break it was written for. The one thing the page understates: someone who visits once can fake later visits from other addresses. Each fake visit makes the server read ahead up to 10 MB for 30 s, but the server's crowding rule caps how many there can be, below what attackers could already do without 0-RTT. Whether to take 0-RTT is yours.
