state: done
started: 2026-12-24 20:27 UTC
heartbeat: 2026-12-24 21:50 UTC
by: GDBfhEJW
outputs: claude/exact-own-file 5ada02cb4, PR 833 (draft, into claude/one-downloader-trial); fix row EXACT-OWN-FILE-DIAL-FIX

## Resume

2026-12-24 21:40 UTC: gate rerunning on 5ada02cb4 (a telemetry-feature test fixed); past the server tests. Then PR, fix rows, done.
2026-12-24 21:20 UTC: gate: fails on 3 links broken at a7a7cad43 already (docs/av1/queue.md:180, docs/cloud-queue.md:9,230); the rest running with those three unlinked in the work tree only (not committed). Then PR, fix rows push, done.
2026-12-24 21:12 UTC: gate running on 49b137e2b (after building the WASM client and fetching the decoder vendor and xxh3, the gate's prerequisites); line doc trimmed. Fix row EXACT-OWN-FILE-DIAL-FIX and its review drafted in the ledger tree, not yet pushed. Next: gate result, PR, push the fix rows, done.
2026-12-24 21:08 UTC: result pushed ca2ff97ff (EF ties E; first picture +0.1 s on LOSS from the dial waiting for the pair). Next: the gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/EXACT-OWN-FILE-BUILD/gate.log), the line-doc size step on the merged tree, the PR into claude/one-downloader-trial, the fix row and its review, done.
2026-12-24 21:01 UTC: LOSS rounds 12-47 running (FORMS=LOSS bash /tmp/claude-0/s/count.sh 12 36); rows pushed as they land.
2026-12-24 20:51 UTC: 12 rounds pushed (lab/one-bundle/rows/files-1224.jsonl): CLEAN decided at 12 (EF ties E); LOSS running to 48: FORMS=LOSS bash /tmp/claude-0/s/count.sh 12 36. Then the rule, the result section, the line doc, the gate, the PR.
2026-12-24 20:40 UTC: pre-registration pushed d94d25f07 (20:40:44 UTC). Counting: TREE=/tmp/claude-0/run (branch 4ae66eb74 + log.patch), E's server /tmp/claude-0/base (a7a7cad43 + log.patch); rows to lab/one-bundle/rows/files-1224.jsonl; ARMS=REL,E,EF CELLS=nearby:X FORMS=LOSS,CLEAN RUNS=12 then extend per form to 48. Then ARM=EF REF=E FIRST=E rule.py, the result section, the line doc, gate, PR.
2026-12-24 20:35 UTC: server pushed 0b69f0228 on claude/exact-own-file (?exact= under --root, exact reader, --exact-from removed, tests mutated). Data fetched, tools built, base server built at /tmp/claude-0/base (a7a7cad43 + log.patch). Next: scripts/demo-series.sh demo-series dbts_b1, the client's ?exact=, then the pre-registration.
2026-12-24 20:29 UTC: 2026-12-24 20:40 UTC: claimed; branch claude/exact-own-file from claude/one-downloader-trial a7a7cad43 (local, not pushed yet). Setting up data (lab/av1/fetch_data.sh dbts_b1, ingest/tools.sh) and the base server build for the one-bundle arm. Next: server (?exact=, the pipeline's exact reader, N from the view's store, --exact-from removed), client (?exact= on the dial), tests mutated, then the pre-registration and the run.
2026-12-24 20:27 UTC: claimed. Next: the brief.

## Result

Built on `claude/exact-own-file` (from `a7a7cad43`), draft PR #833 into `claude/one-downloader-trial`, not merged. Under `--root` the view's session names the exact series' file with `?exact=/<Study>/<Series>`. An entry `≥ N` is read from that file at `i − N` through a reader of its own, and N is the view's frame count, so `--exact-from` is removed. A missing file serves the view and refuses asks `≥ N`. Server net +28 lines (+57 −29); client +6 −1, under `oneDownloader` only. Each new test was mutated and failed.
Measured (pre-registered `d94d25f07`; `lab/one-bundle/rows/files-1224.jsonl`; 180 visits, 0 errors, 2 void): EF (two files) against E (one bundle), the round-paired median Δ in ms.
CLEAN: press +1 [−2, +8], first picture −4 [−16, +22]; EF ties E.
LOSS, named not decided before the count: press −5 [−55, +43], first picture −5 [−11, +5], bytes the same; within every margin.
Found: the page's dial now waits for the pair's fetches, so E's and EF's first picture on LOSS is +0.10 s behind REL. Fix row EXACT-OWN-FILE-DIAL-FIX and its review appended.
Gate: it fails at check_links on three links already broken at `a7a7cad43`. The rest of the gate is OK with those links unlinked in the work tree only; both logs are in the status folder.
Fixtures: `dbts_b1` and `dbts_b1-q8-g8`, coded here; one 4-vCPU container, headless Chromium, the link relay. These are container times between interleaved arms, never a reader's wait; no phone.
For the owner: as you asked, the lossless frames now stay in their own file and the single downloader names that file when it connects. Measured, it is as fast as the one-file build and sends the same bytes, for about 28 more server lines. One delay to the first picture (about 0.1 s on the lossy link) was found and is queued to fix.
