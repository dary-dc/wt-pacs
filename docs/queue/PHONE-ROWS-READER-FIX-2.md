state: done
started: 2026-12-23 14:58 UTC
heartbeat: 2026-12-23 15:07 UTC
by: NNLMxd7N
outputs: claude/phone-rows-reader dbc208b45, PR 745

## Resume

2026-12-23 15:07 UTC: dbc208b45 on claude/phone-rows-reader; artefacts in docs/queue/PHONE-ROWS-READER-FIX-2/; next: PR 745 body, ledger.py done
2026-12-23 15:02 UTC: e99839e6d on claude/phone-rows-reader: B1 fixed (straddles read, note, counted apart), m1-m5 tested; mutants all killed (docs/queue/PHONE-ROWS-READER-FIX-2/ to push); next: README, line doc, scratch merge + gate, PR 745 body, done
2026-12-23 14:58 UTC: claimed. Next: the brief.

## Result

B1 closed on `claude/phone-rows-reader` dbc208b45 (PR 745 updated, draft, into `claude/switch-wait-first-ask`; not merged). `phone_rows.py` reads each cycle's logged `straddles`: a fill whose cycle logged false gives the note `no frame in flight at the switch` and no wait, stays out of both stderr tables and is counted there as `reported` (§5.3, verbatim in the PR). m3: the fill's in-flight test in `emulated_rows.py` is now strict (`<`), as `phone.py`'s `straddled()`; one character, beyond the brief's "emulated_rows.py unchanged" because the agreement m3 asks for needs it there. m1, m2, m4, m5 closed by fixture lines.
Checked (measured, this container): the review's `demo/` gives the note and no count (`demo.txt`); new test of a non-straddling attempt 2; this fix's 11 mutants, the fix's 20 and the re-review's 10 (adapted where lines moved) all killed; `emulated_rows_test.py` unchanged and green; 320 of 320 emulated runs equal `runs.tsv`. Scratch merge onto the target: line docs within size, comment budget ok, three tests green; the full gate stops at its missing WASM prerequisite, as before.
Fixtures: hand-made rows, the review's demo, GitHub-runner emulated rows (2026-12-22, `lost-0` cells, Wi-Fi lost only); behaviour only, no phone's rows.
Seen, nothing done here: `phone_test.py` (unchanged, identical on the base) fails 2 runs in 15 on a race reading its fake adb's `state.json`; a test harness flake, not on the reader's, server's or network's path. On the emulated fills 38 of 40 C0 runs log `straddles` false (a dying C0 has no last byte), so `phone.py` reruns each, as §5.3 says verbatim; the reader counts them as cycles that never landed, not as reported.
For the owner: the phone-rows reader now drops a fill round in which no frame was actually crossing the moment Wi-Fi went off, and says how many it dropped, instead of quietly timing the next frame as if it had been held up. Next: PHONE-ROWS-READER-FIX-2-REVIEW.
