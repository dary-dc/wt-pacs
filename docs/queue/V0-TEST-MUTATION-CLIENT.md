# V0-TEST-MUTATION-CLIENT

state: started
by: 32tZgPid (resumed 2026-12-08 14:52 UTC; promo-V0-TEST-MUTATION-CLIENT before)
heartbeat: 2026-12-08 14:54 UTC

Scope: the tests origin/claude/release-v0 adds or changes in `client/` and `scripts/` over origin/main
(release-v0 at the fetch of 23:40 UTC), mutated in a scratch worktree. Read-only on product code.

## Run limit (read first)

This machine has no `node` (none on PATH or anywhere under `/`), and nothing is installed here. A first batch of
25 mutants on `client/viewer/dial-link.js`, `client/viewer/fullscreen.js` and `scripts/pair-check.mjs` reported
"killed" for all 25 only because `node` failed with exit 127: **that batch is void, no claim is made from it.**
Every JavaScript test of the row is therefore unmutated (see Resume). The mutant list is kept below so the next
run can replay it where `node` exists.

## Findings

### F1 (minor) scripts/demo-pair_test.sh:30-34 — the BIND origin is never tested
`scripts/demo-pair.sh:26` (release-v0) adds three `--allow-origin` pages when `DIAL != BIND`:
`http://${BIND:-127.0.0.1}:8765`, `http://127.0.0.1:8765`, `http://localhost:8765`. The test runs with BIND unset,
so the first entry equals the second, and it checks only the loopback two.
Mutant: delete `"http://${BIND:-127.0.0.1}:8765"` from the list -> the test still passes (by trace: with BIND unset
the server's command line still holds `--allow-origin http://127.0.0.1:8765`, and nothing else is expected).
Failure it hides: a pair started with `BIND=<LAN address> DIAL=<other>` and opened at `http://<LAN address>:8765`
would be refused by both servers (an allow list replaces the default, per the script's own comment) and the gate
stays green.
Verified: trace of the script and test text; not executed (the test needs a release build of series-server,
which did not fit the deadline).

### F2 (nit) scripts/demo-pair_test.sh — the `DIAL == BIND` branch is untested
Mutant: drop the `if [[ DIAL != BIND ]]` guard so the list is always passed -> survives (the test only runs with
DIAL=10.9.8.7). Functional effect is likely nil for a loopback dial (the page's own origin is in the list), so this
is coverage only. Verified by trace, not executed.

### F3 (nit) scripts/dep_audit.py (125 new lines, gate step "deploy: no known vulnerability ...") has no test
Nothing in the repo invokes it except `scripts/gate.sh:85`, which runs it as a check. Mutant: `sys.exit(0)` in
place of its failing exit -> every gate stays green, and the gate step is also skipped wholesale where
`cargo audit` is absent. Verified: `grep -rl dep_audit` finds only gate.sh. Not executed.

### F4 (minor) scripts/demo-series.sh:89-95 — the new pair-check removal loop has no test
release-v0 adds `until refused=$(node scripts/pair-check.mjs "$OUT"); do ... rm -f "$OUT/$id.sbnd" ...; done`.
`scripts/demo-series_test.sh` (unchanged by release-v0) calls only `demo-series.sh --plan` (its line 22), and plan
mode branches off at `demo-series.sh:44`, before line 89. `scripts/pair-check.test.mjs` tests `refusals()` only, not
the loop that acts on its output. Mutants that survive every test: delete the loop; `rm -f` of the wrong file (e.g.
only the `.sbnd`, leaving a metadata file the list still offers); parse `why` as the id. Failure they hide: a refused
pair still served by the demo, or a refused view's metadata left listed. Verified by trace (test line 22, script
lines 17/44/89); not executed (needs node).

## Mutants prepared for the JavaScript tests (not run: no node)

dial-link.js (test: client/viewer/dial-link.test.mjs): port <= 65535 -> 99999; bitsStored <= 16 -> 32;
[3, 4].includes -> [3, 4, 5]; drop the cert_sha256 refusal; drop the client-name refusal; fp {16} -> {1,16};
metadata comparison -> false; cacheOf key: new URL(url).href -> url; drop the id === null refusal;
toString(16) -> toString(10); href(wt_url) !== href(dial.url) -> raw string compare; frameCount >= 1 -> >= 0;
m.digests ?? m.lossy -> m.lossy.
fullscreen.js (test: fullscreen.test.mjs): hidden = false; drop `if (button.hidden) return`; drop
navigationUI; drop .catch; aria-pressed always "false"; drop the fullscreenchange listener.
pair-check.mjs (test: pair-check.test.mjs): drop "exactSeries" from NAMING; drop the exact-not-here refusal;
drop checkPair; drop .sort(); invert the SBND magic; metadata offset 16 + 12 * n -> 16.
Harness: for each `file|test|perl-substitution`, apply, `node --test <test>`, restore; a mutant survives when the
test exits 0. Check the unmutated test passes first.

## Resume

**Resumed 2026-12-08 by 32tZgPid**, node v22 here, `claude/release-v0` at `77ee2a51e` (unchanged since the first run), scratch worktree.
Done: every changed test passes unmutated; batch 1 (34 mutants: the prepared list plus 9, dial-link, fullscreen, pair-check) run,
4 survive (D3, D13, F8, P4): `V0-TEST-MUTATION-CLIENT/rows.jsonl`, harness `run.py`, spec `batch1.json`.
Batch 2 (47 mutants: list, screen, touch, strip, visit-report) run, 4 survive (T6, T7, ST3, ST4).
Batch 3 (47 mutants: controller, view, downloader, av1) run, 5 survive (C8, C28, VW3, AV1, AV5); all 128 parse (`syntax.py`).
Next: trace the survivors, stale-port.mjs, then findings and done.
Command: `cd <release-v0 worktree> && python3 run.py batchN.json rows.jsonl`.


This run ended at 23:43 UTC on the deadline; state stays started because the JavaScript half is unmutated.

Unread / unmutated, all needing node: client/viewer/{dial-link,fullscreen,list,screen,touch,strip,visit-report}.test.mjs,
client/view/{clock,controller,view,window}.test.mjs, scripts/pair-check.test.mjs, and the gate's new
`lab/page-open/stale-port.mjs` (headless Chromium). scripts/demo-pair_test.sh not executed (release build).
