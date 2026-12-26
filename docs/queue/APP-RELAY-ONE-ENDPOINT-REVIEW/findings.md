# APP-RELAY-ONE-ENDPOINT-REVIEW, 2026-12-26 (blind; the reviewer wrote none of the work)

Reviewed: PR 1001, `claude/app-relay-one-endpoint` at `7268ee38d`, against the brief, its plan and §Reviews of
`docs/queue-measure-2026-12-22.md`. Fixtures: this container (Linux, root, loopback, 4 cores) for the reruns; the CI runs
are read, not rerun.

## The brief's three checks

1. **One way to dial is left.** *Read.* In `lab/loopback-relay/src/lib.rs` the relay's endpoint is made only by
   `native_client::transport::endpoint(addr)`, at start and in `network_changed`; `new_endpoint` and its
   `quinn::Endpoint::client` are gone. The other `Endpoint::client` in `lab/` (`lab/page-relay`) is another crate,
   untouched by this branch. Holds.
2. **Both studies' checks ran on the joined relay.** *Read and recomputed.* The page's predictions E1 to E4 were pushed
   at `21e2436b6` (14:52:24 UTC) and run 51964006947 ran on that commit (created 14:52:37); the A/B was pre-registered in
   `087853a50` and run 51968441799 ran on it. From the committed rows: Android 21 visits, fills 56 of 56 and on-demand
   3 of 3 exact, 0 inexact, each round; the iPhone page kept whole 18 visits, the same, the loss read before `active`
   by 0.455, 0.264 and 0.585 s (the page's 0.26 to 0.59); the iOS scheme link 18.6 56/56 both visits, 26.2 first 52/56
   then 56. The A/B's seeds give native, client; client, native (recomputed), matching the rows' start times; all four
   arms 56 of 56 first and second visit, the return's ask painted, one `no QUIC answer in 1s` on the second visit of
   `ab-1-client` and of `ab-2-native` (relay logs). The arm is the only change (`sed` and an appended `fn endpoint`,
   the job checks one file changed). *Rerun here:* `relay_checks.sh` 10 of 10 on the joined relay; its five mutants
   redone, each fails exactly the checks the page names (key-unchecked: key-none, key-wrong; no-deadline: the three
   udp-dropped; no-memory: udp-dropped-2, asked-once; no-keep-alive: quiet-session-held; loss-not-read:
   lost-ends-the-session); `only_a_new_network_rebinds_the_endpoint` passes and fails with `network_changed` rebinding
   always; `the_client_socket_holds_what_chromium_s_does` passes and fails with the buffer not set. Holds.
3. **No earlier number restated as the joined relay's.** Two, both minors below (m1, m2); neither moves the verdict.

Also: scratch merge onto `claude/app-studies-gather` (`789a547ae`) is clean; line docs within 12 288 bytes
(`docs/lines/app.md` 12 209). Nothing outside the brief beyond `--key` for `link-total-cost`'s kit, which the join
needs (the keyed relay would refuse the kit's bare `ws_url`), named on the page as not run.

The page's receive-buffer row says "capped at `rmem_max`", Linux's rule. Checked for Darwin, since an iPhone refusing the
option would stop the relay starting: XNU `bsd/kern/uipc_socket2.c` (main, `f6217f89`), `sbreserve`, verbatim:
`if (cc > sb_max) { ... cc = sb_max; }`. Darwin caps too (*sourced*); no finding.

## Minors (no fix row; gathered at the end, per §Rules of this file)

* **m1.** `docs/app/README.md` line 88, "fixed, 56 of 56 exact on iOS 18.6 and 26.2", is run 51932889018's at
  `301cc59e1`, the parent relay; on the joined relay 26.2's first scheme visit was 52 of 56 once, then 56 in four A/B
  visits. Name the run, or add the joined relay's.
* **m2.** `docs/app/evidence/page-whole-android.md` §One endpoint's results, E3 row, and the row's Result say
  `relay_checks.sh` "9 of 9"; the committed rows (`here/relay-checks.jsonl`, the runner's
  `android/relay-host/relay-checks.jsonl`) and the rerun here hold 10 checks, 10 passing (`lost-ends-the-session`
  came with PR 974/989). 9 is the count before the join.
* **m3** (*theory*, not measured). `network_changed` now wakes the sessions (`send_if_modified`) before it swaps the
  endpoint; before the join it swapped first. A page re-dial landing between the two would leave from the old socket,
  against the doc comment "the next dial leaves from a new socket". The window is one socket bind against a page's
  round trip, so it is very unlikely; the simpler order is to compare the network first, rebind, then send.
* **m4.** Every A/B row's `round` field reads 1; the round is the directory's (`ab-<round>-<arm>`), as
  `page-whole-iphone.md` already says of its own rows. One clause on the page.

## Verdict

No blocker. ready to merge: claude/app-relay-one-endpoint, 7268ee38d
