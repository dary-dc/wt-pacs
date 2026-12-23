state: done
started: 2026-12-23 10:02 UTC
heartbeat: 2026-12-23 10:12 UTC
by: ckXGz69M
outputs: docs/queue/APP-TRIAL-NO-SOCKET-REVIEW/findings.md on claude/work-ledger; reviewed claude/app-trial-no-socket ce32f9143, PR 735; not merged; APP-TRIAL-NO-SOCKET-FIX(+REVIEW) appended

## Plan

Blind review (wrote none of APP-TRIAL-NO-SOCKET or VIEWER-IN-APP-SHELL) of `claude/app-trial-no-socket` ce32f9143 (PR 735) against its brief and §Reviews, simplest checks first:
1. Protocol page pushed (80ffabd29) before the first counted run (12065d4d1 names run 51294237620); the run's head is that commit (gh api).
2. Rows are what the page says; pass counts, the 8 of 9 switches and the 20 of 20 HTTP/3 moves recomputed from the committed rows.
3. Claims inside the fixtures (simulators, one emulator, WebViews 133/162; behaviour only, no phone time; copies labelled derived).
4. Code: contract clauses over each link rerun (client contract), the carrier's mutants redone, nothing outside the brief changed (product files touched: downloader.js, view.js, head.js, viewer.js), the simpler form looked for.
5. Merged tree in a scratch tree onto claude/viewer-in-app-shell: comment budget, line-doc size, gate --quick where it runs.
Findings to docs/queue/APP-TRIAL-NO-SOCKET-REVIEW/findings.md; ends "ready to merge: branch, commit" or fix rows appended. Not merged.

## Resume

2026-12-23 10:06 UTC: contract 73/73 rerun on the three links; table, change miss and H3 moves recomputed; longest silence not recomputed. Next: mutants, scratch merge, findings.md
2026-12-23 10:06 UTC: 2026-12-23 10:40 UTC: read protocol (80ffabd29 before counted run 51294237620 at 12065d4d1, checked by gh api), table recomputed by verdict.py and by hand (match), change miss 0.606 s confirmed, H3 moved 20/20 each confirmed; longest-silence 1.50-2.11 s NOT recomputed (rows give 1.00-2.11); contract 73/73 on the three links rerun in scratch tree /tmp/claude-0/s/t (wasm stubbed). Next: mutants, scratch merge onto claude/viewer-in-app-shell (budget, line-doc size), findings.md
2026-12-23 10:02 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/app-trial-no-socket` ce32f9143 (draft PR 735, into `claude/viewer-in-app-shell`): **not ready to merge**, findings in `docs/queue/APP-TRIAL-NO-SOCKET-REVIEW/findings.md`.
Holding: protocol 80ffabd29 pushed before counted run 51294237620 (head 12065d4d1, push, attempt 1); the table recomputes cell for cell (verdict.py and by hand); the change miss at 0.606 s after the dial confirmed; HTTP/3 `moved` 20 of 20 on WebViews 133 and 162; the contract 73 of 73 on each link rerun (scratch tree, WASM client stubbed); 5 of 7 mutants of the carrier killed.
B1: the merge onto `claude/viewer-in-app-shell` turns the personal-path gate step red (a committed runner log with /home/runner paths) and adds an unresolved path (`lab_get.rs` named beside a branch).
M1: "longest gap 1.50–2.11 s" is not in the rows; their `longest_silence_ms` gives 1.00–2.11 s.
M2: the claimed mutants are not recorded; two survive: a scheme record header split across body chunks (untested) and the scheme's `/close` (redundant with the abort, or untested).
Minor: "moved" does not tell WebView's own migration from an unbound socket re-routed (theory); the scheme's per-message fetches have no bound order (theory); a cancelled setup run quoted without saying so.
Fixtures: the run's rows (iOS 18.6/26.2 simulators, one Android 16 emulator, dbts_a1); nothing rerun on a simulator or emulator here; the whole gate not run (no wasm-pack).
Appended: APP-TRIAL-NO-SOCKET-FIX and APP-TRIAL-NO-SOCKET-FIX-REVIEW.
In plain words: the trial's results hold up. The viewer really did work inside both test apps over the no-socket links, and the counts match the raw data. The branch can't merge yet: one committed log contains machine paths that the repository's checks reject, one timing figure in the write-up doesn't match the data, and two small parts of the new code have no test that would catch them breaking. All are quick fixes, now queued.
