state: done
started: 2026-12-26 02:17 UTC
heartbeat: 2026-12-26 02:27 UTC
by: aBrWSwpr
outputs: docs/queue/LIST-EVERY-GESTURE-THEORY-REVIEW/findings.md on claude/work-ledger 7b245472a; reviewed claude/list-every-gesture 5eb70afcf, PR 951: not ready

## Plan

Decided by this review: whether `claude/list-every-gesture` 5eb70afcf (PR 951) is ready to merge into `claude/list-bounded`, or which fix rows it needs.
1. Read the brief, the work's plan and the page against them: every case the brief lists has a row or a reason; the rule in five lines; losses with repair or accept; cells to run with predictions; plain prose with 10 to 19 per message.
2. Code: rerun `node lab/ask-order/gestures.mjs --all` and `--check`; recompute the rows files and diff them against what is committed; redo the three mutants and add one of my own; check the model drives the real page modules, not copies.
3. Numbers: recompute the page's headline waits (10 to 19, burst-back, the 9.5 s pause) from the rows; derived message bytes rechecked by hand.
4. Scope: claims labelled theory/derived; nothing timed quoted as a reader's wait; nothing outside the brief changed; the simpler form looked for.
5. Gate on the branch (`scripts/gate.sh --brief`), line-doc size on the merged tree.
Checked by: findings.md on the ledger with each finding's source; ends "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-26 02:24 UTC: rows reproduce byte-for-byte (both files), --check holds, three mutants as stated; own mutants: no let-go and no raise pass --check; findings drafted; next: gate on the branch (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/LIST-EVERY-GESTURE-THEORY-REVIEW/gate.log), line-doc size on the merged tree, findings.md, fix rows
2026-12-26 02:18 UTC: page and model read (claude/list-every-gesture 5eb70afcf); next: rerun --all into scratch and diff rows, --check, mutants, own mutant; then findings.md
2026-12-26 02:17 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: blind review of `claude/list-every-gesture` 5eb70afcf (PR 951). **Not ready to merge**: fix rows LIST-EVERY-GESTURE-THEORY-FIX and its review appended; LIST-GESTURES-TRIAL now also needs that review. Findings: `docs/queue/LIST-EVERY-GESTURE-THEORY-REVIEW/findings.md`.
Rerun: both rows files reproduce byte for byte; `--check` holds; the three mutants fail what the page says. Gate stops at its prerequisites here (WASM client not built); comment budget, links and line-doc size on the merge onto `claude/list-bounded` 378dbe4f4 pass by hand. CI did not run.
Fixtures as the page's: 120 frames, 24-frame window, groups of 1, 2 frames written, round trip 0.25 and 4 Tf, no loss, order only, nothing timed.
* B1: the "ships" arm runs on the bounded server (2 frames written, an ask overtakes a begun frame). The product writes up to quinn's 10 MB ahead with no stream priority (read). So "ships" is better in the model than what ships, and the one loss to it may be an artefact.
* B2: under finishing what is begun (the page's own repair), less arriving equals whole on every wait in all 46 configurations and sends fewer bytes. So "rejected" holds only if a begun frame may pause.
* M1: rules 3 and 4 pass `--check` when removed. M2: a written frame keeping its rank (no raise) ties ships at burst-back at both round trips and is not compared with the page's repair.
* m1–m4: a second, quarter-frame loss to ships; 7 to 36 frames, not 6 to 30; the thin-upstream ACK comparison; trace.mjs not brought over.
New only stays rejected, and the owner's claim stands.
For the owner: the theory's main answer holds. Sending only what is new fails a fast stop, as you said. But its comparison with today's product used a server better than today's, and "the list less what is arriving" is only worse than the whole list if the server may pause a frame it has begun. That is your open question, so the fix keeps it open rather than settling it on the side.
