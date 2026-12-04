state: done
started: 2026-12-04 01:26 UTC
heartbeat: 2026-12-04 02:13 UTC
by: DmdM52hj
outputs: claude/phone-run-2 e709f913b, 31ecb8930, c89370d70, a2ac3d801, cad91a9fd (no PR: the row's output is the branch); raw rows docs/queue/ROUND-PLAN-REVALIDATE/; review row ROUND-PLAN-REVALIDATE-REVIEW appended
## Resume
Done. ROUND-PLAN-REVALIDATE-REVIEW is appended for a session that wrote none of it.
## Result
1. `--revalidate` was already passed by `round_plan.mjs` to every dev server (`313ad1b55`, 11-23); the row's open half was the
   per-load code record. Built: `dev-server.py --served FILE` (each script and WASM answered, 200 or 304, its file and the SHA-256
   of its bytes on disk then); `round_plan.mjs` passes `--served RUN/served.jsonl`; `round_read.py` gives each load what was
   answered between its latest `load opened` and its `load ended` (a restart's earlier attempt and the gaps left out), names a
   file not the plan's commit's and a load that asked for none, and prints one `code:` line; the headless round claims it.
2. Tests: `dev-server.test.py` (2 mutants killed), `round_read_test.py` (3 killed; one survived first and the window logic
   was rewritten so each rule is its own); `round_headless.sh --round2` holds the new claim.
3. *Measured* (headless Chromium, Playwright's, this container; the synthetic 10-bit pair, 64 x 48, 20 frames, Q 8 G 8;
   17 loads in one browser, cells 3, W, M, S): every load asked for all of its code, 44 files (page view) or 46 (worker
   view), 1626 answers, load 0 sent whole and the rest revalidated (304), cell M's loads on one renderer included; none
   answered outside a load. With `client/view/controller.js` changed and not committed, every load names it and the run
   fails: a dirty tree passes `round.py`'s `HEAD` check, now caught. Not run: a phone (its Chrome follows the same RFC 9111
   §5.2.2.4 rule, *theory*), real series, Firefox.
4. Limits: it records what was answered, not what ran; a 304 rests on `Last-Modified` to the second (README §The round).
5. Gate `--quick` OK in 791 s on `a2ac3d801` with one step skipped: `check_links.py` fails on `docs/cloud-queue.md` (two
   missing targets), the same at the parent `79f18b77e`, not this row's. Docs: `round-2.md` §1's "not landed" corrected in place.

For the owner, in plain words: before a phone round, the laptop's dev servers tell the phone's browser never to reuse a
script without asking first. Until now nothing checked, load by load, that this held, and the start check only compared
the git commit, so uncommitted edits on the laptop would have slipped into a round unnoticed. Now each server writes down
every script it hands out with a fingerprint of its bytes, and the round's reader says, for each load, whether all of its
code came from the commit the plan names. On the cloud dry run every load asked for all 44 to 46 of its files, and one
edited file was named in every load. No decision is needed.
