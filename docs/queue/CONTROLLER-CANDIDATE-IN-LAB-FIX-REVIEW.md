state: done
started: 2026-12-26 04:51 UTC
heartbeat: 2026-12-26 05:02 UTC
by: 583fj63A
outputs: claude/work-ledger docs/queue/CONTROLLER-CANDIDATE-IN-LAB-FIX-REVIEW/; reviewed claude/controller-candidate 75e913092, PR 963

## Resume

2026-12-26 04:55 UTC: findings pushed (no blocker, n1-n4); next: read gate (product) on 75e913092, then done
2026-12-26 04:52 UTC: claimed 04:52; reviewing claude/controller-candidate 75e913092 against cf33ad156: B1 code+mutants (own, in /tmp/wt-cc), B2 sentences vs rows and commit times. Next: cargo test both features, mutants, findings.md
2026-12-26 04:51 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26, blind review of `claude/controller-candidate` 75e913092 against cf33ad156 (PR 963, draft, into `claude/release-v0`); not merged. No blocker.
B1 closed: `(min_rtt / 8).clamp(4 ms, 16 ms)` is RFC 9406 §4.2's RttThresh (quoted, fetched 12-26; its constants are in §4.3). The test's bars 24, 90, 216 ms. My own eight mutants (ceiling removed as in cf33ad156, ceiling 15 and 17 ms, floor 3 and 5 ms, no floor, divisor 7 and 9) all fail `the_threshold_is_rfc_9406s`: `docs/queue/CONTROLLER-CANDIDATE-IN-LAB-FIX-REVIEW/mutants.txt`.
B2 closed: commit times checked (plan 03:54:33, model 04:05:50, protocol 04:07:07, first rows 04:11:32). The run's 04:05 start is the builder's account: no row carries a time. All 40 rows recomputed: every median, range and sojourn as given. The 1 % registered prediction is marked refuted, the model's agreement labelled after the fact, and the queue sentence corrected in place.
Nothing outside the brief changed (three files). Measured here: `cargo test` 229 passed with `lab-levers`, 206 without; comment budget ok.
CI on 75e913092: native, lab, deploy and parts green. Gate (product) red on `quic_and_the_websocket_present_one_certificate` ("Address already in use"): a file this branch does not touch, and the port race PR 946 fixes. No fix row; not rerun.
Minors n1–n4 for the gathering row (two times for the protocol, "holds" with no registered band, §4.2/§4.3, a stale line in the original row's Result): `docs/queue/CONTROLLER-CANDIDATE-IN-LAB-FIX-REVIEW/findings.md`. The line doc is not touched (this review does not push to the branch).
Ready to merge: claude/controller-candidate, 75e913092 (once gate (product) is green on a rerun or after PR 946).
For the owner: the fix does what the review asked. The "is there a queue?" test now stops at the published 16 ms limit, and the page now says plainly that the one prediction made before the run was wrong. The single red CI check is a known flaky test elsewhere, not this change. Nothing for you to decide.
