state: done
started: 2026-12-24 11:51 UTC
heartbeat: 2026-12-24 12:12 UTC
by: PGXx48De
outputs: claude/native-shared-switch-parts, a8119b19f, PR 788

## Resume

2026-12-24 12:11 UTC: 2026-12-24 12:52 UTC: rows appended (5e8b9f724), §7.4 + line doc pushed 8847004b4. Next: gate --quick --brief --log, scratch merge onto claude/native-nearby-depth for line-doc size, PR 788 body, done.
2026-12-24 12:10 UTC: 2026-12-24 12:40 UTC: show-runs.tsv (54 suites, 1242 servers, 0 bind failures, port 37673 probed by two suites in round 4) and forced.txt (server taken: UnknownIssuer 3/3; socket taken: handshake timed out 3/3; none: ok 3/3) pushed. Next: append server fix row + review (run_server binds before it serves, address read back), §7.4 corrected in place, line doc, PR 788 body, done.
2026-12-24 11:56 UTC: 2026-12-24 12:12 UTC: show.py + show-ports.patch pushed; 18 rounds x 3 suites of the patched binary running into docs/queue/SWITCH-CLIENT-PORT-RACE/show-runs.tsv. Next: forced collision, then the server fix row + review appended, §7.4 note, PR 788 body, done.
2026-12-24 11:51 UTC: 2026-12-24 12:00 UTC: claimed; series_server neither returns its bound address nor takes a socket (run_server -> Result<()>, build_endpoint binds itself), so options 1-2 need the server: showing the race (port log per serve, 3 suites at once) next, then the server fix row.
2026-12-24 11:51 UTC: claimed. Next: the brief.

## Result

Done: the race shown, the fix is the server's. *Measured*, one cloud container (4 CPUs, debug build, loopback), at `9926a3b53`
with `docs/queue/SWITCH-CLIENT-PORT-RACE/force-taken.patch`: the probed port taken before the server binds it fails
`a_dark_path_changes_once_per_silence` with `UnknownIssuer` 3 of 3 (another server) and "timed out" in the handshake 3 of 3
(a plain socket), the two messages the earlier rows saw; untaken, 0 of 3 failed (`forced.txt`). Not caught naturally:
54 suites, three at once, 18 rounds, 1 242 servers, no bind failed; port 37673 was probed by two suites in round 4, both
passed (`show-runs.tsv`). `series_server::run_server` binds inside and returns only when it stops, and takes no socket,
so neither the brief's first nor second form is possible in the lab: appended SERVER-BOUND-ADDRESS (the server bound
before it serves, its address read back, both in-process probes removed) and its review. Not done, so not applicable:
the brief's before/after rounds and mutation; no code changed. Also appended SWITCH-CLIENT-SLOW-LINK-LOADED and its
review: `a_frame_slower_than_the_silence_is_no_change` failed 4 of 54 here (§7.2's cause, "not located").
§7.4 corrected in place (`8847004b4`), line doc trimmed to 12 279 bytes on a merge onto PR 788's base (`a8119b19f`);
local gate stops at its WASM prerequisite, CI's gate green on `9926a3b53`, and only two docs have changed since. PR 788's body updated.
For the owner: two of the lab's own tests occasionally picked a network port another test was also about to use, so a test
reached the wrong server. That is now shown on purpose. The fix belongs in the server (let a caller ask for any free port and read back which
one it got), so it has its own row. No decision is asked of you.
