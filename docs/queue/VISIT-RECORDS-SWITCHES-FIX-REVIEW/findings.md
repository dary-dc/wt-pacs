# VISIT-RECORDS-SWITCHES-FIX-REVIEW: findings

Blind review (`docs/queue-measure-2026-12-22.md` §Reviews) of `claude/visit-records-switches` at `11a9709bf` (draft PR 798 into
`claude/release-v0`, whose tip is still `8d8f81d40`), against `docs/queue/VISIT-RECORDS-SWITCHES-REVIEW/findings.md` at the reviewed
`9f7241182`, by a session that wrote none of it. 2026-12-24.

## Checked

* **B1 closed** (*measured*, this container, node): `client/view/view-worker.js`'s `connectExact` no longer passes `onEnded`; ADR §8 says
  the exact series' session is not recorded and why. `view-worker.test.mjs` 5/5. Mutants: the exact client's `onEnded` restored fails the
  new test (`2 !== 1`); the view's `onEnded` dropped fails it too (4/5). `downloader.test.mjs` ok, `telemetry.test.mjs` 17 pass.
* **m1** (the `!resuming` guard dropped): `sessionEnded`'s per-session dedupe removed fails `downloader.test.mjs` ("one end, its code and
  not its words": two `ended`), so the dedupe that now carries the guard's job is tested. **m2 to m5** done as the findings word them.
* **The pair round's rows are what §7 says.** Linux: `lab/visit-report/rows/breaks/2026-12-24-pair.txt` has fix, bug, bug, fix, fix, bug;
  fix one owed `silent` break 3 of 3, bug two 3 of 3, the second 4.565, 4.572, 4.571 s later ("4.6 s" holds), both waits ending at the same
  paint. macOS: both runs' committed `rows.jsonl`, `breaks.txt`, `server*.log`, `where.txt` equal the Actions artifacts byte for byte
  (17739827372, 17740392251); `breaks_summary.py` reproduces both `breaks.txt`; run 51516668722's +0.11 s and 4 182 ms recomputed
  (cut + 0.11 + 4.182 = painted 4.292 s).
* **Pre-registered**: §7's macOS rule pushed at `8964d0f0e` (04:49:47 UTC) before run 51515833505 (05:13:56) and the rerun 51516668722
  (05:19:35); the rerun changed the rig (G 8 to G 1), not the rule; the miss is reported.
* **Nothing else changed**: past B1 and m1 to m5, only the pair round's tools (`pair.py`, `run.sh` PAIR=1, `drive.py --pair`, a new
  push-only workflow with `contents: read`, no secret, actions pinned by commit as the repository's others are, `breaks_summary.py`'s
  one-break rule), its rows, §7, the ADR's link fixed for `check_links.py`, the line doc.
* **CI's gate** on `claude/release-visit-records-switches`: run 51517491853 at the tip `11a9709bf`: product, deploy, parts green (lab
  skipped by the parts filter); run 51514416461 at `55c1e2ff1`: product, lab, deploy green. Since then only §7, `pair.py` and rows changed;
  `pair.py` compiles and the comment budget holds on the merged tree.
* **Merged tree** (release-v0 + branch, `--no-ff`, no conflict): every line doc within 12 288 bytes (`client.md` 12 288); the local gate
  stops at its prerequisite, the WASM client not built in this container (`gate.log`), as the author's and the first review's did.

## Minors (wording, no fix row: the file's rule on doc-only minors)

* **m1.** §7 says of run 51515833505 that the exact session "met the drop at the second press". Its exact server log shows what run
  51516668722's does: one ask (frame 0, the first press) and one session alive to the run's end; 51516668722's screenshot shows frame 8
  as the AV1 view with the lossless button still offered. Neither macOS round shows the exact session meeting the drop; that sentence is
  theory and should say so.
* **m2.** The Linux A/B (fix against mutant, 3 and 3) landed in the same commit as §7's page, so it was not pre-registered; §7 claims
  pre-registration for the macOS round only, which holds. Say it of the Linux rows in one clause.
* **n1.** The macOS rig cannot make the exact session meet the drop (the second press's ask never reached the exact server in either run).
  Not needed for B1: the unit test and the Linux A/B show it. A later round wanting it needs an exact frame owed at the cut.

## Verdict

No blocker. Ready to merge: `claude/visit-records-switches`, `11a9709bf` (PR 798).
