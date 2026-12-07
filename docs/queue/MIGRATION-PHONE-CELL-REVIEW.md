state: done
started: 2026-12-07 03:21 UTC
heartbeat: 2026-12-07 03:43 UTC
by: cKiXSfER
outputs: this file (findings); docs/queue/MIGRATION-PHONE-CELL-REVIEW/ (the rebind-then-cut dry run's rows.jsonl, path.jsonl, summary.jsonl); docs/queue-2026-11-30.md: MIGRATION-PHONE-CELL-FIX and -FIX-REVIEW appended (rows and briefs), PHONE-ROUND-PREP's needs wait on the re-review. Read: claude/migration-official 8145ec5c0. No merge, no PR, no product change.
## Resume
Done 2026-12-07 03:43 UTC. Nothing to resume. Next: MIGRATION-PHONE-CELL-FIX (another session), then its review.
## Findings
Reviewed `claude/migration-official` 4d7fa2e84..8145ec5c0 whole (14 files): connection-migration.md §5, handover.py, handover_test.py,
handover_dry.sh, handover_dry.mjs, page.js (`pace=`, `patient`), path.rs (`remote`, `unix_ms`), the dry rows, the README, design.md's
line and the codecs line, against the brief and their sources (downloader.js at the same tip, ARCHITECTURE.md §Session survival,
server.rs). Checked and right: the server accepts migration (`server/src/transport/server.rs` line 262, `quic.migration(true)`), so a
`moved` round is possible; `connection.remote_address()` is the current path's address; ARCHITECTURE's 6.55 s (line 1648) and 3 016 ms
(lines 1672, 1771); `handover.py summary` on the committed dry rows reproduces §5's table exactly (6 `moved`, 44-47 ms; 6 `died`,
re-dial 6 445-6 454 ms); the theory section's labels; a session counted in the round that opened it.

**B1 (blocker): one verdict a round over two switches; a move followed by a death on the return reads `died`, the theory's
answer.** `verdict()`: `outcome = "died" if redials else "moved" if moved else "kept"`, `redials = len(res["resumedAt"])` over the
whole round, and `after` holds every ask from 2 s before the first switch to the end, so the wait spans both. §5's own theory says the
return to Wi-Fi may kill the re-dialled (or moved) session ("whether it dies a second time then is not predicted here"). Shown with the
row's own fixtures (switches at 3 600 to mobile and 6 000 to Wi-Fi, session 7 at two addresses before 6 000, a re-dial at 6 500 and a
new session 8):
`{'outcome': 'died', 'sessions': 2, 'moved_sessions': [7], 'redials': 1, 'longest_wait_ms': 8000}`
and **measured** on the row's own dry run (`handover_dry.sh` with one round's events `rebind,cut` at 3 and 6 s, 2 rounds an arm,
one cloud host, headless Chromium 158, synthetic 40 frames of 100 KB, 20 Mbit, 250 ms pace; rows in `MIGRATION-PHONE-CELL-REVIEW/`):
4 of 4 rounds read `died`, each with `moved_sessions` non-empty (the session did move at the rebind), longest wait 6 508-6 519 ms.
So the one result that refutes the theory (Chrome moved the session off Wi-Fi) is printed as its confirmation whenever Android's
return to Wi-Fi then drops it. The raw rows keep enough to recover it by hand, but the pre-registered verdict is the one-line
`outcome`. Fix: an outcome a switch (re-dials and addresses between that switch and the next, the wait from 2 s before it to the
next), a failing test first; §5's verdict paragraph amended before any phone run.

**B2 (blocker): at the cell's pace the two arms are the same client, and §5's reason for the pair is void.** §5: "`patient` (silence
waited 30 s, so a session that would move has the time to; a `built` death beside a `patient` move would mean the re-dial cost the
move)". The row's own finding (§5, *A finding on the way*) and the code (`downloader.js` `watch()`: `quiet = now - max(lastByteAt,
issuedAt)`, `issuedAt` set by every `ask()`) say `built`'s 3 s stall cannot fire while asks come under 3 s apart; the Commands set the
pace to 60 000 / frames (about 1 s for a 60-frame series). The dry run agrees (and again in this review's run, both arms 6 508-6 519 ms): both arms re-dialled at Chromium's close, 6 445-6 454
ms, never at 3 s. So half of the cell's 12 minutes measures `built` twice, and a `built` death beside a `patient` move cannot happen
by this mechanism. Fix: predict the arms equal at a reading pace and keep one, or give `patient` the contrast it was meant for (a fill
arm, no asks, where `built`'s stall fires at about 3 016 ms and could pre-empt a slow move), with a prediction per arm.

**m1**: §5 "The phone and the host keep their clocks by network time; the join needs them within a round's margin": the join is
`began`/`ended` (handover.py's `time.time()`, the laptop's clock) against the host's `unix_ms`; the phone's clock only orders the
page's own switches and frames. Say laptop and host.
**m2**: no test reads `PathSample.remote` or `unix_ms`; a mutant sampling a fixed address passes `cargo test -p server-telemetry` (only
the dry run would see it). `sample()` takes the address as an argument, so a unit test is a few lines.
**m3**: `handover_test.py`'s wait test cannot tell the median from a mean (both before-waits are 100 ms): mutant
`statistics.mean(before)` survives. The other seven mutants tried were killed: the round's start bound, its end bound, the outcome's
precedence, `len(r) > 1`, `max(after)`, the void check, `IN_FLIGHT_MS`.
**n1**: the cell's entry sits in `docs/lines/codecs.md` (transport has no line file); fine for now, noted for whoever opens one.

Fixtures and limits: a reading review plus the row's tests and dry rows re-read; handover_test 7 pass, 8 mutants of mine (7 killed);
`cargo test -p server-telemetry` 31 pass; no phone, no adb, no real interface; the dry run re-run once with a rebind then a cut (4 rounds, above).
Gate: scripts/gate.sh --quick green on 8145ec5c0 (55 steps; skipped as it lists: the decoders' rebuild, absence checks, the two ingests compared, the viewer's cross-codec arm and Firefox, the web host's check). Prerequisites this container lacked and fetched for it: wasm-pack 0.13.1, the decoder vendor, xxh3's reference hasher, Python xxhash.
## Result
Two blockers; fix loop started (MIGRATION-PHONE-CELL-FIX, then -FIX-REVIEW; PHONE-ROUND-PREP waits on it).
1. B1: one verdict a round over both switches; a session that moves off Wi-Fi and dies on the return prints `died`, the theory's answer. Measured: 4 of 4 dry rounds (rebind then cut) read `died` with the move visible only in `moved_sessions`.
2. B2: at a reading pace the built 3 s stall never fires, so `built` and `patient` are the same client; the pair's stated reason is void and half the cell's time measures nothing new.
3. m1-m3: the join is the laptop's clock, not the phone's; no test reads `remote`; the wait test passes a mean-for-median mutant (7 of 8 of mine killed).
4. Checked right: the server allows migration, the tool tells move from death on one host, §5's dry table reproduces, the gate is green.
For the owner: the row built a good test for "does the phone's connection survive leaving Wi-Fi", but its scorecard gives one answer for the whole round, and the round has two switches (Wi-Fi off, then back on). If Chrome did carry the connection over to mobile data (the surprise we are testing for) and then lost it on the way back to Wi-Fi, the scorecard would print "died", the expected answer, and the surprise would be missed; I reproduced exactly that on the cloud machine four times out of four. It also runs two client settings that, at the page-turning pace it uses, behave identically, so half the phone time would be wasted. Both are fixed before the phone round, by another session, in about an hour of work; nothing changes in the product and nothing needs your decision.
