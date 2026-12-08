# V0-TEST-MUTATION-CLIENT

state: done
outputs: this file and `docs/queue/V0-TEST-MUTATION-CLIENT/` on `claude/work-ledger`; nothing on product code
by: 32tZgPid (resumed 2026-12-08 14:52 UTC; promo-V0-TEST-MUTATION-CLIENT before)
heartbeat: 2026-12-08 14:57 UTC

Scope: the tests origin/claude/release-v0 adds or changes in `client/` and `scripts/` over origin/main
(release-v0 at the fetch of 23:40 UTC), mutated in a scratch worktree. Read-only on product code.

## Run limit (read first)

**First run (12-07, promotional credit):** that machine had no `node`; its first batch of 25 JavaScript mutants
"killed" only because `node` exited 127, and was void. F1 to F4 below are from that run, by trace.
**Resumed 12-08 by 32tZgPid** with node v22.23.5: the JavaScript half is now run, 132 mutants (below), *measured*:
each mutant applied as one literal replacement in a scratch worktree of `claude/release-v0` at `77ee2a51e`, its test run
with `node --test` (`node` for `lab/page-open/stale-port.mjs`, headless Chromium), the file restored; every mutant
parses (`node --check`, `syntax.py`), and every test passes unmutated first. Rows, harness and specs:
`docs/queue/V0-TEST-MUTATION-CLIENT/` (`rows.jsonl`, `run.py`, `batch1.json` to `batch4.json`).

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
Verified: trace (12-07), then **measured 12-08**: with a release build of series-server the test passes unmutated and the
mutant survives (`rows.jsonl`, F1).

### F2 (nit) scripts/demo-pair_test.sh — the `DIAL == BIND` branch is untested
Mutant: drop the `if [[ DIAL != BIND ]]` guard so the list is always passed -> survives (the test only runs with
DIAL=10.9.8.7). Functional effect is likely nil for a loopback dial (the page's own origin is in the list), so this
is coverage only. Verified by trace, then **measured 12-08**: the mutant survives.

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

### The JavaScript mutants, *measured* (12-08)

| test | mutants | killed | survived |
| --- | --- | --- | --- |
| dial-link.test.mjs | 18 | 16 | D3, D13 |
| fullscreen.test.mjs | 8 | 7 | F8 |
| pair-check.test.mjs | 8 | 7 | P4 |
| list.test.mjs | 13 | 13 | |
| screen.test.mjs | 16 | 16 | |
| touch.test.mjs | 9 | 7 | T6, T7 (both equivalent, below) |
| strip.test.mjs | 4 | 2 | ST3, ST4 |
| visit-report.test.mjs | 5 | 5 | |
| controller.test.mjs | 28 | 26 | C8, C28 |
| view.test.mjs | 4 | 3 | VW3 |
| window.test.mjs (downloader's group hold) | 1 | 1 | |
| downloader.test.mjs (dial deadline doubling) | 5 | 5 | |
| av1.test.mjs (native row copy, copy buffer) | 9 | 7 | AV1, AV5 |
| lab/page-open/stale-port.mjs | 4 | 3 | SP4 |
| **all** | **132** | **118** | **14** |

With F1's and F2's two shell mutants (`batch5.json`), 134 mutants run, 16 survive.

clock.test.mjs's change is the test's own rewrite with no product line behind it in this diff, so it has no mutant here.

### J1 (minor) client/decode/av1-frame.js:30 — a signed plane would take the native row copy untested (AV5)
Mutant: drop `!f.signed` from the guard -> survives. A signed series with no offset has an Int16 output and a 16-bit
heap of the same width, so the copy writes the coded (wrapped) values and skips the mask that unwraps them
(av1-frame.js:106): wrong pixels, and the test stays green. Verified by trace of `frameBuffer` (lines 64-73); no
signed AV1 fixture exists here, so the wrong picture is not shown run. Scope note: breast ultrasound and DBT are unsigned.
*Corrected 2026-12-08 by V0-TEST-GAPS-CLIENT-2*: measured, the pixels are the same on both paths for every value a payload's header allows (48 cells); only the range of an out-of-contract value above 2^bits − 1 differs. AV5 is equivalent in contract (`docs/queue/V0-TEST-GAPS-CLIENT-2.md`).

### J2 (minor) client/viewer/fullscreen.js:81 — the button's press is never tested (F8)
Mutant: delete `button.onclick = toggle` -> survives: the test drives the returned `toggle` only. Failure it hides:
the full-screen button does nothing on a press (the `f` key still works).

### J3 (minor) client/viewer/viewer.js:76 — a refused dial's downloader is not shown stopped (SP4)
Mutant: delete `dialled?.downloader?.terminate()` -> stale-port.mjs still passes. Failure it hides: a stale dialling
link leaves its downloader worker (and any session it opened) running beside the page's refusal.

### J4 (minor) client/view/controller.js:357 — "the slice under the hand first" is unpinned (C8)
Mutant: `owed(this.current) ? this.current : order...find(owed)` -> `order...find(owed)` survives. With `keepAhead`
and groups above one frame, `windowOrder` (lines 47-56) starts at the group's first frame, so an earlier asked slice
of the same group would be fetched before the one under the hand; one exact decode later for the press. By trace.

### J5 (minor) client/view/view.js:65 — `View.dial` refusing an unstartable config is untested (VW3)
Mutant: delete `refuseUnstartable(config)` in `dial` -> survives. Failure it hides: a dialling link with an unknown
codec or a group length without a frame count starts a downloader instead of refusing by name.

### J6 (nit) the rest of the survivors
D3 (`[3, 4, 5].includes` for the link's lossy fields: a fifth field accepted and dropped); D13 (`m.digests ?? m.lossy`
-> `m.lossy` in `cacheOf`: an exact series' cache identity loses its digests, which change only with the source, so
with its fingerprint); P4 (`refusals` unsorted: the order its comment promises is unasserted); C28 (`RETRY_MS`'s
default: every test injects `retryMs`); ST3, ST4 (the strip's re-render on a click and its `var(--bottom)` offset: layout
the node test cannot see); AV1 (`release()` of the WebCodecs copy buffer: only the lab's `copyBuffer: "kept"` arm
reuses it, so without it that arm measures a fresh allocation a frame). **Equivalent**, by trace: T6 and T7 (a tap is
set only while one finger is down and reset at every first touch, so the id check and the clear at lift change nothing).

## Resume

Done 12-08 by 32tZgPid (commits `bfcc051c3` to this one on `claude/work-ledger`): every changed JavaScript test and
stale-port.mjs mutated, F1 and F2 executed. Not done: F3 and F4 stay by trace (F4's loop needs an ingest run of
demo-series.sh); nothing else owed. To replay: a worktree of `claude/release-v0` at `77ee2a51e`, then
`NODE_PATH=$(npm root -g) python3 run.py batchN.json rows.jsonl` from its root.

## Result

134 mutants on what `claude/release-v0` adds over `main` in `client/` and `scripts/`, *measured*, 118 + 0 killed, 16
survive: 2 equivalent (T6, T7), 6 minor gaps (F1, J1 to J5), the rest nits (F2, J6). F3 and F4 by trace. Fixtures and
limits: unit tests with their own fakes, one headless Chromium page (stale-port), one shell test with the smoke cine; no
phone, no browser beyond headless Chromium, no signed AV1 fixture (J1 is by trace).
No blocker for the release: nothing survives that hides a wrong picture on the scope's series (unsigned).
For V0-TEST-GAPS (already queued with F1 and F4): J1 to J5 are worth one test each; J2 and J3 are the cheapest.

**For the owner, in plain words.** A mutation test breaks the code on purpose, one small change at a time, and checks
that some test notices. Of 134 such breaks in the release's new client and script code, 118 were caught. The ones that
slipped through are small: the full-screen button's click itself is never tested (only the code it calls), a refused
dialling link's background downloader is not checked to be stopped, a signed-image fast path that our ultrasound and
DBT series never take, and two orderings or refusals nobody asserts. None changes what a reader sees on today's
series; each is a one-test fix, and the queue's V0-TEST-GAPS row is where they go. No decision is asked of you.
