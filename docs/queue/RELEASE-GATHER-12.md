state: done
started: 2026-12-26 13:23 UTC
heartbeat: 2026-12-26 14:12 UTC
by: rbPeHtqv
outputs: claude/release-gather-12, e26bc7383, PR 994

## Resume

2026-12-26 13:50 UTC: PR 994 at e26bc7383: 979 reverted (its own CI red), fix row appended; waiting CI on e26bc7383, then ledger.py done
2026-12-26 13:36 UTC: draft PR 994 at b6ceac67e; local checks green (gate stops at prereqs: no WASM); next: read CI on 994 (gh api commits/b6ceac67e/check-runs), then ledger.py done
2026-12-26 13:32 UTC: 15 merged + line docs + main.rs test fix at f06cbc8ae; cargo test green both builds; next: gate.sh --brief, minors answered in PR body, draft PR
2026-12-26 13:30 UTC: all 15 merged on claude/release-gather-12 81ae4637f (917 at bbac7615d; 986, 987 out: blockers); next: trim line docs, minors, cargo test, gate, draft PR
2026-12-26 13:28 UTC: 921 930 979 932 917(bbac7615d) 890 927 958 922 merged on claude/release-gather-12 cdeb9e259; next 898 973 969 924 985 988; 986/987 out (review blockers); then cargo test, gate, PR
2026-12-26 13:25 UTC: 921 merged on claude/release-gather-12 (663e9c401); next: 930 979 932 917(bbac7615d) 890 927 958 922 898 973 969 924 985 988; 986/987 out (blockers)
2026-12-26 13:23 UTC: claimed. Next: the brief.

## Result

Done. Draft PR 994 (`claude/release-gather-12` at `e26bc7383`, into `claude/release-v0`, on #975's `68364e04b`). Not merged.
Merged `--no-ff`, each at the commit its review named: 921, 930, 932, 917 (`bbac7615d`), 890, 927, 958, 922, 898, 973, 969, 924, 985, 988.
Left out:
* 979: merged, then reverted (`9cd068210`). Its own CI on `c63ecd139` is red: six survival clauses of `client/contract/dispatch-rig.ts`, over ts and wasm, still expect the failure that 979 removes, and its review missed this. QUIET-WIFI-PAGE-KEEPS-ASKS-FIX and its review are appended.
* 986 and 987: their reviews found blockers.
* 959 (the owner's default), `claude/clean-ups-of-three`, and 917's commits after `bbac7615d`.
Conflicts: #921 drops `recycle()`, so #924's copy went too. #924's `answerAll` replaces the release's. In #890, JUMP is kept and RECYCLE dropped. #922's `--peer-ack-every` is a lab lever only and sits beside the loss thresholds. Native design §Open 7 joins #898's theory with #922's evidence. A duplicated flag in `main.rs`'s parse test was fixed. No default and no result changed.
Minors: #973's K0 range (38.4–43.3 Mbit/s) and #969's stale line were corrected in place. The rest are answered one line each in the PR body.
Checks: CI on `e26bc7383` is green (run 51956887690: gate product, lab and native, deploy, parts). Here (a 4-core cloud container), `gate.sh` stops at its prerequisites (no WASM build). By hand: cargo test (both builds), every client test, the lab tests, comment budget, line-doc size and links (3 dead links from before) all pass. No new run.
For the owner: once 972 and 975 are in, this one PR brings in fourteen reviewed changes. The phone dials again as soon as it joins a new network. On iPhones, coming back online or returning to the page now counts as a possible network switch. The page now says why it was refused. The rest is lab tools, studies and documents. The change that keeps retrying owed frames forever (979) is held back, because its own tests still expect the old give-up-after-six behaviour. Its fix is queued.
