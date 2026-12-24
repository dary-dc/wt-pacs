state: done
started: 2026-12-24 09:36 UTC
heartbeat: 2026-12-24 10:14 UTC
by: gnbrjdT7
outputs: claude/release-gather-6 f177083f8, draft PR 816 into claude/release-v0; GATHER-6-LEFT-OUT appended

## Plan

Decided: the next batch over `claude/release-gather-5` `a4172890d` (reviewed ready, not yet merged), for one word from the owner.
1. Candidates: every PR into `claude/release-v0` whose latest review (DONE.log after 12-24 02:00) ends "ready to merge", at the reviewed commit (still the tip).
   Smallest first by lines: 790, 791, 810, 800 (carries 797), 805, 807, 804, 792, 808, 811, 813, 787, 801, 814, 815, 802, 798, 795, 799.
2. Left out with why: 785, 803 (BBR start patch), 812, 763 (messages trial), 796 (Safari hand-off), 761/771 (one downloader), 788/753 (network-change work, not into release-v0);
   786, 784 (reviews before 02:00, outside the window); 783 (ADR page, its fix review not since 02:00). 813-815 are fixes the queue asked for, not the owner's network-change choice: in.
3. Each merged `--no-ff`; a conflict that asks a choice of behaviour leaves that branch out, named. Line-doc conflicts: both sides, then trimmed (805's m1, 811's M1).
4. Checks: `cargo test`, client tests, gate here (`--brief`, what the container cannot run named), CI at the tip read (gate product incl. the viewer check over both transports).
5. Bytes for each byte needed against the release: from the viewer check's rows if it reports them, else named as not measured here.
6. Scratch merge onto `claude/release-v0`, line-doc size step. Draft PR, body a table (what a reader or host notices, lines out and in). Not merged.

## Resume

2026-12-24 10:12 UTC: waiting on CI gate (product) at f177083f8, run 51560086261 (0b19ac6b9: 51559675309); then PR body CI line and ledger.py done
2026-12-24 09:59 UTC: PR 816 open at f177083f8; GATHER-6-LEFT-OUT and its review appended (f563f9ec5); Result drafted in the session's scratchpad; waiting on CI gate (product) run 51560086261 at f177083f8; then PR body CI line and ledger.py done
2026-12-24 09:55 UTC: f177083f8 (line doc names PR 816) pushed; CI at 0b19ac6b9 run 51559675309 and at f177083f8 running; then PR body CI line, done --result
2026-12-24 09:52 UTC: draft PR 816 opened at 0b19ac6b9; waiting on CI (gate product, lab, native); then PR body's CI line, done
2026-12-24 09:52 UTC: 0b19ac6b9: CI product at c7246d675 red on check_links only (813's page cited 806's file); fixed. Next: CI at this commit, PR (body drafted in session scratch), line doc, done
2026-12-24 09:47 UTC: c7246d675: cargo test series-server 168 ok, native 17 ok, client tests 38 files ok after the paint-worker port; scratch merge onto release-v0 clean, line docs within size; bytes: derived from the diff (send path touched only by 802's want-before-wait, measured 1.00x in its evidence), no new run. Waiting on CI run 51558310241; then PR, line doc, done
2026-12-24 09:44 UTC: c7246d675: paint-worker test ported (751 x 797/800), 3 mutants killed; client tests 38 files green but that one before the port; gate stops at prerequisites (no WASM build). Next: cargo test, CI read, scratch merge onto release-v0, bytes, PR
2026-12-24 09:40 UTC: 42ad3aee3 pushed: merges, deploy docs fix, release line doc trimmed. Next: gate --brief --log /tmp/wt-ledger/docs/queue/RELEASE-GATHER-6/gate.log, cargo test, client tests, CI read, scratch merge onto release-v0, PR
2026-12-24 09:40 UTC: merges done at 941076197: 790 791 810 800 807 804 792 808 811 813 787 801 814 815 802 merged; out: 805 (code conflict with 751), 798 (schema 5 vs 807), 795 (19-file conflict), 799 (decodedCount renamed vs 802's tests). Next: EXACT_SERIES lines in deploy/BY-HAND.md and NEW-MACHINE.md, line docs, tests, gate, CI, PR
2026-12-24 09:39 UTC: merged on claude/release-gather-6 69eaba054: 790 791 810 800 807 804 792 808 811 (811 conflict with 791 resolved: WS_URL kept, exact gone); 805 left out (code conflict with 751's telemetry). Next: 813 787 801 814 815 802 798 795 799 via scratchpad m.sh, then BY-HAND/NEW-MACHINE EXACT_SERIES lines, line docs, gate, CI, PR
2026-12-24 09:36 UTC: claimed. Next: the brief.

## Result

Gathered over `claude/release-gather-5` `a4172890d`, smallest first, each `--no-ff` at its reviewed commit: 790, 791, 810, 800 (with 797), 807, 804, 792, 808, 811, 813, 787, 801, 814, 815, 802. Tip `f177083f8`, draft PR 816 into `claude/release-v0`.
Left out, each with why. The owner's choice: 785, 803 (BBR), 812, 763 (messages), 796 (Safari hand-off), 761, 771 (one downloader), 788, 753 (network change). Conflicts needing new code: 805 (its telemetry fields against 751's), 798 (schema 5, also 807's), 795 (19 files), 799 (`decodedCount` renamed, which 802's tests still call). The four: GATHER-6-LEFT-OUT and its review, appended. Reviewed before 02:00: 784, 786.
Made here: 811×791 entrypoint joined (WS_URL kept, exact gone). PR 789's `deploy/BY-HAND.md` and `NEW-MACHINE.md` no longer name `EXACT_SERIES`. 813's page cites 806's file at its commit. Line docs taken from this branch, with release.md trimmed to 12 254 B. One code-adjacent fix: 797/800's `paint-worker.test.mjs` drove the handler 751 removed. It now calls `start` and `paint`, and 3 of 3 mutants are killed.
Measured (a cloud container, loopback, behaviour only, no times): `cargo test -p series-server` 168 passed, `client/native` 17 passed, 38 client test files passed. The gate stops at prerequisites here (no WASM client). The scratch merge onto `claude/release-v0` is clean, and every line doc is within 12 288 B.
CI at `f177083f8` (run 51560086261): `gate (product)` green, with the viewer check filling over WebTransport and over the WebSocket, 40/40 exact (a GitHub runner, headless Chromium, behaviour only). `gate (lab)` and `gate (native)` were green at `c7246d675`; only docs changed after it.
Lines (`git diff --numstat` over `a4172890d`): product +551 −201, tests +346 −96, docs +1 758 −89, lab and CI +2 489 −281.
Bytes for each byte needed against the release (*derived*, not measured here): only 802 touches what a browser reader is sent (a want set before a re-dial's wait). 802's evidence counted 1.00× the frames needed (one 64-frame cine, G 8 and G 1, loopback and one emulated link, headless Chromium). No new counted run: no WASM client or decoder vendor here, and CI's viewer check counts no bytes.
For the owner: this branch adds fifteen reviewed fixes and pages on top of PR 789. A reader on a browser sees the same pictures, sent once. A lost graphics context at start now recovers. Hosts get a simpler deploy: one server for a pair, the TLS files read once, readers behind the tunnel counted separately, and the WebSocket allowed by the page's security policy on 443. The native viewer stops redialling while idle and closes its old connection. Four reviewed branches conflict with this batch and need a rebase first. Your decision: whether PR 816 follows PR 789 into the release.
