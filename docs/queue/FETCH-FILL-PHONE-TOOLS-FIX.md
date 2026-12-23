state: done
started: 2026-12-23 12:22 UTC
heartbeat: 2026-12-23 13:17 UTC
by: xbJqFqSw
outputs: claude/fetch-fill-phone-tools 6572aa4cc, PR 730

## Resume

2026-12-23 13:05 UTC: dry run 51331744155 still in its rounds; waiting. Next: rows into 2026-12-23-phone-dry-4, trial, paragraph, line doc, PR 730, done
2026-12-23 12:46 UTC: dry run 51331744155 in its cell step (rounds); still waiting. Next as above: rows into 2026-12-23-phone-dry-4, trial, paragraph, line doc, PR 730, done
2026-12-23 12:27 UTC: 13:15: waiting on dry run 51331744155 (gh api repos/dary-dc/wt-pacs/actions/runs/51331744155). Mutants and gate log on the ledger (acfd72a42). Next: rows into frames-over-http3/2026-12-23-phone-dry-4, trial read, a paragraph, line doc, PR 730 body, done
2026-12-23 12:26 UTC: 13:05: c3d058395 page amended (B1 policy, minutes, m1, m2, n1). Dry run 51331744155 in progress. Next: gate --quick, then the run's rows into 2026-12-23-phone-dry-4, a paragraph, line doc, PR 730 body
2026-12-23 12:26 UTC: 12:58: 215ab39de pushed (B1 script stop and cap, B2 tests: 10 mutants all killed). Dry run 51331744155 in progress. Next: page (B1 policy, waits in minutes, m1, m2, n1), then the run's rows: gh run download 51331744155 -n fetch-fill-phone -D docs/transport/evidence/frames-over-http3/2026-12-23-phone-dry-4
2026-12-23 12:23 UTC: 12:40: read the brief, findings and PR 730 at 8d972e6dd. Next: B1 (holders stop after the reach check, held tries printed, a cap of 3 in a row), B2 tests, m1/m2/n1 page, then the emulator dry run on push
2026-12-23 12:22 UTC: claimed. Next: the brief.

## Result

Done: B1, B2, m1, m2, n1 of `docs/queue/FETCH-FILL-PHONE-TOOLS-REVIEW/findings.md` closed on `claude/fetch-fill-phone-tools` (215ab39de code, c3d058395 page, 6572aa4cc dry run); PR 730 updated, not merged.
B1: `fetch_fill_phone.sh` stops before the rounds if cellular is still up 90 s after the reach check, naming the packages requesting it; a try that starts with cellular up prints its holder ("close it"); `--held-stop 3` stops the rounds at the third in a row, rows kept. The page says so and adds the waits to the minutes (about 1 to 1.25 h). Found on the way: `holders` also names a package while cellular is down (dry run 3's rows), so the stop is on cellular up, not on a name.
B2: tests of `trial` end to end on small files, the noise rule's edge, both half-way counts, `--order`, the wait for cellular and the held stop; 10 mutants (the review's 7 and 3 of the new code), 10 killed (`docs/queue/FETCH-FILL-PHONE-TOOLS-FIX/mutants.txt`). 74 tests pass.
m2: a 4-4 split now reads refuted (holding needs shorter in more than half); the code had read it as holding; page amended before any phone run. m1: worded, and what was there written to `found.txt`. n1: 2.4 MB a try, about 2.7 MB with a resend and 5% overhead (taken), about 87 MB in all.
Clean dry run (*measured*, behaviour only): 51331744155 at 215ab39de, search app disabled first: 32 of 32 tries, no wait for cellular, no void drop, the fill moved 16 of 16; `trial` (rerun byte for byte) read 8 paired rounds: refuted on the emulator, where no arm waits; nothing about the decision.
Fixtures: one ubuntu-24.04 runner, android-36 emulator, Chromium 162 snapshot, synthetic 60 x 100 KiB series; no time quoted as a phone's.
Gate: `scripts/gate.sh` stops at the WASM prerequisite in this container (no wasm-pack); comment budget, check_links, handover tests and the line-doc size on a scratch merge onto claude/frames-over-http3-design pass.
For the owner, in plain words: the phone test now refuses to start if an app keeps mobile data up, tells you which app to close if one does during the test, and stops after three such tries instead of wasting the hour; the parts of the reading that decide the answer are now each covered by a test that fails when broken. A clean run on the emulator went through all 32 tries and read the answer end to end. The fix review is next.
