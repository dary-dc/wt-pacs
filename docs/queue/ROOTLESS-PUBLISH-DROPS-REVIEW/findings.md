# ROOTLESS-PUBLISH-DROPS-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/rootless-publish` at `110ba2809`, draft PR 608 into
`claude/release-v0`, by `docs/queue-measure-2026-12-22.md` §Reviews. 2026-12-22, by the session `TVrWC2Ra`.

## Verdict

**Ready to merge: `claude/rootless-publish`, `110ba2809`.** No blocker. Two major findings (M1 procedure, M2 scope) and
four minor ones, none of which moves the verdict; the minor fixes are one-line docs edits, left for whoever next touches
the page or for the merging row.

## The checks (each rerun here)

1. **Pushed before the first counted run: yes.** The protocol `2c1f3589b` (00:16:41 UTC) and its amendment `1fc1dd538`
   (00:27:59) precede the counted run, workflow run `50935241662` on `1fc1dd538`, created 00:28:05, job 00:28:08–00:33:13.
   The amendment came after the smoke run (`50933388215` on `67c11f5aa`), added two readings and changed no rule or
   prediction (diffed).
2. **The rows are what the page says: yes.** The run's artifact (`network-mode-rows`, id 17495821413), downloaded here, is
   byte-identical to `lab/network-mode/rows/counted/{env.txt,rows.jsonl,server.log}`. 168 rows, 144 counted, 18 per
   (arm, controller, link) cell, no error row, 92 of 92 frames identical in every load. The job log shows `/usr/bin/pasta`
   found (nothing installed) and the full flag set refused at `setrlimit RLIMIT_MEMLOCK`.
3. **The numbers recompute: yes, but m1, m4.** An independent script (`recompute.py`, output `recompute-output.txt`
   beside this file) reproduces every cell of the Results table (medians, ranges, tap drops 1 980 and 3 062, lost 6 801 /
   13 048 / 13 638 / 50 923, netem 50 923, pasta medians 0.40 / 0.57 / 0.20 / 0.20, maximum 0.67, runner idle minimum
   0.568), the matched counts (7, 7, 18, 18 of 18) and ratios (0.974, 0.999, 1.157, 2.206), the load-by-load identity
   lost = tap drops + client `RcvbufErrors` on every rootless `open` load (no exception), 13 048 / 545 = 23.9, the `wifi`
   `cubic-restart` loss 2 827–2 831 equal to the netem drops in every load, ~1 492 congestion events a fill, RTT 340 ms
   against 102 ms. `summary.py` on the rows prints the same.
4. **The claim stays inside the fixtures: on the page yes; on `design.md` short of it (M2).**
5. **An arm below its best: not shown for either, one open (M2).** Same image, entrypoint, flags and seccomp profile in
   both arms; neither had `--cpus 2`, `memlock` or `nofile`; the Williams order held (`order.py`, 4 units, period 4).
6. **The CI rules of the queue file: kept.** A new workflow, its own branch's push only (path `ask.json`),
   `permissions: contents: read`, no secret, actions pinned by commit, no existing workflow changed.
7. **Nothing outside the brief changed: yes.** 16 files: the page, the harness and workflow, the rows, the T7 lines in
   `docs/transport/design.md`, `network-mode.md`'s status line, `lab/README.md`'s index line, `docs/lines/transport.md`.
   No product code; comment budget ok; no queue-row name added to `docs/`; authors as `CLAUDE.md` names, no trailer; the
   branch is 0 commits behind `claude/release-v0`. The simpler form: none seen; `run.py` and `summary.py` are as small as
   the readings allow.

**Gate**: `scripts/gate.sh --quick --no-browser --brief` stops in this container at its prerequisite
`client/transport/wasm/pkg/transport_wasm_bg.wasm` (building it needs a tool this container lacks; not installed, by the
procedure's rule), as it did for the writer; log `gate.log` beside this file. No CI check ran on `110ba2809`. The change
touches no product code; the comment budget, the one gate step that reads its files, passes.

## Findings

**M1 (procedure, not a blocker).** `network-mode.md` §6 asks for the check "written by a session that will not run it",
and `CLAUDE.md` §Measurement for a protocol pre-registered by "a session that builds nothing"; the page's protocol is
"pre-registered ... by the session that runs it". Why it does not block: the outcome that decided (A, any tap drop in a
counted rootless load) is §6's own rule, in `network-mode.md` since `a7a6e2d02` (2026-12-09), written before this row existed; the running session's own thresholds
(B's 15 of 18 and 1.05) decided nothing, since A held. The page should say so in one line.

**M2 (scope, not a blocker).** The verdict's scope sentence and `design.md`'s Decided row and T7 row give the drop rate
without the software it was measured on: pasta from passt `0.0~git20240220.1e6f92b`, podman 4.9.3 (both in the page's
Fixtures only), while `network-mode.md`'s theory cites passt source at commit `7380393`, not shown to be the same code.
The drop is the kernel's tun ring (`TUN_READQ_SIZE`, 500 frames) filling when pasta reads too slowly (**sourced** in
`network-mode.md` §2), so how fast pasta drains it is the part a newer passt could change (**theory**, this review). The
rootless arm lost, and the loser was not re-checked against its implementation (`CLAUDE.md` §Measurement). It does not
block because the decision keeps the deploy as it was (host networking, the owner's 2026-12-01 choice) and the run
shows a cost, not a benefit, on the arm that would change it. Fix (docs, one clause each): name "pasta 2024-02-20,
podman 4.9.3, one runner" in the verdict's scope and in `design.md`'s Decided row; add "a current passt" to T7's
*what would decide* column, owed only if a rootless deploy is ever proposed.

**m1.** The page: "Every rootless load's tap counted 19 073–19 081 datagrams on `wifi`". Under `bbr` the counts are
16 275–16 305; under `cubic-restart` 19 072–19 081. The point it makes (the splice bypass was not taken) holds for both.

**m2.** `lab/network-mode/rows/counted/server.log` holds one line, `Error: no container with name or ID
"network-mode-server" found`: `run.py` removes the container before the workflow's `podman logs` step. The page calls it
"the last server's log". Keep the last container or drop the claim.

**m3.** "`--cpus 2` and the `memlock`/`nofile` limits were refused": the log shows the whole set refused at
`RLIMIT_MEMLOCK`; `--cpus 2` and `nofile` were never tried alone.

**m4.** "0.8–2.9 Gbit/s" is **derived** (23.0 MB over the fill time) but not labelled so; the highest tap-drop load is
2.98 Gbit/s, so "0.8–3.0".

## Fixtures and limits of this review

Read and recomputed from the committed rows and the run's own artifact and job log; nothing rerun on a runner. Checks
of the theory (M2) are from the page's and `network-mode.md`'s quotes, not from passt's source.

## For the owner, in plain words

The measurement is sound: the published raw data is exactly what the test machine produced, the plan was written down
before the counted run, and every number on the page comes out the same when recomputed independently. Two cautions,
neither stopping the merge: the plan was written by the same session that ran it, though the rule that decided the
answer was written earlier by someone else; and the test used a two-year-old version of the packet-forwarding helper,
so "the helper drops packets at high speed" is shown for that version only. Your earlier choice, host networking, stands.
No decision is needed from you.
