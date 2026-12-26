state: done
started: 2026-12-26 10:41 UTC
heartbeat: 2026-12-26 10:44 UTC
by: e8dng3u6
outputs: docs/queue/RUST-CLIENT-UNDER-CUBIC-REVIEW/findings.md; reviewed claude/rust-client-under-cubic fc11fee61, PR 982

## Plan

Decided: a blind review of `claude/rust-client-under-cubic` fc11fee61 (PR 982) against its brief and §Reviews; no merge.
1. Pre-registration: 0a0e873df's page and predictions C1-C5 predate run 51931368091 (commit time vs the run's start, `gh api`); results not edited into predictions after.
2. Controllers: each visit's server banner in `visits.tar.gz` names the arm the seeded order says.
3. Numbers: recompute medians, visits in steps, lost, bytes per byte needed, fill from the committed rows; compare with the page cell by cell.
4. Scope: claims inside one emulator, loopback, 256 KiB; no default (PR 959) and no sitting changed; only android.sh, README, workflow, docs touched.
5. Losing arm checked for its build; the simpler form looked for.
Ends "ready to merge: branch, commit" or fix rows plus their reviews appended to the queue file.

## Resume

2026-12-26 10:43 UTC: Checked: page at 0a0e873df pushed 09:57:39 before run 51931368091 (09:57:43), predictions unchanged since; orders and banners match in all 30 visits; losses.py over visits.tar.gz reproduces cc-losses.jsonl and verdict byte for byte; table recomputed. Next: scope, design line, gate, findings, done
2026-12-26 10:41 UTC: claimed. Next: the brief.

## Result

No blocker: ready to merge: claude/rust-client-under-cubic, fc11fee61 (draft PR 982, into `claude/rust-client-drain`); not merged.
Pre-registration holds: page, C1-C5 and the rule in 0a0e873df (09:57:39 UTC), run 51931368091 created from that push at 09:57:43;
nothing pre-registered edited afterwards. The committed rows are byte-identical to the run's artifact; all 30 visits' server
banners name the drawn controller, orders recompute from the seed and ran interleaved. `losses.py` reproduces the committed rows
and verdict byte for byte; every table cell, by-round wait and C1-C5 recomputed independently from the rows: all match, 600 asks, 0 failed.
No server file, default or sitting changed; claims stay on one emulator, loopback, 256 KiB socket.
Merged in a scratch tree onto `claude/rust-client-drain`: no conflict, comment budget ok, links as the base (6 old), lab tests OK,
line docs within limit; `gate.sh --quick` stops at its prerequisites here (no WASM build), CI's gate did not run.
Minors m1-m3 (none blocks): `losses.py OUT/congestion` fails when ROUNDS=0 (parent path file holds an error); the verdict
JSON's `wait_ms_median` is pooled, not the page's median of visit medians; `docs/lines/native.md` 16 bytes under its limit:
`docs/queue/RUST-CLIENT-UNDER-CUBIC-REVIEW/findings.md`. Line doc not touched (m3); no fix row: no reader, server or network cost.
In plain words: the measurement was set up honestly before it ran, the numbers come out the same when redone from the raw
data, and its conclusion (the proposed default also fixes the late lone frame on this emulator) stands; it can be merged.
