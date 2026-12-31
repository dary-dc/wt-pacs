state: done
started: 2026-12-31 02:29 UTC
heartbeat: 2026-12-31 02:38 UTC
by: HssZL9vz
outputs: claude/work-ledger 759aa95488+, docs/queue/LIST-ON-A-LOSSY-UPLINK-REVIEW/findings.md; no PR

## Plan

Blind review (queue-measure-2026-12-22 §Reviews) of `docs/queue/LIST-ON-A-LOSSY-UPLINK/page.md` against its brief.
Decided: holds, or fix rows (each with its review) appended to `docs/queue-list-2026-12-30.md`.
Checks, simplest first: (1) every RFC 9000/9002, WebTransport and Chromium quote verbatim at its source; (2) quinn/quiche
constants read at the cited versions; (3) `held.py` rerun over the cited rows, the numbers recomputed; (4) the round-trip
and PTO arithmetic redone by hand for 0.1/1/3 % at 20-200 ms, single and bursts; (5) each of the brief's ways covered,
the wait left, wire, state and lines, WebSocket; the ADR's reason for removing `generation` read; (6) theory and derived
labelled, fixtures and limits named, plain prose for the owner. A finding that changes the verdict is a blocker (fix row);
wording only is a minor.

## Resume

2026-12-31 02:36 UTC: checks done (quotes verbatim, held.py reproduced, quiche/quinn/wtransport read); B1 found (flick slower than today vs spec §9, c725 omitted from verdict), m1-m4; next: findings.md, fix rows, line doc, done
2026-12-31 02:31 UTC: plan pushed; page read; next: held.py rerun, quotes at sources (RFCs, quiche, quinn, wtransport, spec), arithmetic
2026-12-31 02:29 UTC: claimed. Next: the brief.

## Result

Does not hold as written: one blocker, four minors; LIST-ON-A-LOSSY-UPLINK-FIX and its review appended to `docs/queue-list-2026-12-30.md`. Findings: `docs/queue/LIST-ON-A-LOSSY-UPLINK-REVIEW/findings.md`.
Holds (checked): every quote verbatim (RFC 9000, 9002, 9221, the WebTransport CR of 30 July 2026, the ADR, WIRE, glossary); quiche `55ace91a9`, quinn-proto 0.11.19 constants; `held.py` rerun at seed 20261231 over the fixed-tip rows at `b2dc42c546` equals the pushed outputs line for line; the arithmetic of §1 to §3. wtransport 0.7.2 reads each uni stream's header in its own task, so the stream-per-list way's premise holds in the server's crate.
B1: the Answer and the owner's text say "the same wait as today", but the page's own table has a flick's last list held 4 to 12 times as often as today's asks at 1 % (r40 7.9 against 1.0 %, r150 12.1 against 1.0 %, c725 18.2 against 4.1 %), and on c725 the hold reaches the reader whole: 99 against 13 ms a flick on average (derived). The verdict leaves c725 out and does not weigh spec §9 ("no gesture on any link is slower than today"), which the stream per list (1 % on every link) would meet.
Minors: m1 Chromium decimates ACKs after 100 packets (every 10, quiche default), so detection is about srtt + 16 ms, not + 3 (rerun: FLICK r40 8.3 %, 72 ms; verdict unmoved); m2 Chromium's IDL at `d2c5c62b4e` has no `waitUntilAvailable` (a TODO), so stream creation can reject; m3 the 9/8 claim of LIST-MESSAGES-UNDER-OVERLOAD left uncorrected in place; m4 the error bars omit the 4 to 6 visits a cell, the opening PTOs are upper ends.
Fixtures and limits: theory and a replay of kept send times (one fixture dbts_b1 and SMALL, three emulated links under cubic-restart, 4 to 6 visits a gesture cell); no loss on an uplink measured.
For the owner: the page's facts hold, but its "same as today" is not; a lossy uplink makes flicks end late several times as often as today, which your adoption rule forbids unless you accept it; the fix row puts that choice to you, or proposes a lane per list.
