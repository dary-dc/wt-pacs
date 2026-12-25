state: done
started: 2026-12-25 20:13 UTC
heartbeat: 2026-12-25 20:19 UTC
by: mEaXmbhF
outputs: claude/work-ledger docs/queue/LINK-TOTAL-COST-REVIEW/findings.md; fix rows LINK-TOTAL-COST-FIX, -REVIEW; PR 908 not merged

## Plan

Decides: whether `claude/link-total-cost` (PR 908) stands as written, or which fix rows it needs (§Reviews, blind).
1. Order: the protocol commits (4ec2a20e3, 39b9a39d6) against each counted run's start (gh api runs).
2. Rows: the committed raw rows against what the page says each arm reads; every process of an arm in its sum.
3. Recompute: each arm's processor seconds a GiB and its ratio from the raw rows by a script of my own, not `read.py`.
4. Claims inside the fixtures (one emulator, one simulator, ratios only); any arm below its best.
5. Code: `read.py`'s test rerun and a mutant; the ring fix's claim read against the code.
6. Phone kit: `Carrier.kt`'s compiled-in `ws://10.0.2.2:47100/` (the brief's A3) not in the kit's APK; would the dry run fail if it were.
End: "ready to merge: branch, commit" or fix rows appended with their reviews. Not merged (the row's table line).

## Resume

2026-12-25 20:17 UTC: 2026-12-25 20:17 UTC: every arm recomputed from visits.tar.gz by an own script: all match rows.jsonl; findings so far: B1 'UI thread' numbers are UI+CrRendererMain (UI alone port 1.93-2.18, wt 0.06-0.07); m1 run A 1-shared-d0 window starts before the app's first sample (start-up counted, ratio 1.54); m2 read_test misses end-sample mutant; next: gate --quick on the tip, findings, fix row
2026-12-25 20:15 UTC: 2026-12-25 20:15 UTC: plan pushed; protocol before both counted runs (checked); kit: APK keeps ws://10.0.2.2 as fallback only, android.sh passes --es relay ws://127.0.0.1:47100/, CI reader threads read 0.0.1:47100 (checked); next: recompute every arm from visits.tar.gz with an independent script, process coverage, read_test mutant
2026-12-25 20:13 UTC: claimed. Next: the brief.

## Result

Done, blind review of `claude/link-total-cost` at `a2eec047e` (PR 908); not merged. Findings: `docs/queue/LINK-TOTAL-COST-REVIEW/findings.md`.
Holds: the protocol (4ec2a20e3, 39b9a39d6) predates both counted runs (18:29 and 19:15 UTC); every Android and iOS visit recomputed from the committed samples by an own script matches rows.jsonl within 0.01 s a GiB, and the tables' medians and ratios recompute; no process of an arm is left out (app with its network service and GPU, renderers, webview_service, relay; iOS's Shell, WebContent, Networking, GPU, relay); the ring fix reads right; the workflow follows §CI machines.
Phone kit (sitting A, A3): its APK keeps `ws://10.0.2.2:47100/` only as a fallback; the kit's command passes `--es relay ws://127.0.0.1:47100/`, and CI ran that APK with that command (the reader thread is `0.0.1:47100/...` in every port and shared visit). Without the extra, every port and shared visit would have been a miss by name, though the job would have stayed green (m3).
B1: the numbers given for "the app's UI thread" are that thread and the renderer's main thread added together. Taken apart: port 1.93–2.18 s a GiB, shared 2.48–2.63, wt 0.06–0.07. P3 still holds, now about 30× rather than 5×. During a fill the port takes about a seventh to a sixth of the UI thread, not a sixth to a fifth. LINK-CARRIER-OFF-MAIN decides on this metric, and an amendment line under its brief now tells it to read the UI thread alone.
M1: each run's first visit can start its window before the app is first sampled, so its start-up gets counted (run A's 1-shared-d0, 1.54). The medians here move by 0.01 at most, but this would move the phone's median of two rounds. m2: a test gap. m4: the WASM, type-check and contract steps were not run in this container.
Action: LINK-TOTAL-COST-FIX and LINK-TOTAL-COST-FIX-REVIEW appended (from 12-25 21:00). The line doc's correction is in that row; no commit from this review on the branch.
In plain words: the cost numbers are right and the kit will reach the relay on a phone. One label is wrong: the main-thread figure blamed on the app's UI thread also includes the web view's main thread. Once that is split out the port's cost to the UI thread looks sharper, and the next row needs the split.
