# SCHEME-CHECK-RUNNER-STALL-PROBE-REVIEW (blind, 2026-12-28)

Reviewed: `claude/iphone-scheme-check-stall` at `2b001fe80b` (PR 1084, into `claude/iphone-named-buffer-link` at `ccc26304b6`),
`docs/app/evidence/scheme-check-stops-short.md` §The runner's stalls (protocol and results), run 52212068537.

## Checked

* **Protocol before the run.** GitHub's branch activity: `253844e2ab` (the addendum) pushed 02:43:13 UTC; `bdca38b44d`
  (probe and reader) pushed 02:47:31; run 52212068537 created 02:47:33 at `bdca38b44d`. No run at the addendum alone.
* **Numbers recomputed** from `host/probe.log` and `host/path.jsonl` by an independent script (`recompute.py` here; it
  reuses only `slow_sessions.slowest` for the windows, the reviewed definition): 1 579 wakes in 436.7 s (3.6/s), lateness
  median 152.7 ms, p90 280.1 ms, past due 76.3 % of the run; per window the server's longest gap, its lateness, the probe's
  longest lateness and the rule's call are as the results give them in all 11 windows (runner 1, 11, 14; server 6, 7, 8,
  10, 12, 15, 16, 17); past due over the server's gap 88 to 98 % in 9 of 11, 77 % (path 12), 56 % (path 14). The probe's
  longest lateness taken over the server's gap alone instead of the window gives the same call in all 11.
* **Rows.** 5 visits; received 49, 56, 56, 56, 21 of 56; `probe_stall_s` 0.78, 0.83, 1.16, 2.06, 6.32: as written.
* **Source claim (b).** `server/src/main.rs:12` `#[tokio::main]`; `server/telemetry/src/path.rs:156`
  `tokio::time::sleep(interval)` after each row, `append_row` (`:172`) a synchronous `OpenOptions` open-append. As written.
* **Nothing in `server/` changed** (`git diff 0ff7ceecea 2b001fe80b -- server/` empty); outside the run's rows only the
  evidence page, `docs/lines/app.md` and three lab files (`lateness_probe.py`, `probe_windows.py`, `named-link.sh`).
* **Gate.** Merged in a scratch tree onto `claude/iphone-named-buffer-link` (clean, `55cd50ce43`): `scripts/gate.sh --quick
  --no-browser --parts lab` OK in 160 s (`gate.log`; two lab tests skipped for missing tools, named there). Line doc
  `docs/lines/app.md` 12 285 bytes on the merged tree (limit 12 288). Comment budget OK on the three lab files.
  The product and native parts and the browser steps were not run here (no change there). CI's gate did not run (base not
  `claude/release-v0`).

## Minors (wording; no fix row, per §Rules of this file)

* **m1. The verdict's label departs from the pre-registered outcome.** The protocol's Outcomes: "Server in any: the server,
  its runtime read next." The rule gave server in 8; the page then calls the verdict "Unsettled" on a reading made after the
  run. The page does report the rule's count first and labels the later reading *derived*, and the runtime was read as the
  outcome says, so nothing is hidden; but it should read "server by the rule fixed before the run (8 of 11); held
  provisional because the probe was itself past due 76 % of the run (*derived*, after the run)".
* **m2. The prediction's fate is not stated.** "Runner in all six" failed (runner in 3 of 11); its stated refuter (a probe
  under 0.1 s late while the server's samples are over 0.5 s apart) was not met. One sentence owed.
* **m3. "The server's own samples outside the windows ... p90 676 ms"** does not say what "outside" excludes. Median 310 ms
  reproduces; p90 is 636 to 711 ms depending on whether the 3 s before each window and the closing sample are excluded.
* **m4. The probe's own lateness is not explained** (an arm possibly below its best). A Python `time.sleep(0.05)` waking 3.6
  times a second, a median 153 ms late outside every slow window, suggests the probe process is throttled or its timers
  coalesced by macOS rather than only the runner being stalled (*theory*, not shown). SCHEME-CHECK-SERVER-TICK's thread
  ticker should log its wake rate beside the sampler's so a ticker held for its own reasons is seen; read it there.
* **m5.** `probe_windows.py` fails under `python3 -I` (imports its sibling); the page says so. Fine as documented.

## Verdict

No blocker. The figures stand as written; the verdict "unsettled" is a fair scope for one run whose probe was itself held,
with m1's wording owed. Not merged (the row's rule). The line doc is not touched: it sits 3 bytes under its limit.

ready to merge: claude/iphone-scheme-check-stall, 2b001fe80b
