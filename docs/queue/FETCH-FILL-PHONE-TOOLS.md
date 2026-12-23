state: started
started: 2026-12-23 08:56 UTC
heartbeat: 2026-12-23 12:13 UTC
by: XB6Lb2Bz
outputs: claude/fetch-fill-phone-tools a7156ab00, PR 730 (draft)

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
