# WIFI-LOSS-WEBSOCKET-FIX-REVIEW: PR 759, `claude/wifi-loss-websocket-fix` at `69ebb10fe`

Blind (this session wrote none of the work), 2026-12-23. The code was read blind at `d94edcd9b` by WIFI-FIX-CODE-REVIEW
(`../WIFI-FIX-CODE-REVIEW/findings.md`, code ready, M1 appended as WIFI-SWITCH-DURING-DIAL-FIX); this row reads the run,
the documents and the code since then, per §Reviews.

**Verdict: ready to merge: `claude/wifi-loss-websocket-fix`, `69ebb10fe`.** No blocker. Two minors (wording/scope) for the
row that gathers minors; no fix row.

## Fixtures and their limits

This container (node 22.24.0, Python 3), the committed rows of run `51376401967` and `51376401843`, the GitHub API's run
records. No emulator, no phone, no browser run here: the emulator's behaviour is read from the rows, not reproduced.

## Measurement (*measured* = recomputed here from the committed rows)

* **Pushed before the counted run.** The pre-registration's last amendment is in `2d58d522f` (committed 16:02:53Z); run
  `51376401967` ran on that commit, started 16:02:57Z by its push (`event: push`). The earlier amendment (an estimate's
  `change` not counted) is in `d86083297`, 16:00:57Z. The void runs are named in the page with their reason (the fix's
  page did not parse), before the counted run.
* **The rows are what the page says.** `visits.py plan --seed 20261223 --rounds 3 --arms release,fix` with the two Wi-Fi
  scenarios reproduces `plan.jsonl` exactly; `rows.jsonl` follows it in order, 12 units, no void (`recompute.py`, `recompute.log`).
* **The numbers recompute.** Every check's pass count in `summary.txt` and the page's table; `over_webtransport` 2/3 only
  for *release* `wifi:nearby` (round 2, unit 9: one `101` in nginx's log, `ws-session.js` fetched); 0 `101` in the other 11;
  `received/exact` 160/160 (*nearby*) and 151/151 (*on demand*) in all 12; no `error:` in any status line, no page or
  console error; two `dev-transport.json` reads and 0 `Connection reset without closing handshake` in every unit's log.
  Arms recorded: `19b9465fa` and `2d58d522f` (`arms.txt`), Chrome 133.0.6943.137 (`device.txt`).
* **Safari's rule.** `rerun-fallback-check-51376401843/`: 18 `ok`, 0 fail at each commit, *a session gone silent* finishing
  over the WebSocket at both; run `51382563098` at `69ebb10fe` green.
* **Inside the fixtures.** The verdict says "consistent, not proven" at 6 visits an arm and rests the rule on the node tests;
  its scope names the image, Chrome 133, the software GPU, the one series, the NAT, three rounds, no phone, no browser
  without a connection type switched between two live networks. The release's "most of 6" prediction refuted and corrected
  in place, labelled. **Arm below its best:** none seen: both arms' images are built by the same step from their commits.

## Code since `d94edcd9b`

The merge of `claude/release-v0` (`f893d7743`) joined the downloader tests' summary and added `dialledTcp`, a wait for a
world's own WebSocket dial: the check after it is unchanged, so the wait cannot pass a wrong order. At `69ebb10fe`, green:
`downloader.test.mjs` (6 of 6 runs), `consumer`, `cache`, `screen`, `telemetry` (15/15), `viewer-names`, `ts/build.sh`
(`dist/session.js` at its pin), `ts/test/run.mjs`, `ts/product_test.sh`, `comment_budget.sh`, `visits_test.py`; the line
docs within 12 288 bytes on the merged tree (the release's tip is in the branch); `check_links.py` 3 unresolved, the same 3
as `claude/release-v0`. `gate.sh --quick --no-browser` stops at the WASM prerequisite here (`gate.log`). The 9 mutants of the
fix's claims redone at the tip, all killed (`mutants.sh`, `mutants.log`). Outside the brief: nothing; the branch's other files
are RELEASE-EMULATOR-CHECK's (PR 749), reviewed blind by its own row.

## Minors

* **m1 (scope).** The emulator run measured `2d58d522f`; the merge then brought the release's re-dial timing
  (`tries` 5→6, tries started `redialMs` apart) into the downloader, and the emulator rerun at `69ebb10fe` was cancelled. The
  page cites `2d58d522f` correctly; the PR should say its Wi-Fi visits were run before the merge, the node suite and the
  fallback check after it. The two changes are orthogonal by the code (*derived*: the switch record decides the carrier,
  the timing when a dial is tried).
* **m2 (wording).** "every visit re-dialled once across the four switches" rests on two transport-file reads a unit; that
  the first is the page's own and the second a re-dial's is *derived* and labelled so; a re-dial that failed before reading
  it would not be counted. No number depends on it.

## For the owner, in plain words

The fix does what it says on the emulator and in the tests: when Wi-Fi drops and comes back, the page stays on its normal
connection instead of finishing on the slower backup, and Safari's stuck connection still moves to the backup. Every number
in the write-up was recomputed from the raw rows and agrees. Six visits per side is too few to prove the fix by itself, which
the write-up says; the tests prove the rule. It can be merged into the release; the small follow-up for a switch during a
reconnect is already queued.
