state: done
started: 2026-12-10 20:12 UTC
heartbeat: 2026-12-10 20:13 UTC
by: RHxHcwGj
outputs: this file; docs/queue/HOST-OUTAGE-REVIEW/ (rejoin.py and rejoin.txt: the cuts joined to the runner's visits, written blind of HOST-OUTAGE/join.py; server-rows.py and server-rows.txt: the server's path rows of `lab-host/results` `results/20261210-1746-outage-b2` and `-1916-outage-a4`, read per session). Nothing run against the host; HOST-LOCK not taken; no branch changed.
## Resume
2026-12-10 20:12 UTC: done. Rows re-read, verdict re-derived, findings below; no blocker, so no fix row.
2026-12-10 20:12 UTC: claimed (docs/queue-2026-12-09.md, first due row: HOST-OUTAGE done 19:42, by EQXHHBFi, not this session).

## How it was read

* The cuts: `HOST-OUTAGE/b2/` and `a4/` (`outage.jsonl`, each `profile.csv`'s `applied` and `cleared` = R, each `qdisc.txt`), and the same files on `lab-host/results`.
* The client: `HOST-OUTAGE/net-check-run2-48606763598.txt` (with b2) and `-run4-48624894604.txt` (with a4), each visit's `stamp` t0/t1 and `jump` line; a cut belongs to the visit whose t0..t1 holds its `applied` time.
* The server: each cut's `server.jsonl` on `lab-host/results` (1 s path rows), a session's start = `unix_ms - t_ms`.
* The rule: HOST-OUTAGE §Protocol, written 2026-12-09 10:30 UTC before any row: a length **holds** if in each of its 3 counted cuts the check completes (a `fillMs`, no error) and `resume - R` <= 91 s + 2 RTT.
* The code: `client/transport/downloader.js` and `client/view/controller.js` at `621caeaa5` (the deploy).
* `lab/host/outage_test.py` re-run on `claude/host-outage` `3b9c67fe4`: 5 tests pass; one mutant of my own (`cut_at = opened`, the lead dropped) fails it.

## Reproduced (*measured*, re-derived from the files)

| length | cut (job n) | visit | `resume - R` (b), runner clock | outcome |
| --- | --- | --- | --- | --- |
| 3 s | b2 1, b2 3, a4 0 | r11, r34, r0 | 2.539, 1.999, 2.501 s | 15 of 15, `fillMs` 11 727, 11 414, 13 033 |
| 5 s | b2 2, a4 2, a4 5 | r12, r4, r7 | 2.595, 2.703, 2.641 s | 15 of 15, `fillMs` 14 851, 14 036, 13 793 |
| 60 s | b2 4, a4 3, a4 4 | r57, r5, r6 | none | `failed` "…could not be re-dialled; asked again" 53.1-53.3 s after `applied`, 4 or 5 of 15 held |
| 300 s | b2 0, b2 5, a4 1 | r8, r58, r1 | none | the same, 53.2-53.3 s after `applied`, 4 or 5 of 15 |

Every `profile_exit` 0; every `qdisc.txt` shows the netem drops; every R is `applied` + L + 0.1-0.2 s. The uncut reference
(run 1, centralus, 56 min): 389 of 389 fills, `fillMs` p50 7 008 ms, longest silence p95 830 ms. HOST-OUTAGE's table,
its numbers and its per-length rule readings are reproduced exactly.

**The verdict by the rule, re-derived**: 3 s **holds**, 5 s **holds** (every `resume - R` under 2.8 s against a 91.2 s bound);
60 s and 300 s **fail by the rule's letter** (no `fillMs`), with the case HOST-OUTAGE names. Agreed, with M1 below on what
that "fail" means.

## Findings

No blocker.

* **M1 (major): at 60 s and 300 s the rule could not be passed by construction, so its "fail" decides nothing about the product.**
  Cell O ends a visit at its first `failed` event, and the downloader spends its re-dials about 53 s into any cut
  (`resume()`, `tries: 5`), so every outage longer than about 53 s ends the visit before R, whatever the product does after
  it. The controller then re-wants the lost frames after `RETRY_MS` 1 000 ms (`refused(i, reason, lost)`), and the
  downloader dials again on that command (`live()`), with `redials` reset: *theory* (code reading), the product keeps
  trying. HOST-OUTAGE's Result and `docs/lines/transport.md` already say "not observed"; but the table's bold **fails**
  reads as the product's. The record should read: 60 s and 300 s **not decided** (the check's stop), the rule's literal
  "fails" beside it. Not a blocker: no text claims the product fails, and the line doc is explicit.
* **m1: four of the six long cuts count only by the 1 s tolerance, not by "the longest gap covers the cut".** `gapMs` is
  the longest silence *between progress events*; the 53 s of silence from the last frame to the `failed` event is not in it.
  So the longest gap ended before `applied` in b2 4 (-0.10 s), a4 1 (-0.13), a4 3 (-0.27) and a4 4 (-0.41)
  (`rejoin.txt`). They are rightly counted in substance (frames before the cut, 4-5 of 15, the visit ended by the outage),
  but the counting test is not what the protocol says it is. For the follow-up: cell O's silence should run to the visit's
  end event.
* **m2: the protocol's first resume reading, (a) the server's next session after R, exists for 2 of the 6 short cuts.**
  The job collects path rows until `settled`, and for b2 1, a4 0, a4 2 and a4 5 that came 0.4-0.6 s after R, before any new
  session opened (`server-rows.txt`); b2 2 and b2 3 waited on other visits' sessions and show the next session at 1.004 s
  and 0.41 s after R. HOST-OUTAGE's Resume line "a new session opened on the server 0.4-1.0 s after R" rests on those two;
  the Result's table rightly uses (b) for all six. For the follow-up: collect rows for some seconds past R.
* **m3: no evidence file.** The protocol's step (5) named `docs/transport/evidence/host-outage.md` on `claude/host-outage`;
  the evidence lives in the ledger's status file, which `docs/lines/transport.md` points to. Acceptable; say it, or write
  the file with the follow-up run.
* **n1: "every gap opened within 0.2 s of the cut"**: against `applied`, the six short cuts' gaps opened -0.25 to +0.12 s
  (b2 1 -0.25, a4 5 -0.23); against `cut_at`, a4 0 at +0.50 s (its `applied` 614 ms after `cut_at`). Within 0.5 s.
* **n2: the 53 s, derived (*theory*, no net log read).** Stall 3 s, then the first dial ending at our 5 s deadline (doubled to
  10 s) + 1 s, then four dials each ending at about 10 s + 1 s: 3 + 6 + 4 x 11 = 53 s. With every dial ending on our own
  timeout the deadline would double each time (`DialTimeoutError` only): 3 + 6 + 11 + 21 = 41 s, and the fourth dial alone would run to about 81 s, so the
  later dials most likely end by an error at about 10 s, from the browser's handshake rather than ours. Which is not checked.
  It matters for the follow-up's prediction: on this path the client's re-dial budget (about 53 s) is shorter than the
  throttle's 90 s hold the rule's bound assumed, so the resume after a long cut is the controller's re-want, not a re-dial.
* **n3: "three GitHub-hosted runners"** in `docs/lines/transport.md`: the counted cuts come from two runs (2 and 4), both
  eastus; run 1 (centralus) is the uncut reference and run 3 went with a3, withheld.

## Result (2026-12-10 20:12 UTC)

Fixtures and limits: HOST-OUTAGE's, unchanged (the deploy of `621caeaa5` with `stats`; `dbts_b1`; `jump.mjs` cell O in
Chromium on GitHub-hosted runners, eastus for both counted runs, 4 vCPU, software GL, TCP connect 115-121 ms; one-way loss on
the product's ports; the host's path about 53 Mbit/s; the runner's clock against the host's, offset not measured). Nothing re-run.

1. HOST-OUTAGE's rows, joins and per-length readings reproduced exactly from the ledger's copies and `lab-host/results`.
2. Verdict re-derived: 3 s and 5 s **hold** (resume 2.0-2.7 s after the link, every fill complete); 60 s and 300 s fail by the
   rule's letter but are **not decided** (M1): the check stops at the client's own "asked again", which comes about 53 s
   into any cut.
3. No blocker; M1, m1-m3, n1-n3 above. The follow-up HOST-OUTAGE names (60 s and 300 s again, cell O waiting past "asked
   again", a rest after each cut) is the coordinator's to queue; with m1's and m2's two changes to the instrument.

**For the owner, in plain words**: I checked the outage test from its raw files without using its author's scripts, and got
the same numbers. Short cuts of 3 and 5 seconds are handled well: the viewer resumes about 2.5 seconds after the connection
returns and finishes loading. For cuts of a minute or five, the test says "fail", but only because the test tool stopped
watching at the moment the viewer, by design, gave up its quick reconnection attempts (about 53 seconds in) and switched to
asking again more slowly. Whether the viewer then recovers on its own is still unknown; reading the code says it should. One
more run with the tool watching longer would settle it.
