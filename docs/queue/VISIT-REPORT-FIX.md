state: done
started: 2026-12-03 19:06 UTC
heartbeat: 2026-12-03 19:34 UTC
by: 4wvXq2Mq
outputs: claude/visit-report d67b257dc (PR 483, draft, not merged: the owner's word): deploy/nginx/wt-pacs.conf.template and visit-report.conf, deploy/README.md §Visit reports, server/dev-server.py and its test, docs/adr/telemetry-in-production.md §4 §8 and the open table, lab/visit-report/check.mjs, rows check-1203-fix.txt and check-1203-fix-mutants.txt, docs/lines/client.md
## Resume
Done. Nothing running. VISIT-REPORT-FIX-REVIEW is due (a session other than this one and VISIT-REPORT's and VISIT-REPORT-REVIEW's).
To reproduce: apt nginx (1.24), `cargo build --release -p series-server -p pack-series`, then
`PATH=$PATH:/usr/sbin NODE_PATH=$(npm root -g) node lab/visit-report/check.mjs > out` (do not pipe it: nginx's orphan worker keeps the pipe open).
## Result
**B1 closed at the receiver** (read at `90bc545fb`, fixed through `d67b257dc`). The receiver now: a body over **4 KiB** is 413; a POST whose `Origin` is
present and not the page's own host is **403** (`null` included); **2 a minute an address** (burst 5) and **6 a minute for the host** (burst 30); a body is
**kept only if it starts `{"schema":1,` and holds no control byte**, so `escape=json` at most doubles it (`"` and `\` become two bytes; nothing becomes six).
*Measured* (`check-1203-fix.txt`): 33 + 1 checks pass; the widest kept line 8 228 bytes from a 4 096-byte body; control bytes, a non-report: 204, not kept;
a foreign Origin 403; 40 from one address, 1 kept; 120 from 60 addresses, 25 kept; 30 more from new addresses 30 s later, 3 kept. The browser path is unchanged
(the page's `sendBeacon` carries its own Origin; 915-byte line). *Derived*: worst case **about 71 MB a day** (6 x 1440 x 8 228 B), from 8.3 GB; real reports
at that rate about 8 MB. README states it and the operator's cap, a cron line keeping the newest 10 000 lines (at most 83 MB).
Mutants: cap, Origin, keep rule and host rate each fail the check (the rate mutant survived the burst-only check; the timed step was added for it);
`dev-server.py` mirrors the three rules, its test kills three mutants. N1 to N3 answered in the ADR (§4 the image's access log keeps addresses; the
`series.frames` row says several series can be told apart; rotation and the open table corrected in place). Not changed: N4 (the 404 on reports-off hosts).
Fixtures: one cloud container, headless Chromium, SwiftShader, loopback, nginx 1.24 (the image runs 1.29), 24 synthetic grey-16 frames; all from 127.0.0.0/8, so
"many addresses" are loopback addresses, not a real network; no phone. Off and on timings not re-run (the page is unchanged; only the receiver moved).
Gate: every step green up to and including deploy's equivalence; **the decoders' rebuild failed for want of a docker daemon** (the CLI is present, so the gate did
not skip it by name as on the parent's run); the three absence checks after it, run alone, pass. Not a GATE OK: the reviewer or a machine with docker re-runs it.

**For the owner, in plain words.** Before, anyone on the internet could make the demo server write several gigabytes a day into its report file. Now the server
only accepts a report from the viewer's own page (another website's page is turned away), only a small one (4 KB, about four real reports' worth), and only
six a minute for everyone together. It also quietly drops anything that is not shaped like a report or contains hidden control characters, which were the trick
that let one stranger's byte become six on disk. So the most the file can grow, if someone pushed junk all day, is about 71 MB a day; real reports would be about
8 MB at that pace. The instructions now say this and give a one-line scheduled command that keeps only the newest 10 000 reports. Nothing changed for a viewer:
pressing *Send* works as before. Owner decisions: none.
