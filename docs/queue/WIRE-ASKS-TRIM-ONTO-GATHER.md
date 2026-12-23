state: done
started: 2026-12-23 15:04 UTC
heartbeat: 2026-12-23 15:51 UTC
by: vQ2zbte8
outputs: claude/release-wire-asks-trim, c359e3427, PR 750

## Resume

2026-12-23 15:33 UTC: Line doc pushed b5587f694; CI on d567d6a38 red only at the viewer's on-demand strip counts (STRIP-ON-DEMAND-COUNTS appended); waiting on CI's gate for b5587f694, then ledger.py done
2026-12-23 15:22 UTC: PR 750 open; CI gate run 51365013808 on d567d6a38 in progress, polled in background; next: ledger.py done with result
2026-12-23 15:12 UTC: Draft PR 750 (claude/release-wire-asks-trim d567d6a38 into claude/release-gather-2). Local gate stops at prerequisites (no wasm-pack); waiting on CI's gate for d567d6a38: gh api 'repos/dary-dc/wt-pacs/actions/runs?head_sha=d567d6a38...'. Next: read CI, ledger.py done
2026-12-23 15:11 UTC: Mutants 7/7 caught (docs/queue/WIRE-ASKS-TRIM-ONTO-GATHER/mutants.md). Running scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/WIRE-ASKS-TRIM-ONTO-GATHER/gate.log on d567d6a38; next: commit the log, draft PR into claude/release-gather-2, CI's gate
2026-12-23 15:10 UTC: Merge pushed: claude/release-wire-asks-trim d567d6a38 (parents 9b067f95b, e78d86b0d); server tests green default (162) and lab-levers (181). Next: mutants (trim: end_session accepted, frame:N honoured; goodbye: forward Ok(None), planner EndSession arm, the WebSocket yield), gate, draft PR into claude/release-gather-2
2026-12-23 15:07 UTC: Merge of e78d86b0d onto release-gather-2 resolved locally (EndSession kept as the goodbye, bounds required); next: server tests default and lab-levers, commit, push claude/release-wire-asks-trim (fast-forward of its old tip d4f6a7a2a)
2026-12-23 15:04 UTC: claimed. Next: the brief.

## Result

Done. Draft PR 750, `claude/release-wire-asks-trim` into `claude/release-gather-2`: merge `d567d6a38` (parents `9b067f95b`, PR 687's `e78d86b0d`), line doc at `c359e3427`; the branch's older tip `d4f6a7a2a` was an ancestor of `e78d86b0d`, so the push fast-forwarded it.
Conflicts in planner.rs, server.rs, server/README.md, docs/lines/transport.md, each hunk's choice in the merge commit. The auto-merge had silently removed `Command::EndSession`/`Step::End` while #641's goodbye still produces it: restored as the loop's goodbye (only `forward` makes it); the wire `end_session` stays refused, `frame:N` ignored, both bounds required. Three gathered tests moved to required bounds.
Checked (measured, this container; fixtures: the server's synthetic 2-200-frame test series, loopback, behaviour only): server tests default 162 and lab-levers 181 pass; workspace check clean bar the ingest crate whose build tool is missing here; 7 of 7 mutants caught (`docs/queue/WIRE-ASKS-TRIM-ONTO-GATHER/mutants.md`). Local gate stops at its WASM prerequisite (no wasm-pack; not installed).
CI's gate: `d567d6a38` run 51365013808 red once, product job only, at `check.mjs`'s on-demand strip counts (ts, 3/3 frames exact, strip read 1 of 3), code this merge does not touch; `b5587f694` (same code) run 51370107437 green. Appended STRIP-ON-DEMAND-COUNTS and its review for that check.
For the owner: the rule that a client must name both ends of a range, and the retirement of two unused asks, now sit on top of the gathered release without undoing the fix that ends a session promptly when a reader leaves. One viewer check failed once on CI and passed on the rerun from the next push; a row now looks for its cause.
