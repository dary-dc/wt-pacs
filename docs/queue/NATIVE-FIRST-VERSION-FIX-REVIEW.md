state: done
started: 2026-12-23 16:10 UTC
heartbeat: 2026-12-23 16:14 UTC
by: 65ke8sAm
outputs: docs/queue/NATIVE-FIRST-VERSION-FIX-REVIEW/findings.md (8189c3159); reviewed claude/native-first-version 377388818, PR 753, not merged

## Resume

2026-12-23 16:11 UTC: 2026-12-23 16:14 UTC: claimed; reading the diff 389b418df..377388818 against findings B1, M1, M2, m1-m5; next: recompute B-dead, P4, M2 margin, write docs/queue/NATIVE-FIRST-VERSION-FIX-REVIEW/findings.md
2026-12-23 16:10 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23, blind: `claude/native-first-version` `377388818` (PR 753) closes B1, M1, M2 and m1 to m5, nothing else changed, no blocker; not merged. ready to merge: `claude/native-first-version`, `377388818`.
* B1(i): the build list and §3 rule 2 take the dial off the event loop; the source claim holds (`run.rs:334`/`:343` inside the `select!` at `:116`).
* B1(ii): quinn-proto 0.11.19's PTO read from the crate itself (sha256 matches `patch_crate.sh`): 999 ms, then 2.0 s; the lab's patches leave a client's timer alone. With a 0.5 s dead window the new connection is ready at about `D_rt` + 1.08 s, inside the old path's 2 s. Plain reconnect is late by `D_rt` + 0.47 s + φ, make-before-break by nothing: the arms separate (derived, recomputed).
* M1 (0.28 s + `D_rt`), M2 (φ seeded and logged; P1's band 2.5 %, "about 3 %") and m1 to m5 recomputed or read at their sources.
* Scratch merge onto `claude/release-v0` `987a442d2` clean; line-doc size step passes (native.md 10 802 B). No CI run on the commit (docs only).
* n1: the "wtransport default not read" limit can close: the switch client dials raw quinn (`wire.rs:33`), default 333 ms. n2, n3 in `docs/queue/NATIVE-FIRST-VERSION-FIX-REVIEW/findings.md`.
For the owner: the test plan's fix does what the review asked. The short "dead Wi-Fi" case now tells the two reconnect styles apart, and the tool's pause while dialling is listed to be fixed before any run. The trial row can start from this branch.
