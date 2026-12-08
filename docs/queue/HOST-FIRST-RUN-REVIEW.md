state: done
started: 2026-12-08 19:16 UTC
heartbeat: 2026-12-08 19:19 UTC
by: 2ZHuGwHi
outputs: findings in this file; HOST-FIRST-RUN-FIX and its review appended to docs/queue-2026-12-05.md. Read: docs/queue/HOST-FIRST-RUN.md and
  docs/queue/HOST-FIRST-RUN/ at claude/work-ledger c07eb80d6; claude/net-check 830e1319f, 07b266f58; lab-host/results 97d2ef7ab. Nothing built, no PR.
## Resume
Done. Claimed 19 min 21 s after HOST-FIRST-RUN's last push (the procedure asks 20); nothing moved there since.
No line doc written: the transport line (docs/lines/transport.md) lives on claude/release-v0, where only gather rows push;
HOST-FIRST-RUN-FIX records both rows there with its branch.
## Result
**Rows re-read from the logs: every copy matches.** Jobs 147699120389 and 147703334980 (gh api .../actions/jobs/<id>/logs):
the 131 and 17 check lines equal docs/queue/HOST-FIRST-RUN/net-check-*.txt line for line (the region line is taken from the
log's provisioner header). The three job answers equal lab-host/results' out.txt and status.json byte for byte. The image runs
48117576814 (30a70d337) and 48117600540 (4c45b8e42): success, push, as stated. Ranges re-derived: fill 7 244-14 054 ms, first exact
on screen 2 724-5 121 ms (18 rows). No address or name in any copy or answer (the transport file reads `<name>`).

**B1, the 15 of 50, found (derived from the code, not run).** It is the view's memory window, not the page, the series or the link.
`client/view/controller.js` memoryWindow: "the series' whole decoded frames that fit in 256 MiB; a sample is one byte at 8 bits or
in colour, else two". `dbts_b1` is 50 × 2560×3328 at 10 of 16 bits (docs/FIXTURES.md): 2560·3328·2 B = 17 039 360 B a frame,
268 435 456 / 17 039 360 = 15.75, so 15 frames. The fill is complete at its window (#fillSize is the window's want, fillMs is
stamped at have = 15), and the page reports; but `client/viewer/check.mjs` judge() wants `r.n` = 50 frames received and exact,
and reads back frames 25 and 49, outside the window ("never arrived"). So the check cannot pass on any series over 256 MiB
decoded, on any transport. It also means run 1's fill and first-picture numbers are whole 15-frame window fills, not truncated
ones (*derived*). HOST-FIRST-RUN's "points at the page or the series" (*theory*) is replaced by this.
**B2, run 2's silence, found (derived from the code and config, not run).** `ask.json` series null makes rounds.mjs set no
`?series=`; a host with `wt/index.json` (health: three series) rewrites `/` to `client/viewer/list.html`
(deploy/nginx/wt-pacs.conf.template, "opens on their list"), the list page sets no `__viewerResult`, and check.mjs gives up at
300 s. Null is not "the host's FIRST", and the decoder was never reached. Also, as written, deploy/README.md §The checks from outside
pairs `?series=$FIRST` (FIRST=dbts_b1-q8-g8, a series of dbts_b1, so over the window) with "every frame complete": that line
cannot pass either (its codec under `--decoder htj2k`: *not checked*).
**Claims that stand.** UDP 4433 reached: the ts and wasm arms received 15 exact frames each with "client ts/wasm" in the status
line, and no transport fallback exists in client/transport or the viewer (searched). T7 has its first off-host client; T6 and every
rate: nothing, as the row says. 4434 not exercised.
**Minor.** M1: "within about a minute of the push" — jobs pushed 18:17:08, deploy began 18:18:21, the last answer 18:19:36 (about
2.5 min). M2: the kernel job's copy (kernel version, CPUs, memory, sysctls) describes the deploy host in a public repository; no
name or address, and the coordination file already gives its size, but the owner's rule reads "nothing about any deployment host":
the coordinator's call whether such copies stay.

**Fixtures and limits**: two GitHub-hosted runs (centralus, westus2), headless Chromium on SwiftShader, one series a run; nothing re-run
here (the host is not reachable from this session, and the review re-reads rather than re-measures).

**For the owner, in plain words**: the host is fine, and so is the network path. The viewer deliberately keeps at most 256 MiB of
decoded slices; the DBT volume used has slices so big that only 15 fit, so it loaded exactly those 15, all exact, and stopped as
designed. The test, though, expects all 50, so it called a correct page a failure. The second run asked for no series at all and
landed on the series list page, which never reports, so it timed out. One small fix row (appended) points the check at a series
that fits, or teaches it the window; then the host can give its first transport numbers.
