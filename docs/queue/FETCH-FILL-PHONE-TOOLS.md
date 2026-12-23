state: done
started: 2026-12-23 08:56 UTC
heartbeat: 2026-12-23 12:13 UTC
by: XB6Lb2Bz
outputs: claude/fetch-fill-phone-tools 8d972e6dd, PR 730 (draft)

## Plan
Decides nothing itself: makes the phone's trial of (b) against (a) at its best runnable in one short sitting.
1. Protocol, pre-registered on `frames-over-http3.md` as its own section: arms `built`, `built&change=redial`, `built&change=recycle`, `fetch-fill`, 8 rounds in a balanced order, Wi-Fi off at 8 s and on at 20 s; the page's frames' arrivals give each try's longest silence across each switch; (b) refuted as the page words it, against the best (a) arm of the sitting; predictions from theory; checks, voids, fixtures, minutes and mobile data (derived).
2. Driver: the simplest that reuses what ran on the emulator: `handover.py run` (its arms already take `built&change=...`) given an explicit order; one reading `handover.py trial` (silences, the best (a) arm, the verdict), tested and mutated; a server script (series, GET root, ports) and a phone script (checks, flags, clocks, the run), both run unchanged by the dry run.
3. Dry run on the Android emulator in a new workflow on this branch, both switches (Wi-Fi lost, Wi-Fi back), all four arms; rows committed; behaviour only, no time quoted as a phone's.
Ruled out: switches.py (its fetch arm is not built; the emulator never ran it with `fetch-fill`); a TCP door with Alt-Svc on the lab build (new server code; named as the owner's alternative to the flag).
Checked by: the workflow green with every arm's rows, `trial` reading them, its tests failing when broken, the gate.

## Resume

2026-12-23 12:13 UTC: a7156ab00: the third dry run's rows and paragraph. Next: line doc check on a scratch merge, PR body, result, ledger.py done
2026-12-23 11:52 UTC: waiting on the third dry run 51314556655 (11:52; tries now wait for cellular to go). Next: its artifact into docs/transport/evidence/frames-over-http3/2026-12-23-phone-dry-3/, one paragraph, then ledger.py done
2026-12-23 11:33 UTC: 8580b279d: the protocol's clause on the wait for cellular. Waiting on the third dry run 51314556655 (11:33). Next: its artifact into docs/transport/evidence/frames-over-http3/2026-12-23-phone-dry-3/, one paragraph, then ledger.py done
2026-12-23 11:14 UTC: waiting on the third dry run 51314556655 (11:14). Next: its artifact into docs/transport/evidence/frames-over-http3/2026-12-23-phone-dry-3/, one paragraph, the protocol's clause on the wait for cellular, then ledger.py done
2026-12-23 10:55 UTC: 226757685: the second dry run's rows and paragraph; --cellular-down-s added. Waiting on the third dry run 51314556655 at 226757685. Next: its artifact into docs/transport/evidence/frames-over-http3/2026-12-23-phone-dry-3/, one paragraph, the protocol's clause on the wait for cellular, then ledger.py done
2026-12-23 10:43 UTC: waiting on the second dry run 51304791373 (running at 10:43). Next: its artifact into docs/transport/evidence/frames-over-http3/2026-12-23-phone-dry-2/ and one paragraph, then ledger.py done
2026-12-23 10:24 UTC: waiting on the second dry run 51304791373 (its cell step running at 10:24). Next: its artifact into docs/transport/evidence/frames-over-http3/2026-12-23-phone-dry-2/ and one paragraph, then ledger.py done
2026-12-23 10:04 UTC: b6f95c3d2: the dry run's paragraph on the page. Waiting on the second dry run 51304791373 at a6fda72ac. Next: its artifact into docs/transport/evidence/frames-over-http3/2026-12-23-phone-dry-2/ and one paragraph, then ledger.py done
2026-12-23 10:04 UTC: a6fda72ac: first dry run's rows committed (51293865938: every try done, fill moved 16/16; its reading showed three tool faults, fixed and tested); second dry run 51304791373 a6fda72ac in_progress at the fixed tools. Next: the page's dry-run paragraph and Read-by wording, then read the second run into 2026-12-23-phone-dry-2/, then ledger.py done
2026-12-23 09:51 UTC: dry run 51293865938: the cell step still running at 09:51. Next: its artifact into docs/transport/evidence/frames-over-http3/2026-12-23-phone-dry/, the dry run's paragraph in §The phone cell, then ledger.py done
2026-12-23 09:32 UTC: dry run 51293865938: the cell step running since about 09:20. Next: its artifact into docs/transport/evidence/frames-over-http3/2026-12-23-phone-dry/, the dry run's paragraph in §The phone cell, then ledger.py done
2026-12-23 09:11 UTC: waiting on dry run 51293865938 (the server step was building at 09:50). Next: its artifact into docs/transport/evidence/frames-over-http3/2026-12-23-phone-dry/ (gh api .../actions/runs/51293865938/artifacts), the dry run's paragraph in §The phone cell, then ledger.py done
2026-12-23 09:09 UTC: 0f3cf04d0: PR 730 (draft, into claude/frames-over-http3-design); line doc 12 285 B on a scratch merge onto release-v0. Waiting on dry run 51293865938. Next: its artifact into docs/transport/evidence/frames-over-http3/2026-12-23-phone-dry/, the dry run's paragraph, then ledger.py done
2026-12-23 09:08 UTC: 631dbd79e: the phone cell pre-registered on frames-over-http3.md. Waiting on dry run 51293865938 (947ec96af). Next: its artifact into docs/transport/evidence/frames-over-http3/2026-12-23-phone-dry/, the dry run's paragraph, the line doc, draft PR into claude/frames-over-http3-design
2026-12-23 09:06 UTC: 947ec96af: the reach check on mobile data added; dry run 51293865938 at 947ec96af (earlier two cancelled, superseded). Next: the protocol section in frames-over-http3.md (docs only), then the run's artifact into docs/transport/evidence/frames-over-http3/2026-12-23-phone-dry/
2026-12-23 09:05 UTC: 4b6e74482: trial reads the wait a switch added; dry run 51293632843 at 4b6e74482 in progress (51293305885 cancelled, at the earlier reading). Next: the protocol section in frames-over-http3.md (docs only, no rerun), then the run's artifact into frames-over-http3/2026-12-23-phone-dry/
2026-12-23 09:04 UTC: 3fb94ef17: scripts and the emulator workflow pushed; dry run 51293305885 in progress. Next: the protocol section in frames-over-http3.md, then read the run (gh api .../actions/runs/51293305885), commit its rows under frames-over-http3/2026-12-23-phone-dry/
2026-12-23 09:01 UTC: 06f1a886c: handover.py --order and trial, tested. Next: fetch_fill_server.sh, fetch_fill_phone.sh, the emulator workflow, then the protocol section in frames-over-http3.md
2026-12-23 08:56 UTC: claimed. Next: the brief.

## Result

Done: PR 730 (draft, claude/fetch-fill-phone-tools 8d972e6dd into claude/frames-over-http3-design). Protocol pre-registered in frames-over-http3.md §The phone cell before any phone run: built, built&change=redial, built&change=recycle, fetch-fill, 8 rounds (Williams), Wi-Fi off 8 s / on 20 s; read by handover.py trial (the wait a switch added, paired with the best (a) arm, §7's noise rule).
Driver: fetch_fill_server.sh (lab build, synthetic 60 x 100 KiB series on both wires), fetch_fill_phone.sh (mobile_data_always_on 0 read back, one QUIC flag, both wires reached on mobile data first, networks watched, phone put back); handover.py --order, --cellular-down-s, trial; tests each mutated.
Derived: at most 85 MB of mobile data, about 1 h; 8 rounds resolve a gain of about 0.5 s or more at the drop, the theory's 0.1-0.5 s may read "not decided".
Dry runs, emulator, behaviour only (rows 2026-12-23-phone-dry*/): every try done 96 of 96, the fill moved 48 of 48; they found three reading faults and drops with cellular up, each fixed before any phone run; the last run named the holder (the emulator's search app), 19 of 32 drops void there.
Fixtures: one ubuntu-24.04 runner, android-36 emulator, Chromium 162 snapshot, self-signed key; no time a phone's.
Not run here: scripts/gate.sh (no wasm-pack in the container); tests, comment budget and line-doc size on a scratch merge onto release-v0 pass.
Owner decisions: (1) the one Chrome flag on the phone for the GET path's origin, or hold to "without flags" (12-08), which needs a TCP door with Alt-Svc on the lab build, not built; (2) 8 rounds as the page says, or about 23 to resolve a 0.3 s gain.
For the owner, in plain words: the phone test that decides whether the new HTTP/3 download path beats our WebTransport reconnect at its best is written and its tools work; it takes about an hour and under 85 MB of mobile data. On the emulator the switch costs almost nothing, so only the phone can answer, and 8 rounds only answer if the gain is about half a second or more.
