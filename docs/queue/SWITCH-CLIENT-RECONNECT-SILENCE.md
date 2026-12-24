state: done
started: 2026-12-24 10:37 UTC
heartbeat: 2026-12-24 11:47 UTC
by: LpPLNPq8
outputs: claude/native-shared-switch-parts, 9926a3b53, PR 788

## Resume

2026-12-24 11:40 UTC: all work pushed; waiting on CI gate run 51574417642 (claude/release-reconnect-silence, 9926a3b53); result drafted in scratch; then ledger.py done --state done.
2026-12-24 11:23 UTC: PORT-RACE rows appended (7b232b75d), gate log 9a39c5ff4 (quick, lab+native green; full stops at WASM prereq), PR 788 body updated. CI gate run 51574417642 on claude/release-reconnect-silence at 9926a3b53 in progress. Next: read it, write the result, ledger.py done.
2026-12-24 11:17 UTC: §7.4 and line doc pushed; mutants on ledger e2ea0dd0e. Next: append SWITCH-CLIENT-PORT-RACE + review to docs/queue-measure-2026-12-22.md, gate on the branch, scratch merge onto PR 788's base for the line-doc size, PR 788 body, done.
2026-12-24 11:15 UTC: triple-runs.tsv pushed: before 12 of 54 failed, each with 301-352 ms since the last media row at its silence, 13 over 300 ms; after 0 of 54, 7 over 300 ms. New: a_dark_path_changes_once_per_silence failed UnknownIssuer/handshake timeout (free-port race in serve(), derived): fix row to append. Next: mut.py twice/up/none 3 runs each on a clean scratch tree, §7.4, line doc, PR 788.
2026-12-24 11:05 UTC: triple-runs.tsv rounds 1-9 pushed: before failed 5 of 27, each with 303-352 ms since the last media row at its silence (a real read gap); after 0 of 27 with gaps to 344 ms. m1 pushed ca3a8a838. Running rounds 10-18 (bg); next: mut.py twice/up against the fixed test 3 runs each, §7.4, line doc, PR 788 body.
2026-12-24 10:55 UTC: gaps-runs.tsv (ledger 28c6310c3): two suites at once 18 rounds, 0 reconnect failures either arm, longest wait 28-285 ms before, 7-285 ms after: no failure to read the cause from. Running three suites at once, 18 rounds, bins rebuilt with RQUIET: runs.py <scratch>/bin triple-runs.tsv 1 3. Next: §7.4, m1 done on branch (unpushed), line doc, PR 788.
2026-12-24 10:41 UTC: fix bf295642b pushed (reconnect test at redial::SILENCE); before = b0aea33ac, after = bf295642b, both + both gap.py, bins in scratch; running runs.py 18 rounds -> docs/queue/SWITCH-CLIENT-RECONNECT-SILENCE/gaps-runs.tsv; resume with runs.py BIN OUT <next round>
2026-12-24 10:38 UTC: claimed 10:40; next: build before (b0aea33ac + gap patch for the reconnect test) and after (--silence-ms 3000 in the reconnect test) test binaries in scratch work trees, run the review's runs.py gaps mode 18 rounds, raw rows to docs/queue/SWITCH-CLIENT-RECONNECT-SILENCE/
2026-12-24 10:37 UTC: claimed. Next: the brief.

## Result

Done. Cause: the fixture (*measured*). `the_native_reconnect_is_answered_what_it_owed` dials the server straight but ran
under the lab's 300 ms silence; on a loaded container the client's reads paused past it and the rule rightly counted a
silence. Three suites of one arm at once, 18 rounds interleaved (seed 20261226, one 4-CPU cloud container, debug,
loopback): before `b0aea33ac` 12 of 54 failed, each with 301–352 ms without a media row before its silence, longest wait
23–395 ms (13 over 300 ms); after `bf295642b` (the test at `native_client::redial::SILENCE`, 3 s) 0 of 54, 19–383 ms (7
over). Two suites at once did not reach the load here: 0 of 36 each arm, waits to 285 ms. Mutants: a forced change
dialling twice fails it 3 of 3; a new session not restarting the silence now passes it (the silence test still fails it
3 of 3). `shared-switch-parts.md` §7.4; m1 fixed (`ca3a8a838`), m2 corrected in place on the ledger. Found: the tests'
server takes a port a probe freed, `a_dark_path_changes_once_per_silence` met another server's certificate once
(*derived*): SWITCH-CLIENT-PORT-RACE and its review appended. `cargo test -p switch-client` stays out of the gate until
that and the slow-link drops are fixed. Gate `--quick --no-browser --parts lab,native` green; CI gate run 51574417642 green (`claude/release-reconnect-silence`, `9926a3b53`).
Raw rows: `docs/queue/SWITCH-CLIENT-RECONNECT-SILENCE/`.
For the owner: a lab test of the native client sometimes opened one connection too many when the computer was busy. The
test used a 300 ms patience the product does not have; given the product's 3 s it stopped failing. No product change; no decision asked.
