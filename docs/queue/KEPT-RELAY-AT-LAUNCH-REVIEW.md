state: done
started: 2026-12-25 19:00 UTC
heartbeat: 2026-12-25 19:11 UTC
by: EkV9VP9P
outputs: claude/work-ledger 2211d8869, docs/queue/KEPT-RELAY-AT-LAUNCH-REVIEW/findings.md; PR 844 at 273c00677 reviewed, ready to merge, not merged

## Plan

Blind review (§Reviews) of KEPT-RELAY-AT-LAUNCH on `claude/app-shell-phone-cell` (PR 844), against its brief and its own plan.
1. Read the diff from the row's base to 273c00677: only the relay extra, run.sh's stop, the workflow's patch and mutant step, and the docs move; nothing else.
2. The patch against `63d2333c8` applied in a scratch tree: does the default stay the emulator's address; is the extra read and recorded.
3. CI run 51823578306 read: the dry run's rows (relay 127.0.0.1, sessions seen), the mutant's failure; the gate run 51825044348.
4. The claims recomputed from the committed rows and sums; a simpler form looked for.
5. The phone commands of `client-cost-emulated.md` §On a phone followed word by word from an empty folder with the kit of run 51823578306, up to the phone.
6. Ends "ready to merge: branch, commit", or the fix rows and their review.

## Resume

2026-12-25 19:02 UTC: read the diff 4eab079c3..273c00677, run 51823578306 (android job's dry runs and mutant green, rows read) and gate 51825044348 (green on 400bb0c6a); findings so far minors (relay check cumulative across rounds; shell tree's run.sh beyond the brief). Next: the phone commands from an empty folder in the scratchpad (kit download, sums, worktrees, builds), then findings.md.
2026-12-25 19:00 UTC: claimed. Next: the brief.

## Result

Done, no blocker. **Ready to merge: `claude/app-shell-phone-cell`, `273c00677`** (PR 844, draft; not merged). Findings: `docs/queue/KEPT-RELAY-AT-LAUNCH-REVIEW/findings.md` (2211d8869).
* Checked: the diff `4eab079c3..273c00677` holds only the relay extra, `run.sh`'s stop, the workflow's patch and mutant steps, docs and rows. Run 51823578306's rows read: both page-kept rows `relay ws://127.0.0.1:47100/`, 6 of 6 exact, the mutant stopped with no row. CI gate green on `400bb0c6a` and on the tip (51830724865); merged onto `claude/release-v0` in a scratch tree, the line docs are in size, the comment budget passes and the link check has the base's 3 unresolved (the local gate not run: no wasm prerequisites here).
* The kit's APKs read (*measured*, strings): both kept APKs carry `ws://192.0.2.1:47100/` and the extra `relay`, no `10.0.2.2`. The shell APKs still name `10.0.2.2` but never build a `Carrier`. No other emulator- or runner-only address in any APK.
* The phone commands followed word by word from an empty folder: fresh clone, kit download, `sha256sum -c` (0 failures), both worktrees, all four builds exit 0. `run.sh` stops at its first `adb` call, where the phone is needed.
* M1 (wording, but before A3): the commands say "this branch at the cell's commit" without naming it. A laptop at an older commit runs the old `run.sh`. That script gives no extra and has no stop, so with the new kit every page-kept visit ends inexact (*derived*). Name `273c00677`. m1: the stop guards only the first page-kept visit (its grep is cumulative). m2: the shell's own tree and its `run.sh` changed beyond the brief, and no run here drives that carrier route. n1: a stale header. All go to the row that gathers minors.
For the owner, in plain words: the fix works. The rebuilt test app reaches its relay only when the script tells it the address, and when it can't, the script stops at once instead of writing an empty result. I downloaded the new kit and followed the phone instructions step by step up to the point where a phone is needed, and everything built and checked out. One thing matters before sitting A3: the laptop must update to this branch's commit 273c00677 before starting. Older scripts don't pass the address, so the new app would fail every visit without saying why.
