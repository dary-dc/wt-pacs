state: done
started: 2026-12-22 22:56 UTC
heartbeat: 2026-12-22 23:04 UTC
by: P35tAwaU
outputs: docs/queue/QUIC-PATCH-OUT-REVIEW/findings.md; reviewed claude/quic-patch-out fd0798a64 (PR 673), not merged

## Resume

2026-12-22 23:01 UTC: 2026-12-22 23:01 UTC: tests green (168/175), patched source diff = the patch only, rows recomputed, server checks in docs/queue/QUIC-PATCH-OUT-REVIEW/checks.log (not pushed yet). Next: a_lost_first_flight x3, old-tree removed tests, findings.md, done
2026-12-22 22:57 UTC: 2026-12-22 22:57 UTC: diff read at fd0798a64; findings so far: paths-inventory B5/B6 still present-tense. Next: cargo test -p series-server (default, lab-levers), patched-source diff vs 524e57ed0, recompute docs/queue/QUIC-PATCH-OUT rows
2026-12-22 22:56 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/quic-patch-out`, `fd0798a64` (draft PR 673), with m1's two doc lines, after CI's gate on the merged tree.
Rerun: server tests pass (168 default, 175 lab-levers); `a_lost_first_flight_is_repeated_whole` 3 of 3; the other three patches apply.
Derived: the patched quinn-proto source loses exactly the patch's lines (38, 36 non-blank) and gains none.
Measured rows recomputed (loopback relay, quinn client, debug builds, 30 dials a cell, interleaved): 58.4/58.7 ms clean, 1 059.2/1 059.1 ms with the first flight dropped, as stated. On 524e57ed0 the removed tests pass with the flag on, so the probe would have seen the patch.
Release binary: absence checks OK, no trace of the flag. Nothing outside the brief; build.sh's sed fix repairs a pattern already broken on the base.
m1: docs/paths-inventory.md rows B5 and B6 still describe the patch as shipped; two lines to append at the merge (findings.md). n1, n2 nits.
Not run: the gate stops at its prerequisites here (no wasm32 target). No CI run on fd0798a64: this review's push of it to `claude/release-quic-patch-out` was refused by the session's permission check.
Findings: docs/queue/QUIC-PATCH-OUT-REVIEW/findings.md.
In plain words: removing the server's private change to the QUIC library is safe. Connections set up exactly as before, which the code and the timings both show. Two lines of an inventory still describe the old change as shipped and should be corrected when this is merged. The full CI check has not run on it yet.
Owner: let CI's gate run on the merged tree (or allow a push to a `claude/release-*` branch) before the merge.
