# UNDER-PAGE-WHOLE-RESTART-UNHEARD-FIX-REVIEW: findings (2026-12-26)

Blind review, by §Reviews of `docs/queue-measure-2026-12-22.md`. Under review: PR 956, `claude/under-page-whole-restart-unheard`
at `b572631a6`, the fix range `adeaf2ea9..b572631a6`, against the brief of UNDER-PAGE-WHOLE-RESTART-UNHEARD-FIX. Not merged.

## Checks

**Page before run.** The gap protocol is `9429c7644` (committed 10:17:52 UTC). CI 51933695989 ran on `816e522ac`, which has
`9429c7644` as its parent. The API gives the run's `created_at` as 10:18:56 UTC. The protocol's text has not changed since
that commit. Pass.

**B1 per process, recomputed from the rows.** The inputs were `verdict.json` (`checks.restart`: `endAtMs`, `upAtMs`,
`heardMs`, `fillMs`), `host/view.ended.out` and `host/view.out` (each `# process` header, then the `sending stateless reset`
and `ignoring` lines). Every cell of the page's gap table reproduces:

| round | arm | gap (up − end) | heard after up | fill from end | reset after the process start | ignored |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | killed-gap | 2255 ms | 105 ms | 3.63 s | 316 ms | 1 |
| 1 | killed | 270 ms | (before up) | 1.82 s | 98 ms | 1 |
| 2 | killed | 249 ms | (before up) | 0.48 s | 71 ms | 3 |
| 2 | killed-gap | 2260 ms | 641 ms | 3.56 s | 853 ms | 1 |
| 3 | killed-gap | 2261 ms | 235 ms | 3.21 s | 468 ms | 1 |
| 3 | killed | 284 ms | (before up) | 1.64 s | 31 ms | 2 |

The logs hold no `invalid CID`. In every gap round, a packet reached the new process 0.3 to 0.9 s after it started. B1
asked whether a restart with a gap leaves the 30 s. These rows answer it, per process: it does not, in 3 of 3 rounds.
The case the rows do not reach is a client with nothing unacknowledged. The page names that case. QUIET-CLIENT-AT-RESTART
and its review carry it. Pass.

**The mutant redone** (this container, Linux loopback, `b572631a6`):

- `cargo test -q -p series-server -p native-client`: all green.
- With `keep-alive.patch` applied, `a_quiet_session_is_reset_by_a_server_restarted_after_a_gap` passed 3 of 3 (2.9 to 3.0 s).
- With the `keep_alive_interval` line removed, the test failed 3 of 3: "the quiet session outlived the new server's start by 5.0015–5.0027 s".
- `lab/viewer-shell/whole/unkeyed.patch` applied: `a_restarted_server_resets_its_predecessors_session` fails (panic at `transport.rs:405`).

These match the page's `keep-alive-local-2026-12-26.txt`. Pass.

**Nothing else changed.** The range touches the workflow's `VISITS`, `whole.sh` (a fresh server for each visit when
`VISITS` is set, the `# process` headers, the 2 s gap, `serverUpMs`) and `verdict.py` (the `restart` check timed from
`serverUpMs`, which falls back to `serverEndMs` so the earlier run scores the same). It also adds the page, the rows, the
patch and its local log, one line of `docs/transport/design.md` and one line of `docs/lines/native.md`. Nothing under
`server/` or `client/` changes. The keep-alive is a patch, not applied. Within the brief. `comment_budget.sh` ok. Pass.

**The simpler form.** The gap arm is one `sleep 2` on top of the existing `killed` arm. No simpler form was found.

## Minors (no fix row; §Rules of this file)

- **m1, the prediction called refuted.** The page's Verdict and the fix's Result say the prediction is "refuted for this
  arm". The pre-registered protocol (`9429c7644`) defines refuted as "passes 3 of 3 with a packet reaching each new server
  *and no ask in flight*". The run did not show "no ask in flight". Its own *theory* line says the opposite: something
  unacknowledged, probably an ask or a credit update, was being probed. The rows fit the prediction's pass branch ("passes
  only in a round where an ask was still in flight"). Corrected reading: the decision's *yes* holds (3 of 3 ended at once),
  and the prediction is *not refuted*, because its holding case was not produced in 3 rounds. The decision is unchanged.
  The sentence should be corrected in place.
- **m2, the line doc size (pre-existing).** `docs/lines/release.md` is 12 676 bytes, over the 12 288 limit. It is already
  that size on the base `claude/under-page-whole-fix-2` (`e94159f0c`). It is 12 262 bytes on `claude/release-v0`. Not this
  PR's to fix.
- **n1, the check's clock.** `serverUpMs` is read after the new server's `ready` line, up to about 0.3 s late. That
  loosens `restart`'s 1 s bound by up to 0.3 s. The worst gap round (0.64 s) stays inside the bound either way.

Observation, not a finding: the emulator's loopback lost up to a third of the packets of one redialled session
(`sent=2746 lost=906`). The run measures behaviour only, so this does not affect the verdict.

## Not run

`scripts/gate.sh` was not run here. CI's gate does not run on PR 956, because its base is `claude/under-page-whole-fix-2`,
not `claude/release-v0`.

ready to merge: claude/under-page-whole-restart-unheard, b572631a6 (into claude/under-page-whole-fix-2, as its row allows; m1 gathered with the minors)
