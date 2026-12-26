# UNDER-PAGE-WHOLE-ACCEPT-CLOSE-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/under-page-whole-accept-close` at `bc057cb25`
(PR 995, into `claude/under-page-whole-fix-3` `797112c8f`), 2026-12-26.

## By reading (`lab/app-painter/src/whole.rs`, `serve`, at `bc057cb25`)

Every way a session ends, and the wait its next dial takes:

| Series | End | Wait before the next dial |
| --- | --- | --- |
| view | dial fails, or its first `fill`/asks fail (`opened` is `Err`) | 1 s: `view_wait = REDIAL_WAIT` is set after every dial, before the `match` |
| view | an ask fails (`Ask::View` arm), `next()` errs or ends | 1 s, unless a frame landed on that session since its dial (`Event::Frame` arm sets zero) |
| view | `Event::Refused` only | nothing landed, so still 1 s at its end |
| exact | dial or first asks fail | 1 s at the next lossless ask (`exact_wait = REDIAL_WAIT` after every dial; the frames asked are failed, as before) |
| exact | an ask fails, `next()` errs or ends | 1 s unless a frame landed (`Event::Frame` arm sets zero) |
| both | network change | zero, both waits, the dials aborted (the brief's exception) |

So every end of a session that landed nothing waits 1 s before its next dial; the only zero after such an end is a
network change, as the brief's option (1) names. No new state but `exact_wait`; the `Ok`/`Err` pair of waits is gone.
The comment at `whole.rs` 323 and the const's doc state this and are true. Option (1), the simplest the brief names,
was built; nothing simpler found (the wait is set at one place per dial, reset at one place per landing).

The product's server is the one in the visit: `series-server` is `server/`'s binary; a raw QUIC session under `--root`
is refused with a close after the accept (`server/src/transport/server.rs` `serve_raw`), the path F1 named.

## Recomputed from the committed rows (`android-accept-close-run-51957149569-2fd45af2b/`)

`verdict.refused` rerun on `rows.jsonl`, equal to the committed `verdict.json`; every committed state matches:

| round | visit | dials ≤ 10 s | all dials | ends | failed dials | landed | gaps between dials, ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | refused | 10 | 12 | 12 | 0 | 0 | 1 004–1 007, first at 14 |
| 2 | refused | 10 | 12 | 12 | 0 | 0 | 1 004–1 043, first at 5 |
| 3 | refused | 10 | 12 | 12 | 0 | 0 | 1 004–1 013, first at 21 |
| 1 | wait-on-writes (mutant) | 2 037 | 2 377 | 2 376 | 0 | 0 | 2.5 min, 4.6 median, 12.1 at p99, 94.8 max |

Every dial was the close-after-the-first-writes path (`view ended`, no `view dial failed`), so the fix's path was taken.
The protocol was pushed at `0d3521e92` before the counted run at `2fd45af2b` (its parent with the workflow only).

## Minors (for the gathering row)

* **m1.** The evidence's Results table says the mutant's dials were "2–10 ms apart"; recomputed, 27 of 2 036 gaps exceed
  10 ms (max 94.8 ms); median 4.6 ms. "median 4.6 ms, 2.5 to 95" would be true.
* **m2.** The exact series' wait is by reading only (no visit refuses the exact series; the row says so). Behaviour change
  not named in the evidence: a lossless press after an exact dial that failed, or after the exact series changed while
  its last session landed nothing, now waits 1 s before its dial (before: at once). Inside the brief's "the exact series
  gets the same wait"; worth a clause in *The way*.
* **m3.** `cargo check` of `lab/app-painter` stops here at a prerequisite (no `libdecode.so`; `ingest/tools.sh` not run,
  it installs); the crate's build is CI's (the rerun below).

## Mutants rerun (*measured*, behaviour only)

CI 51962756761 on `claude/under-page-whole-accept-close-fix-review` `61f014bff` (the row's workflow copied with only its
name, branch and artifact changed; the code `bc057cb25`'s). Fixtures as the row's: one Android 36 emulator on a standard
Linux runner, loopback servers, the 56-frame demo series, 3 rounds; a runner's times, never a phone's. The job ended
failed on the verdict's exit, as every run of this chain. `verdict.py` rerun on the artifact: every state equal to CI's.
Rows: `docs/native/evidence/under-page-whole/android-accept-close-review-51962756761-61f014bff/` at `a054ddf63`.

| round | visit | dials <= 10 s | all dials | ends | failed dials | landed | gaps, ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | refused | 10 | 12 | 12 | 0 | 0 | 1 005-1 007, first at 15 |
| 2 | refused | 10 | 12 | 12 | 0 | 0 | 1 005-1 022, first at 12 |
| 3 | refused | 10 | 12 | 12 | 0 | 0 | 1 004-1 006, first at 9 |
| 1 | wait-on-writes (mutant) | 1 770 | 1 997 | 1 997 | 0 | 0 | 3-79 |

Others: whole, on-demand, change, exact-down 3 of 3; opaque, drop killed; ended FAILED 3 of 3, unwired and dead-ask
SURVIVED, as the row's run and every earlier one. **dial-awaited SURVIVED** (longest step 1 008 ms; the row's run killed
it at 30 076 ms): the chance kill found by `UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX-REVIEW` B1 and closed by
`UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX-2` on `claude/under-page-whole-dial-aside` `4c51f7292`, which is not under this chain
(`797112c8f` predates it). Not this change's: the change adds only a wait to the exact dial, which lengthens the
mutant's held loop, never shortens it. No fix row: it closes when the chain is merged onto the dial-aside tip.

* **m4.** A trial merge of `bc057cb25` onto `claude/under-page-whole-dial-aside` `4c51f7292`: `whole.rs` merges clean;
  `verdict.py` and `whole.sh` conflict (both add a mutant to the same lines: mechanical, keep both), and the three docs
  as the earlier review found. For whoever merges the chain.

## Verdict

No blocker. The fix does what F1 asked, by reading (every end of a session that landed nothing waits 1 s; only a
network change dials at once) and measured twice (10 dials in 10 s, 6 rounds of 6; the mutant killed twice, 2 037 and
1 770). Ready to merge: `claude/under-page-whole-accept-close`, `bc057cb25` (PR 995, into
`claude/under-page-whole-fix-3`), not merged by this row. m1-m4 for the gathering row.
