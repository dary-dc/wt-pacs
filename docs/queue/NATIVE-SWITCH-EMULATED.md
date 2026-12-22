state: done
started: 2026-12-22 00:23 UTC
heartbeat: 2026-12-22 03:15 UTC
by: d1Vd17Qn
outputs: claude/native-switch-emulated 45d4b9475, draft PR 613

## Resume

2026-12-22 03:14 UTC: 62d481477: cells' rows committed (runner-cells/, runs.tsv, summary.tsv). Next: results + plain prose in the page, line doc, ledger done
2026-12-22 03:11 UTC: 10 of 12 cells done in run 50949525501; waiting on lost-500/0/pace and lost-0/1/pace
2026-12-22 02:42 UTC: waiting on run 50949525501's pace cells (~03:25); then /tmp/claude-0/fetch_cells.sh
2026-12-22 02:23 UTC: waiting on run 50949525501's cells; then /tmp/claude-0/fetch_cells.sh
2026-12-22 02:12 UTC: b76b09bcc: rerun 50949525501 (cells) running; appears fill cells done. Next: /tmp/claude-0/fetch_cells.sh, emulated_rows.py per cell, rows (no pcaps), results
2026-12-22 01:58 UTC: b76b09bcc: run 50942214642's cells lost their artifacts (root-owned out/, workflow bug) and were cancelled; rerun 50949525501 started ~02:02 (cells ~03:25). Next: /tmp/claude-0/fetch_cells.sh, reader, rows, results
2026-12-22 01:48 UTC: a1e0bb33c: page has both interventions runs. Waiting on the 12 cells of run 50942214642; then /tmp/claude-0/fetch_cells.sh (gh api artifacts), emulated_rows.py per cell, commit rows.tsv/switch.tsv/server logs (no pcaps), results
2026-12-22 01:39 UTC: 84c01e96a: interventions run 2 (ARP fixed) all as predicted, rows runner-interventions-2/; I3 resumption now read on the runner too. 12 cells of run 50942214642 running (~03:00). Next: download cell artifacts, reader, commit rows without pcaps, results in the page
2026-12-22 01:11 UTC: draft PR 613 opened (into claude/release-v0). Waiting on run 50942214642 (interventions then 12 cells)
2026-12-22 01:11 UTC: fc68c784d: interventions run 1 all as predicted (rows runner-interventions-1/), ARP artefact fixed, window corrected to BBR 240000; counted run 50942214642 started (interventions then 12 cells, ~03:05 UTC). Next: open draft PR into claude/release-v0; when the run ends download artifacts (gh api repos/dary-dc/wt-pacs/actions/runs/50942214642/artifacts), emulated_rows.py per cell, commit rows (no pcaps), results + plain prose in the page, line doc, ledger done
2026-12-22 00:50 UTC: 510b1aa54: reader decrypts the server Initial (I3 resumption); workflow now triggers only on its own file. Counted CI run 50937815952 (at 5d32299d8) running; runs 50938826834 and 50938922405 cancelled (duplicates from pushes). I3 resumption run locally into /tmp/claude-0/local (no netem; behaviour only). Next: download artifacts, emulated_rows.py, commit rows+summary, results
2026-12-22 00:44 UTC: 5d32299d8 pushed: page docs/native/evidence/migration-arms-emulated.md (pre-registered at 07621f4bc), driver lab/switch-client/emulated.py, reader emulated_rows.py, workflow migration-arms-emulated.yml; CI run 50937815952 running (I1-I4 + 12 cells). Next: wait (gh api repos/dary-dc/wt-pacs/actions/runs/50937815952), download artifacts (gh api .../artifacts), run emulated_rows.py, commit rows, write results
2026-12-22 00:31 UTC: 70d1ddbae: lab/switch-client/emulated.py works (dry run E-err, no netem: send_error ENETUNREACH then move). Next: analysis script, the page (decision, deviations) pushed, then CI workflow with netem for I1-I4 and 12 cells x 20 rounds
2026-12-22 00:24 UTC: Branch claude/native-switch-emulated (release-v0 + lab/switch-client at 3687932f5) pushed; netem missing in this container's kernel (tbf works) so the timed §5.2 run goes to a CI runner per the queue's CI rule; next: build, interventions I1-I4 locally, the run script
2026-12-22 00:23 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: native-migration.md §5.1 I1–I4 and §5.2 run as written on GitHub's ubuntu-24.04 runner (netem; this container has no sch_netem and no IPv6), switch client at 3687932f5. Page: docs/native/evidence/migration-arms-emulated.md (pre-registered at 07621f4bc, before any counted run); rows under lab/switch-client/rows/2026-12-22-emulated/.
I1–I4 as predicted, twice: C0 survives Wi-Fi lost and the server resets RTT (333 ms) and window; dual-stack port-only change resets, IPv4 bind keeps; 0-RTT unavailable, the reconnect is a PSK resumption (ServerHello decrypted); E-err sees ENETUNREACH at its next send. D0 does not run.
Rounds: 12 cells x 20 rounds x 4 arms, 960 runs, no core above 15 %. D1, E-os, E-err move or re-dial every time; no bound arm moved passively (0/720). C0 dies during a fill (78/80): nothing of its own to send, no probe. Pace waits inside §4's bands 462/480.
Corrections: the server's initial window is BBR's 240,000 bytes, not 12,000 (page corrected in place); ARP on the emulated link added one R (fixed before the rounds). On Wi-Fi appears the in-flight frame still lands over the old path, cheaper than §4's row; the tool's D1 is not make-before-break.
Not run here: scripts/gate.sh (the container lacks the WASM build prerequisites); check_links and the comment budget pass (one unresolved path carried from PR 585's README).
Outputs: claude/native-switch-emulated 45d4b9475, draft PR 613 into claude/release-v0. NATIVE-SWITCH-EMULATED-REVIEW next.
For the owner: three of the four switch methods behave as predicted; "do nothing" gets stuck when a whole series is downloading as Wi-Fi drops. No time here is a phone's; the phone run can go ahead as planned.
