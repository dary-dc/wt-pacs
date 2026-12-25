state: done
started: 2026-12-25 01:24 UTC
heartbeat: 2026-12-25 01:28 UTC
by: TKUwYrAc
outputs: findings docs/queue/APP-SHELL-TAURI-ARM-REVIEW/findings.md (ledger d7ab10926); reviewed claude/app-shell-tauri-arm 7132991fe, PR 847

## Plan
Reviewed: APP-SHELL-TAURI-ARM at `claude/app-shell-tauri-arm` `7132991fe` (PR 847); the later commits on that branch belong to APP-SHELL-TAURI-LOCALHOST-STALL and are not read as this row's work.
1. Best effort: each failing or weaker Tauri cell (Android on Tauri's protocol; the localhost arm's 2 of 18 stalls on 133; anything set up differently from `lab/viewer-shell`) read against Tauri 2's docs and wry's / tauri-plugin-localhost's source at their pinned versions (Cargo.lock): is there a documented or source-visible way round that the arm did not take?
2. Emulator time: every number on `viewer-in-tauri.md`, `design.md`'s line, the line doc and the Result read for a time quoted as a phone's.
3. Measurement rules (§Reviews): protocol commit before the counted run's, rows as the page says, counts recomputed from the jsonl with verdict.py, claim inside fixtures; app-code line count recomputed.
4. Code: nothing outside the brief changed (serve.sh, macos_build.py read); the simpler form looked for.
Outcome: no blocker, "ready to merge: branch, commit" though the row says not merged; or blockers with a fix row and its review appended to the queue file.
Nothing is run on a device; the checks are reading and recomputation.

## Resume

2026-12-25 01:27 UTC: 2026-12-25 01:27 UTC: findings pushed (docs/queue/APP-SHELL-TAURI-ARM-REVIEW/findings.md): no blocker, m1-m4; next: ledger.py done
2026-12-25 01:24 UTC: claimed. Next: the brief.

## Result

Blind review of APP-SHELL-TAURI-ARM at claude/app-shell-tauri-arm 7132991fe (draft PR 847). No blocker. Ready to merge: claude/app-shell-tauri-arm, 7132991fe (the row is marked not merged). The later commits on that branch belong to APP-SHELL-TAURI-LOCALHOST-STALL. Findings: docs/queue/APP-SHELL-TAURI-ARM-REVIEW/findings.md.
Best effort: iOS on Tauri's scheme matches the plain shell cell for cell. Android on Tauri's scheme is not the best arm (the row's amendment). The source at the pins shows one way round on the best arm: tauri-plugin-localhost 2.4.0 answers every request from one thread. The row named this as derived and appended its fix row with a review before it ended, as its own outcome rule asks. The allowlist hook was checked in wry 0.58.2's source: it runs before the first load_url.
Emulator time: none is quoted as a phone's (page, design.md, line doc, README, plain words).
Recomputed: verdict.py on all three rows files gives the page's table. The protocol (05f506879) and the naming of the counted runs (87c12fb83) came before the rows. The two stalls are at the rows' lines 6 and 11. The workflow follows the CI rule. Merged onto claude/release-v0 in a scratch tree: line docs within size, comment budget ok. The full gate was not run here, and CI has no run on 7132991fe.
Minors: m1, 2 of 18 against 0 of 9 cannot separate the shells on counts alone (p 0.44, derived), so Android's "plain shell leads" is provisional until the stall row runs. m2, §Count includes the driver's three lines (about half still holds). m3, serve.sh now drops a missing ws-session.js without a word. m4, the scheme arm's cause is still untraced.
No output branch of this row, so no line doc was changed. native.md's "its blind review next" is for the branch's next writer.
In plain words: the Tauri test was built fairly. On iPhone simulators it behaves exactly like the plain app. On the Android emulator the one weakness found, Tauri's small web server answering one request at a time, is already being tested in a follow-up. Until that runs, "the plain Android app is slightly ahead" is a provisional call: two stalls in 18 loads against none in 9 is too few to tell apart by count alone. No emulator time is presented as a phone's.
Owner's decision: none new. quic.md §5 item 1 still decides most of the choice.
