# FILL-WRITTEN-ONCE-REVIEW: findings

Blind review of `claude/fill-written-once` at `de4f1f7bc` (draft PR 667 into `claude/sent-bytes-fix`, base `56e6a4ddd`,
which has not moved), 2026-12-22, by a session that wrote none of it. Nothing merged, nothing pushed to the branch.

## Verdict

**Fix rows, not ready to merge:** B1 (a late `fill_ended` ends the next run on the client and has the server write its frames
in flight again) and M1 (the proposal's clause on clients that do not read the message is wrong for a WASM page loaded
before the change). Both are small; FILL-WRITTEN-ONCE-FIX and its review are appended. The measurement holds as written.

## Blocker

**B1. A `fill_ended` for an earlier run, arriving after the next run was issued, is taken as the next run's (read, then
reproduced in the downloader's fake).** The session hands every `fill_ended` to the fill armed *now*
(`frame-session.ts` `onControl`: `this.fill?.onEnded`; the WASM's `pump_control` the same), and the downloader's
`unwritten(next, to)` treats the current run as the one ended whenever `filling` is set, without checking that the message
names that run. A run whose last frame an ask took and whose other frames landed has ended without a message on the
client ("a run whose every frame landed, or whose last frame an ask took, has ended without one", `docs/WIRE.md`
§Proposed), so the next want issues its run at once; the server's `fill_ended` for the old run, written before the asked
frame, is still owed if the control stream's packet is late (QUIC: control and media are different streams). When it lands,
`unwritten` forgets the new run's frames from `next` and re-issues them as a run: on the server that `stream_frames` ends
the running fill, and every frame it had in flight is written again — the defect this change removes.
*Reproduced* (`late-fill-ended.patch` here, a test added to `client/transport/downloader.test.mjs` on `de4f1f7bc`): run
0–7, ask 7, frames 0–6 land, ask 7 lands, want 10–17 → run 10–17, frames 10–11 land, then `fill_ended(7, 7)`: the runs
become `[[0,7],[10,17],[12,17]]`. The test fails on `de4f1f7bc`. *Reach* (theory): it needs the control message to arrive
after the ask's frame and the next want; not seen in the 240 counted visits (WT's share 0.000 on all 40 jump visits). The
WIRE text names a late `fill_ended` as theory and says "they are asked again and cross twice" — true, but the cost is the
next run's in flight, not only the ended run's, and a guard removes it.
*Fix (simplest):* the run's handler acts on the wanted set only when the message names its run (`to` equals the run's `to`
and `next` lies in its range); a stale one still forgets the ended frames it names. The probe kept as a test, failing
without the guard.

## Major

**M1. "A page loaded before the change ignores the message and pays the duplicate, as today" holds for the TypeScript
client only (read and probed).** A WASM page loaded before the change decodes control messages into the old `FodMsg`,
which has no `fill_ended`; `decode_fod_msg` of an op the build lacks returns `Err("deserialize FodMsg")` (probe on `fod` at
`de4f1f7bc`, not kept), and `pump_control` at `56e6a4ddd` does `Err(_) => break`: after its first jump mid-fill that page reads
no `frame_error` for the rest of the session, so a refused ask waits for its timeout. The WASM client is opt-in
(`client/viewer/head.js`, default `ts`). The native client before the change ends its session on the message (the clause
says so). *Fix:* the clause says what each client before the change does; whether a server update needs those clients gone
is the owner's call (below).

## Minor

* **m1.** The native client's `FodMsg::FillEnded { .. } => continue` (`client/native/src/transport.rs`) has no test: with the
  line deleted, `cargo test -p native-client` passes 16/16. A test that a `fill_ended` on control leaves the session up.
* **m2.** The WASM change is compiled nowhere: neither container has `wasm-pack` or the `wasm32` target, `run_wire.sh`'s
  WASM parts fail here on the missing `pkg/`, and no CI gate ran on the branch (`gate.yml` runs on `claude/release-*`; this
  review's push of `de4f1f7bc` to `claude/release-fill-written-once` was refused by the session's auto mode). The merged
  tree's gate is owed before any merge.
* **m3.** The run measures the ask path only (the rig's jump asks 40 while the want stays 0–15, page §3); the path a moving
  want takes (`serveWant`'s ended run, `stopFrames`, `ended.delete(head)`) is covered by the downloader tests alone. A scope
  line, not a defect.

## Cleared (each rerun or read here)

* **The page before the run.** The page at `92cdcfbb1` (pushed 20:07:36 UTC) before counted run 51159746210 (created 20:18:00
  UTC at `48002a354`, `once-plan.json` naming `page: 92cdcfbb1`); the page unchanged between them; no product code changed after
  `48002a354` (`git diff 48002a354 de4f1f7bc -- server client common` empty). WT0 is `client/` at `56e6a4ddd`, the base's tip.
* **The rows recomputed** from `lab/sent-bytes/once-rows/counted/c{40,150}-run-{1,2}.jsonl` (240 visits, no failure): every
  median of §8's table (share, BJ, J, JF, F, CPU) equal; the round-paired ratios run 1 / run 2 equal for F, J, JF, BJ, F0;
  the 60 `aa/*.aa.json` series of those metrics equal to the rows; `aa_rule.py --bar 0.05 --confirm` gives §8's words.
  The share also from the server's per-frame bytes (Σ frames − needed) ÷ needed: the same 0.294 / 0.235–0.265 / 0.000.
* **Against WIRE.md's other clauses.** A refusal: `Step::FillEnded` before `Step::Refuse` (planner test, its mutant fails).
  A resumed or recycled session: `retire` forgets every ended frame, `serveWant` after the redial asks them. A stopped stream:
  the planner moves `next` past a frame once it serves it, so a stopped one lies before `next`. EndSession and a failed read
  send none (mutant: `end_session_during_a_fill_ends_the_session` fails). The WebSocket path through the same `Link::control`.
* **Tests and mutants redone.** `cargo test -p series-server` 174 + 8 + 1 + 5 pass, `-p fod` 7, `-p native-client` 16;
  planner mutants (no `FillEnded`; `next` off by one; `FillEnded` on EndSession) each fail tests. `downloader.test.mjs` passes;
  five mutants of `unwritten`, `arrived`'s `filling`, `issueFill`'s guard each fail it. TS session: `fill_ended` dispatch
  removed → `fill_ended: the fill hears 3..=9 unwritten ([])` fails. `dist/session.js` rebuilt to its pin.
  `run_wire.sh`: ts, ws, downloader, downloader-ws 3/3 each; WASM not run (m2). `window.test.mjs` passes; comment budget ok.
* **Nothing outside the brief.** `summary.py --ref` (lab, for WT0 as reference), `resume()` going on while the want's order
  is unserved and `serveWant` after a redial (both follow from forgetting ended frames on retirement), the docs' lines.

## For the owner

Decide whether a server that sends `fill_ended` may meet clients built before it: a cached WASM page stops reading refusals
after its first jump, and a native client before it ends its session (M1). The TypeScript page, the default, is unaffected.
