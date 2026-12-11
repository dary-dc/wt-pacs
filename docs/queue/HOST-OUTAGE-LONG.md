state: started
started: 2026-12-11 04:36 UTC
heartbeat: 2026-12-11 05:03 UTC
by: JtQvwG3b
outputs: claude/host-outage-long 22f54af48 (276666cdb outage.sh rest_s and its test; 22f54af48 jump.mjs cell O through "asked again"); docs/queue/HOST-OUTAGE-LONG/ (mutants.txt; check.mjs and check.txt, cell O's predicate and silence on synthetic events)
## Resume
2026-12-11 05:03 UTC: **job a withheld**: `results/20261211-0437-hol-a` exit 0, 04:37:54-05:03:02, its three cuts run, but `$RESULTS holds more than 1 MiB` (the 150 s rest collects every visit's 1 s path rows with its cut; *derived*: about 0.35 MB a cut). Job b (the same shape) will most likely be withheld too; nothing cancels a queued job. Pushed lab-host/jobs `481ce4a16`: `20261211-0504-hol-c1` to `-0509-hol-c6`, one cut each (60, 300, 60, 300, 60, 300 s), `rest_s=150 wait_s=900`, `timeout_s` 1 800, at `22f54af48`. Next: when net-check run 48714536213 ends, read it (a's and b's cuts seen from the client alone, R not known: reported apart, not counted); push ask.json run 2 (`minutes` 50) for the c jobs; read c1-c6 and run 2, judge, free HOST-LOCK.
2026-12-11 04:49 UTC: `scripts/gate.sh --quick --no-browser` green on `claude/host-outage-long` `22f54af48` in 536 s (`HOST-OUTAGE-LONG/gate-22f54af48.txt`; skipped: the dependency audit, the frame hasher, the ingest and DICOM steps, the link profile's namespace test, no root; the WASM client built first). Job `-0436-hol-clear` exit 0; `-0437-hol-a` running; net-check run 48714536213 in progress.
2026-12-11 04:36 UTC: HOST-LOCK taken 04:36. Pushed: lab-host/jobs 93526630c (`20261211-0436-hol-clear`, `-0437-hol-a`, `-0438-hol-b`, all at `22f54af48`); claude/net-check 73ba6e3d3 (cell O cherry-picked as b8c8fa74b; ask.json run 1, 45 minutes). Next: wait for results/20261211-0437-hol-a and -0438-hol-b on lab-host/results and the net-check run (`gh api 'repos/dary-dc/wt-pacs/actions/runs?branch=claude/net-check&per_page=3'`), then `lab/net-client/read.sh RUN_ID`, join each cut (outage.jsonl, profile.csv applied/cleared, server.jsonl) to the visit whose t0..t1 holds it, judge by the rule, write the Result, free HOST-LOCK.
2026-12-11 04:36 UTC: tools built and pushed, protocol written below before any row. Next: take HOST-LOCK; cherry-pick 22f54af48 onto claude/net-check; jobs on lab-host/jobs at 22f54af48: -clear (path-stats.sh), -a (outage.sh lengths=60:300:60 rest_s=150 wait_s=600), -b (lengths=300:60:300 rest_s=150 wait_s=600), timeout_s 3600; ask.json {"series": "dbts_b1", "arms": ["ts"], "cell": "O", "minutes": 45, "run": 1}. Then read results/<job>/ on lab-host/results and lab/net-client/read.sh RUN_ID, join, judge, free HOST-LOCK.
2026-12-11 04:36 UTC: claimed (docs/queue-2026-12-09.md, first due row with its needs met: H3-ASK-FILL-RERUN done 04:26; H2-ARM-RUN, earlier in the table, still waits on RANKED-ADOPT-REVIEW's merge and the profiles' install).

## Protocol (written 2026-12-11 04:36 UTC, before any row, by this session)

HOST-OUTAGE's protocol (`docs/queue/HOST-OUTAGE.md` §Protocol, 2026-12-09 10:30 UTC) and its rule, unchanged but for what its
Result and review (`docs/queue/HOST-OUTAGE-REVIEW.md` M1, m1, m2) owed:

* **Deploy**: as found, `621caeaa5` host mode with `stats` (job `20261211-0400-h3ar-back`), the deploy HOST-OUTAGE cut; nothing redeployed.
* **Lengths**: 60 s and 300 s, 3 each, interleaved `60, 300, 60` (job a) then `300, 60, 300` (job b), two jobs so each one's path rows stay under the results' 1 MiB; a `path-stats.sh` job first empties the rows (HOST-OUTAGE's `before` fault, worked around as it did).
* **Rest**: `rest_s=150` after each link return R: rows are read and collected through it, so the hit visit's resume session is in its cut's rows (m2), and only a session opened after it triggers the next cut. *Derived*: the review's n2 puts the re-dial budget at about 53 s and the controller's re-want 1 s after; a resume plus a 7-14 s fill fits in 150 s.
* **Client**: cell O at `22f54af48` on `claude/net-check`: a `failed` event whose reason holds "asked again" no longer ends the visit; any other `failed` does; the visit ends at the fill's end (`fillMs`) or at 600 s. Its longest silence now runs to the visit's end (m1), and each `failed` event's UTC ms is kept.
* **Counting**: as HOST-OUTAGE: frames before the cut, the fill not ended at it, the longest gap covering the cut within 1 s.
* **Readings**: as HOST-OUTAGE, plus: the first `failed` after the cut (time from applied), how many; the resume (a) the first server session opened after R that sends bytes, (b) `gapToUtc`; the fill's end on the runner's clock; `have`/`total` at the end.
* **Theory** (code reading at `621caeaa5`, the review's n2): the downloader's 5 re-dials end about 53 s into the cut with "asked again"; the controller re-wants each lost frame 1 s later and the downloader dials again (`redials` reset). So for 60 s: the link returns about 7 s after the first "asked again", within the second cycle's first dial; for 300 s: about five cycles of "asked again" pass, then a dial in the cycle running at R. The browser's dial throttle may hold a dial up to 90 s (`docs/ARCHITECTURE.md`).
* **Prediction**: every counted visit completes with `have` = `total`, `resume - R` <= 91 s + 2 RTT, and no failure but "asked again".
* **Rule** (HOST-OUTAGE's, unchanged): a length **holds** if each of its 3 counted cuts completes (a `fillMs`, no other error) and `resume - R` <= 91 s + 2 RTT; else it **fails**, the case named. A visit that reaches 600 s without its fill's end fails it.
* **What the reader sees meanwhile**: read from the code at `621caeaa5` (`client/README.md` 122-138, *Not ready · lossless asked again when connected* over the last picture), not observed by this check (no screenshot): said so.
* **Never claimed**: as HOST-OUTAGE's list; and nothing past the host's ~53 Mbit/s path, nor for a cut on the client's uplink.

## Result
