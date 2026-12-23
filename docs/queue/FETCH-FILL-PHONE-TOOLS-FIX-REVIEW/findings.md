# FETCH-FILL-PHONE-TOOLS-FIX-REVIEW: findings (2026-12-23)

Blind review of PR 730, `claude/fetch-fill-phone-tools` at `6572aa4cc` (draft, into `claude/frames-over-http3-design`), against
`8d972e6dd` (the tip FETCH-FILL-PHONE-TOOLS-REVIEW read), FETCH-FILL-PHONE-TOOLS-FIX's brief and
`docs/queue/FETCH-FILL-PHONE-TOOLS-REVIEW/findings.md`, by §Reviews. This session wrote none of it.
**No blocker. Ready to merge: `claude/fetch-fill-phone-tools`, `6572aa4cc`** (the row says not merged: left for the merge the queue names).

## What was checked, and held

* **Scope.** `8d972e6dd..6572aa4cc` touches `fetch_fill_phone.sh`, `handover.py`, `handover_test.py`, `frames-over-http3.md`,
  `docs/lines/transport.md`, the emulator workflow (one line: the search app disabled before the holders, as the brief's "holder disabled
  first" asks) and dry run 4's rows. No product code; nothing outside the brief. `claude/frames-over-http3-design` (`8c7d66454`) is an
  ancestor, so the merge adds nothing else.
* **B1 closed.** After the reach check the script polls cellular 45 x 2 s and, still up, stops before any round naming the packages
  requesting it. Run here on a fake `adb` (*behaviour only*): with a CELLULAR agent and a REQUEST from `com.example.holder` it printed
  "cellular up 90 s after the reach check, a request for it from: com.example.holder - close that app and start again: no rounds" and
  exited 1; without the agent it went on. During the rounds a held try prints its holder ("close it"); `--held-stop 3` exits before the
  third held try in a row, rows kept, `drops.jsonl` still written, the script exits 1. The page adds the waits to the minutes (1 to 1.25 h).
* **B2 closed.** 74 tests pass. Mutants redone on `handover.py` at `6572aa4cc` (*measured*, `PYTHONDONTWRITEBYTECODE=1`, a stale `.pyc`
  otherwise masks a same-size mutant): the findings' seven survivors (noise rule `<= se`, wait added as raw silence, `drop_void` to
  `False`, `lost >=`, the half-way count in both its old and new forms, `--order`'s split, the `cellular_down` call) and 13 more (the
  1.25 factor, `decide` ignoring `drop_void` twice, ties counted shorter, best by `max`, and six on the new held-try code: the run not
  reset, `>` for `>=`, the stop or the print dropped, the holder dropped from the line, the stop after the try): **19 of 20 killed**.
* **m2 closed** by a rule change made before any phone run: `shorter * 2 <= len(diffs)` refutes a 4-4 split; the page says so and that the
  earlier wording read it as holding; a test pins it. **m1 closed** by wording: `found.txt` records the flags file and debug app; the page and
  the script's head say "removed", not "as found". **n1 closed**: 2.4 MB, 2.5 MB resent, about 2.7 MB with 5% (*taken, not measured*), 87 MB.
* **Dry run 4** (`2026-12-23-phone-dry-4/`, run 51331744155, success): recomputed from `handover.jsonl` 32 of 32 tries with 60 frames,
  `cellular_wait_s` 0.0 at all 32, none started up, 0 of 32 drops void, 41.3 min first try to last; rounds 0 and 1 in the square's order;
  `handover.py trial` rerun on the rows reproduces `trial.txt` byte for byte (8 paired rounds, best `redial`, 0 of 8 shorter, +107.5 ms,
  SE 41 ms, "refuted ..."). The page quotes it as behaviour only, not a phone's.
* **Line docs** within 12 288 B on the merged tree (transport.md 12 285 B; release.md's 12 676 B is the base's). Comment budget ok.
  `check_links.py`: 9 unresolved, the same 9 as at `8d972e6dd`.

## Minor (none blocks; for the row that gathers minors)

* **m1.** One mutant survives: the noise rule's `abs(median) <= 2 * se` to `< 2 * se` (exact equality, which real rows almost never hit).
* **m2.** The page's "a holder costs at most three void drops and 4.5 min" is a persistent holder's case, and two drops, not three
  (the third try is stopped before it runs). A holder that comes and goes is not capped (the cap counts in a row), nor are drops voided
  by cellular rising after a try's start (3 in dry run 3); each held try is still announced on the console.
* **m3.** `run ... || STOPPED=1` logs any non-zero end of the rounds, a crash included, as "stopped: cellular up before 3 tries in a row".
* **m4.** The gate's personal-path step reads the runner's `/home/runner/` in each dry run's `emulator.log`: red on the base already
  (`2026-12-23/`), dry runs 1 to 3 add six lines at `8d972e6dd`, dry run 4 two more. Not a person's path, but the step fails on it.

## Not run here

`scripts/gate.sh --quick`: stops at its prerequisites (no built WASM client in this container: `gate.log` beside this file); `gate.yml`
does not run on this branch. Run instead: the session-survival tests, comment budget, line-doc size, link check, personal-path check,
`bash -n` on the script.

Fixtures: the PR's emulator rows (one ubuntu-24.04 runner, android-36, Chromium 162); a fake `adb` for the stop path; no phone, no lab host.
