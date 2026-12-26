# Does a server restarted on the same port end the sessions its predecessor held?

The question: a view's server ended by SIGTERM in a fill and started again at once on the same port; in 2 of 3 rounds
of a CI rerun (51876047069, the native client in an Android 36 emulator under the release's page) the client never
heard the close, and its session ended only at quinn's 30 s idle timeout (`connection lost: timed out` 30.4 s and
30.0 s after the end; the fill whole at 32.4 s and 32.3 s instead of about 4 s). Why, and what removes the wait? Read,
built and tested 2026-12-26 from `claude/under-page-whole-fix-2` at `e94159f0c`. The series server the lab ran is the
product's own binary (`server/`, `series-server`), so the answer is the product's.

## Sources (read 2026-12-26, quoted verbatim)

quinn-proto 0.11.19 (the lock file's, as `scripts/patch_crate.sh` unpacks it), `src/config/mod.rs`, `EndpointConfig`'s
`Default`, which the server used:

```rust
        let mut reset_key = [0; 64];
        rand::rng().fill_bytes(&mut reset_key);

        Self::new(Arc::new(hmac::Key::new(hmac::HMAC_SHA256, &reset_key)))
```

and `EndpointConfig::new`: `|| -> Box<dyn ConnectionIdGenerator> { Box::<HashedConnectionIdGenerator>::default() }`.
`src/cid_generator.rs`, `HashedConnectionIdGenerator::new`: "Create a generator with a random key"; `from_key`:
"Allows [`validate`](ConnectionIdGenerator::validate) to recognize a consistent set of connection IDs across restarts".

`src/endpoint.rs`, a short-header packet whose connection ID the endpoint does not hold:

```rust
        } else if !event.first_decode.is_initial()
            && self.local_cid_generator.validate(dst_cid).is_err()
        {
            debug!("dropping packet with invalid CID");
            None
```

and only past that check: "If we got this far, we're receiving a seemingly valid packet for an unknown connection. Send
a stateless reset if possible." The client takes a packet as a reset only when its last 16 bytes are the token the
server gave it (`src/connection/mod.rs`, `unprotect_header(…, self.peer_params.stateless_reset_token)`, then
`debug!("got stateless reset")`).

RFC 9000 §10.3.2: "Stateless reset specifically exists to handle the case where state is lost, so this approach is
suboptimal." … "An endpoint that loses state can use the same method to generate a valid stateless reset token. The
connection ID comes from the packet that the endpoint receives."

## The cause

*Theory, from the sources:* every server process drew two keys of its own at start, the connection-ID key and the
reset key. A restarted process therefore drops the old session's packets as `invalid CID` and sends nothing; were the
check passed, its reset would carry a token the client does not hold. Either way only the idle timeout ends the
session. Keeping the reset key alone does not reach the case: the connection-ID check drops the packet first (shown
below, mutant M2).

*Not shown:* why the SIGTERM close itself went unheard in those 2 rounds (round 1 and every round of the run before
heard `server stopping` within 0.2 s). The server's log was empty because its tracing goes to stdout, the `.out` file
the restart truncated; the run below keeps it. A close is one datagram sent once; the old process answers later packets
for at most 250 ms (`run_server`), so a close lost on the path is not repaired. Whatever loses it, a reset is what ends
the session next.

## The fix

`server/src/transport/server.rs` `endpoint_config_from`: both keys derived by HMAC-SHA256 from the TLS private key the
server already loads (`--key-pem`), each under its own label; the connection IDs stay quinn's hashed ones, now from that
key. No new setting. A server restarted with the same key file resets the old session at the client's first packet
that reaches it. *Limits:* a new key file (a certificate renewed with a new key, or a deploy whose servers mint their
own certificate at each start) gives new keys, as before; a client that sends nothing after the end (nothing owed, no
ping) gets no reset and still waits out the idle timeout.

## The restart test (*measured*, behaviour only)

`client/native` `a_restarted_server_resets_its_predecessors_session`: the server on the committed `us_cine_smoke`
fixture on loopback, in its own runtime; one frame filled; the runtime dropped (the process gone, nothing sent, as a lost
close leaves it); a second server on the same port and key file; the held session asks a frame and must end as a reset
within 5 s. This container (Linux, loopback, one run each, 2026-12-26):
[`server-restart/mutants-local-2026-12-26.txt`](server-restart/mutants-local-2026-12-26.txt).

| arm | the held session |
| --- | --- |
| the fix | reset, the test passes |
| M1: `EndpointConfig::default()` (both keys per process) | still open at 5 s: killed |
| M2: the reset key kept, the connection-ID key per process | still open at 5 s: killed |
| M3: the connection-ID key kept, the reset key per process | still open at 5 s: killed |

## Protocol: the restart on the emulator (pre-registered 2026-12-26, before its run)

*Decides* whether the fix ends the view's session at a restart where the page's reader waits, or whether the client
sends nothing to be reset (which leaves the case to a shorter idle timeout while frames are owed, the next option).

*Fixture:* the release's page (`claude/release-v0` `851d5130c`) over the native client in the Android 36 emulator on a
standard Linux runner, both servers on the host's loopback, `dbts_a1`'s AV1 view (56 frames); a runner's times, never a
phone's. Workflow `.github/workflows/under-page-whole-restart-unheard.yml`, `lab/viewer-shell/android/whole.sh` with
`VISITS`, 3 rounds, the four arms in a seeded order each round (`random.Random("restart-<round>")`):

* `restarted`: this branch's server, ended by SIGTERM once the first frame has landed, started again at once.
* `killed`: the same, ended by SIGKILL (no close sent: the lost close made certain).
* `unkeyed-restarted`, `unkeyed-killed`: the same with `lab/viewer-shell/whole/unkeyed.patch` (`EndpointConfig::default()`).

Each arm's server is started fresh before its visit (*corrected 2026-12-26*: `whole.sh` did so only when the binary
changed, so r2 `killed` and r3 `unkeyed-restarted`, `unkeyed-killed` and `restarted` began on the previous visit's
restarted server; each visit still restarted its own, and no end changes). The view's server logs `quinn_proto::endpoint` at debug, every
process's log kept.

*Checks* (`lab/viewer-shell/whole/verdict.py` `restart`): a keyed arm passes a round when the view's session ends within
1 s of the server's end and the fill is whole within 5 s of that end, nothing failed, the view kept. The mutant is killed
when `unkeyed-killed` holds at least one round 25 s or more; `unkeyed-restarted` is reported, not judged (its close is
heard in some rounds, as before).

*Predictions (theory):* `killed` passes 3 of 3 if the client sends a packet within 1 s of the restart (an ask or a probe
for data in flight), and the restarted server's log shows `sending stateless reset`, no `invalid CID`; `unkeyed-killed` holds
3 of 3 about 30 s with `dropping packet with invalid CID` in the log. *Refuted* if `killed` holds: then the client sent
nothing to reset, and the fix does not reach the reader's case on its own.

## Results: the restart on the emulator (*measured*, behaviour only, 2026-12-26)

CI 51887692332 at `8975becde` (the protocol at `ab8209136`, pushed before it), Android 36 emulator (`sdk_gphone64_x86_64`,
SwiftShader) on one standard Linux runner, loopback servers, `dbts_a1`'s 56-frame AV1 view; a runner's times, not a
phone's. Rows, the verdict and every server process's log:
[`server-restart/android-51887692332-8975becde/`](server-restart/android-51887692332-8975becde/). The verdict there is
recomputed from the rows and shots by `verdict.py` at the tip: the run's own counted the restart's informational `held`
flag as a check and failed every keyed round on it (fixed, nothing else changed). The committed `verdict.json` still marks
5 keyed rounds `FAILED`: the check that fails them is `before.step`, the visit fault below, not `restart`, which every
keyed round passes. Times from the server's end, the
view's session end, then the fill whole, all from the page's connect:

| round | `restarted` (keyed, TERM) | `killed` (keyed, KILL) | `unkeyed-restarted` | `unkeyed-killed` |
| --- | --- | --- | --- | --- |
| 1 | close heard 169 ms; fill 4.4 s | reset 145 ms; fill 3.8 s | timed out 30.0 s; fill 32.4 s | timed out 30.0 s; fill 32.3 s |
| 2 | reset 369 ms (the close lost); fill 3.6 s | reset 95 ms; fill 3.0 s | timed out 30.2 s; fill 32.7 s | timed out 29.9 s (the fill whole at 2.2 s, before the end) |
| 3 | close heard 33 ms; fill 4.7 s | reset 47 ms; fill 4.2 s | close heard 8 ms; fill 4.2 s | timed out 30.0 s; fill 32.6 s |

* **The fix**: 6 of 6 keyed rounds ended the view's session within 0.4 s of the server's end and the fill whole within
  3.4 s of it, nothing failed, the view kept. The view read `reset by peer` in all 3 `killed` rounds and in `restarted`
  round 2, whose close was lost as in the rerun; the restarted servers logged `sending stateless reset` 4 times, once for
  each.
* **The mutant**: `unkeyed-killed` held 3 of 3, about 30 s each, and `unkeyed-restarted` 2 of 3 (its close lost in 2
  rounds, as in the rerun). The restarted unkeyed servers logged `dropping packet with invalid CID` 14 times and sent no
  reset. Both mutant arms are killed.
* **Each restarted server, per process** (*measured*, read from `host/view.ended.out` then `host/view.out` by
  `whole.sh`'s start order and the rows' times, 2026-12-26 review):

  | round | arm | the view's session | the restarted server logged |
  | --- | --- | --- | --- |
  | 1 | unkeyed-restarted | timed out 30.0 s (close lost) | nothing: no packet in 30 s |
  | 1 | killed | reset 145 ms | 1 reset, 2 ignored |
  | 1 | unkeyed-killed | timed out 30.0 s | 1 invalid CID, then nothing |
  | 1 | restarted | close heard 169 ms | nothing |
  | 2 | unkeyed-restarted | timed out 30.2 s (close lost) | 12 invalid CID over 19 s, the gaps doubling (probes) |
  | 2 | restarted | reset 369 ms (close lost) | 1 reset, 1 ignored |
  | 2 | killed | reset 95 ms | 1 reset, 3 ignored |
  | 2 | unkeyed-killed | timed out 29.9 s | nothing |
  | 3 | unkeyed-restarted | close heard 8 ms | nothing |
  | 3 | unkeyed-killed | timed out 30.0 s | 1 invalid CID, then nothing |
  | 3 | killed | reset 47 ms | 1 reset, 3 ignored |
  | 3 | restarted | close heard 33 ms | nothing |

  The cause (an old packet dropped under a new key) shows in 3 of the 5 rounds that held. Every reset answered one burst
  of the client's packets 16 to 58 ms after the new process was up, then nothing came; only round 2
  `unkeyed-restarted` kept sending. In round 1 `unkeyed-restarted` no packet reached the new process at all, so a keyed
  server would have had nothing to reset there either (*derived*).
* **Not this fix's**: the page's *step* mark counted more than one `shown` for its one show in 5 of 6 keyed rounds and 2
  unkeyed rounds (5 to 26 answers, `differing` 0 in each). These are the late answers to the page's asking shows that
  [`../../native/evidence/under-page-whole.md`](../../native/evidence/under-page-whole.md) names a visit fault. It
  follows a fast fill, not the restart: `unkeyed-killed` round 2 showed 26 with no redial at all.
* **Still not shown**: why a SIGTERM close goes unheard. Every SIGTERM round logged `shutdown signal received`, so the
  close was attempted. No packet capture says whether it left the host.

**Verdict** (scope: the native client in one Android emulator on loopback, a restart on the same port and key file
with no gap, behaviour not time): the predictions held. A restarted server's packets carried new keys, so the old session was
dropped as an invalid CID and left to quinn's 30 s idle timeout. With both keys taken from the TLS key, the old session
ends at the client's first packet to the restarted server: 47–369 ms here. *Corrected 2026-12-26 (the review's per-process
table above):* this verdict said the session ends so "whether the close is lost or never sent", and that option (2), a
surer close, "is not needed for this case". The rows show less. A reset needs a client packet to answer, and here every
one came within 58 ms of the new process's start. In round 1 `unkeyed-restarted`, a close lost mid-fill, no packet came
in 30 s, and a keyed server could not have reset it either. A restart with a gap is the section below. Option (3), a
shorter idle timeout, stays for what a reset cannot reach: a lost path, or a client that sends nothing.

*For the owner, in plain words:* when the server restarts, a phone that was mid-download used to wait 30 seconds
before it noticed, because the new server process did not recognise the old connection and stayed silent. The server
now derives its connection keys from its certificate's private key, so the new process recognises the old connection
and tells the phone at once that it is over. The phone then reconnects, within half a second here, but only if it sends the new server a
packet; see the gap's section below for when it does not. Nothing is added to configure. This holds while the key file
stays the same across the restart. A server that makes a new certificate at
each start, or a certificate renewed with a new key, behaves as before.

## Protocol: a restart with a gap (pre-registered 2026-12-26, before its run)

*Why:* the run above restarted the server at once, and every reset there answered one burst of the client's packets
16 to 58 ms after the new process was up, then nothing; in round 1 `unkeyed-restarted` no packet reached the new process
in 30 s (the review's per-process table, `claude/work-ledger:docs/queue/UNDER-PAGE-WHOLE-RESTART-UNHEARD-REVIEW/findings.md`).
A deploy or a supervisor restarts with a gap.

*Decides:* with both keys from the TLS key, does the native client's session end at once when the new server comes up
2 s after the old one's end, mid-fill, with no ask after it? *Yes:* the verdict above is kept, the gap in its scope.
*No:* the client sends while a session is open (quinn's keep-alive on the native client's transport, a value under
the idle timeout), with a restart test that has a gap and no ask, its mutant (the setting removed), and these arms rerun.

*Fixture:* as above (the release's page at `851d5130c` over the native client in the Android 36 emulator on one standard
Linux runner, loopback servers, `dbts_a1`'s 56-frame AV1 view; a runner's times, never a phone's), this branch's server
only. `VISITS="killed killed-gap"`, 3 rounds, the two arms in a seeded order each round (`random.Random("restart-<round>")`):

* `killed`: the server ended by SIGKILL once the first frame has landed, started again at once (the run above's arm).
* `killed-gap`: the same, the new server started 2 s after the kill.

Each visit now starts its own fresh server first (the run above did so only when the binary changed); each process's
log opens with a `# process` line naming its visit and start, so the log reads per process.

*Checks* (`verdict.py` `restart`, times from the new server's start, `serverUpMs`): an arm passes a round when the view's
session ends within 1 s of the new server's start and the fill is whole within 5 s of it, nothing failed, the view kept.
Each restarted server's log is read per process: packets received, `sending stateless reset`, `invalid CID`.

*Predictions (theory, RFC 9002 §6.2):* a client with no ack-eliciting packet in flight sends nothing once its server is
gone. So `killed-gap` holds about 30 s in a round where the client's last asks were acknowledged before the kill, and its
new server logs no packet; it passes only in a round where an ask was still in flight, its probes backing off past the
2 s. `killed` passes 3 of 3 as before. *Refuted* if `killed-gap` passes 3 of 3 with a packet reaching each new server
and no ask in flight; then the keep-alive is not needed for this case.

## Results: a restart with a gap (*measured*, behaviour only, 2026-12-26)

CI 51933695989 at `816e522ac` (the protocol at `9429c7644`, pushed before it), the fixture above, this branch's server
only, every visit on its own fresh server. Rows, the verdict and every server process's log, each headed by its
`# process` line: [`server-restart/android-51933695989-816e522ac/`](server-restart/android-51933695989-816e522ac/).
Times on the emulator's clock from the server's end; the new server's start (`serverUpMs`) is read after its `ready`
line, up to about 0.3 s late, so `killed`'s resets land before it.

| round | arm | the view's session | the fill whole | the restarted server logged (host clock, from its start) |
| --- | --- | --- | --- | --- |
| 1 | killed-gap | reset 2.36 s (0.11 s after `serverUpMs`) | 3.63 s | 1 reset, 1 ignored, at 317 ms |
| 1 | killed | reset 111 ms | 1.82 s | 1 reset, 1 ignored, at 99 ms |
| 2 | killed | reset 116 ms | 0.48 s | 1 reset, 3 ignored, at 72 ms |
| 2 | killed-gap | reset 2.90 s (0.64 s after `serverUpMs`) | 3.56 s | 1 reset, 1 ignored, at 854 ms |
| 3 | killed-gap | reset 2.50 s (0.24 s after `serverUpMs`) | 3.21 s | 1 reset, 1 ignored, at 469 ms |
| 3 | killed | reset 103 ms | 1.64 s | 1 reset, 2 ignored, at 31 ms |

* `killed-gap` passed 3 of 3 (`restart`, and every other check). `killed` passed `restart` 3 of 3 and failed
  `before.step` in each, the visit fault named above, so the run's exit is 1.
* No `invalid CID` anywhere: every restarted server reset the old session at the first packet it got.
* *Theory, not shown (no packet capture):* in the gap rounds the client's packet came 0.3 to 0.9 s after the new
  process started. That fits loss-recovery probes backing off (RFC 9002 §6.2): something the client sent just before
  the kill, an ask or a credit update, was not yet acknowledged.

**The case the gap run does not reach** (*measured*, this container, Linux loopback, the product's client and server:
[`server-restart/keep-alive-local-2026-12-26.txt`](server-restart/keep-alive-local-2026-12-26.txt)): when everything the
client sent was acknowledged before the server died (the restart test with 200 ms of quiet, a 2 s gap and no ask), the
client sends nothing. The session outlived the new server's start by 5 s in 3 of 3 runs. A SIGTERM whose close is lost
leaves exactly that, by theory: the old process acknowledges what the client sends for its last 250 ms. That is
round 1 `unkeyed-restarted` above, where nothing came in 30 s. The keep-alive that would reach it is ready, not
applied: [`server-restart/keep-alive.patch`](server-restart/keep-alive.patch) sets quinn's `keep_alive_interval` to 1 s
on the native client and adds the quiet-session test. With it the test passes 5 of 5; with the line removed it fails
3 of 3. *Price, measured:* a ping a second on a quiet session, 38 B of UDP payload up and an ACK of 35 B down. It also
changes what a whole view's session does. Every row of both runs shows the redialled session timing out about 30 s
after the fill, and with the keep-alive it would stay open. On a phone the radio would then wake every second for as
long as a view is open (*theory, not measured*).

**Verdict** (scope: the native client in one Android emulator on loopback, the server SIGKILLed mid-fill and restarted
on the same port and key file 2 s later, no ask after it, behaviour not time): yes. *Corrected 2026-12-26 by the
SIGTERM gap runs below:* the same arm, unchanged, ended within 1 s of the new server in 1 of 6 rounds there and held
about 30 s in 3; the 3 of 3 here was this run's, not the arm's. The keep-alive is now applied. The old session ended at the first
packet that reached the new server, 0.1 to 0.6 s after it was up, and the fill was whole within 3.7 s of the end, in
3 of 3 rounds. The prediction (theory: nothing sent, the 30 s back) is refuted for this arm, so the keep-alive is not
applied here. The verdict above stands with the gap in its scope. Not reached: a client with nothing unacknowledged
when its server dies, which is the case of a lost SIGTERM close. There a reset has nothing to answer and the 30 s
remains (*measured* on loopback, *derived* for the emulator's round 1).

*For the owner, in plain words:* the deploy case holds up. When the server was killed mid-download and came back
2 seconds later, the phone's own retries reached the new server, which told it the old connection was gone. The phone
reconnected within a second, in every round. One narrower case remains. If the old server says goodbye and the goodbye
is lost, the phone has nothing left to retry. It then sits for 30 seconds. A one-line fix is ready: the phone pings
once a second. It costs about 73 bytes a second in all, 38 up and 35 down (*corrected 2026-12-26*: it said 70 each way), but it keeps every open view's connection awake. Whether that
is worth it is measured next, before it lands.

## Protocol: a SIGTERM restart with a gap (pre-registered 2026-12-26, before its run)

*Decides:* with both keys, does a SIGTERM restart whose close is lost, the new server up 2 s later, leave the view's
fill waiting 30 s? *Yes:* apply [`server-restart/keep-alive.patch`](server-restart/keep-alive.patch), rerun both arms,
and price it against a longer interval. *No:* the keep-alive stays a patch; the verdict above holds for SIGTERM too.

*Fixture:* as the gap run above (the release's page at `851d5130c`, the native client in the Android 36 emulator on one
standard Linux runner, loopback servers, `dbts_a1`'s 56-frame AV1 view, a runner's times, never a phone's), this
branch's server only, every visit on its own fresh server. `VISITS="killed-gap restarted-gap"`, 3 rounds, seeded as
above (`random.Random("restart-<round>")`):

* `killed-gap`: the gap run's arm, kept as the control.
* `restarted-gap`: the server ended by SIGTERM once the first frame has landed, the new server started 2 s later.

*Checks:* `verdict.py` `restart` as above; it now also reports `endedBy` (*corrected 2026-12-26*: registered at `484a3097a` as `closeHeard`, the session's end against the new server's start, and replaced by the reason below), the native client's own reason for the
session's end (`closed by peer`, `reset by peer`, `timed out`; first written at `719339d7f` as a time against `serverUpMs`,
which mislabels `killed`'s resets, and changed to the reason before any row was read; the checks are unchanged). A lost close cannot be forced on loopback, so a `restarted-gap` round whose close is heard is reported,
not judged; only a round whose close is lost counts toward *Yes* or *No*. Each restarted server's log read per process.

*Predictions (theory):* on loopback the close is heard in every `restarted-gap` round (the session ends within the
old process's 250 ms, before the gap's end), so this run most likely judges nothing. A round whose close is lost holds
about 30 s with no packet at the new server: the old process acknowledged the client's last packets in its 250 ms,
leaving nothing to probe (the restart test with 200 ms of quiet above, 3 of 3). `killed-gap` passes 3 of 3 as before.
*Refuted* if a `restarted-gap` round whose close is lost ends within 1 s of the new server's start.

## Results: a SIGTERM restart with a gap (*measured*, behaviour only, 2026-12-26)

Three runs of the protocol above (pushed at `484a3097a`, before the first), the fixture above, every visit on its own
fresh server. Two without the keep-alive: CI 51940082385 at `719339d7f` and CI 51941319830 at `fa1216734` (the second
differs only in `endedBy`'s reporting; in both, `endedBy` is read from the rows by `fa1216734`'s `verdict.py`). One with
[`keep-alive.patch`](server-restart/keep-alive.patch) applied: CI 51943963515 at `459664837`. Rows, verdicts and every
server process's log: [`android-51940082385-719339d7f/`](server-restart/android-51940082385-719339d7f/),
[`android-51941319830-fa1216734/`](server-restart/android-51941319830-fa1216734/),
[`android-51943963515-459664837/`](server-restart/android-51943963515-459664837/). Times are the session's end and the
fill's end after `serverUpMs`, the emulator's clock (that start is read up to about 0.3 s late); the restarted server's
first reset is on the host clock from its `ready` line.

| run | round | arm | the session ended by | its end after the new server's start | the fill whole after it | the restarted server |
| --- | --- | --- | --- | --- | --- | --- |
| no keep-alive, 1 | 1 | restarted-gap | timed out | 27.5 s | 27.9 s | no packet |
| no keep-alive, 1 | 1 | killed-gap | reset by peer | 1.42 s | 1.9 s | reset at 1659 ms |
| no keep-alive, 1 | 2 | killed-gap | timed out | 27.8 s | 28.2 s | no packet |
| no keep-alive, 1 | 2 | restarted-gap | closed by peer | before it | 2.5 s | — |
| no keep-alive, 1 | 3 | restarted-gap | closed by peer | before it | 2.7 s | — |
| no keep-alive, 1 | 3 | killed-gap | reset by peer | before it (read late) | 0.6 s | reset at 129 ms |
| no keep-alive, 2 | 1 | restarted-gap | timed out | 27.5 s | 28.2 s | no packet |
| no keep-alive, 2 | 1 | killed-gap | timed out | 27.9 s | 28.6 s | no packet |
| no keep-alive, 2 | 2 | killed-gap | timed out | 27.7 s | 28.5 s | no packet |
| no keep-alive, 2 | 2 | restarted-gap | closed by peer | before it | 2.0 s | — |
| no keep-alive, 2 | 3 | restarted-gap | closed by peer | before it | 2.8 s | — |
| no keep-alive, 2 | 3 | killed-gap | reset by peer | 1.99 s | 2.7 s | reset at 2249 ms |
| keep-alive | 1 | restarted-gap | closed by peer | before it | 3.7 s | — |
| keep-alive | 1 | killed-gap | reset by peer | 0.28 s | 1.9 s | reset at 543 ms |
| keep-alive | 2 | killed-gap | reset by peer | 0.32 s | 2.0 s | reset at 571 ms |
| keep-alive | 2 | restarted-gap | reset by peer | 0.43 s | 1.6 s | reset at 697 ms |
| keep-alive | 3 | restarted-gap | reset by peer | before it (read late) | 1.4 s | reset at 201 ms |
| keep-alive | 3 | killed-gap | reset by peer | 0.37 s | 2.8 s | reset at 578 ms |

* *The lost close:* the close was lost in 2 of 6 `restarted-gap` rounds without the keep-alive; both held until the
  idle timeout, and their new server got no packet. With it, lost in 2 of 3; both reset within 0.5 s of the new server.
  The prediction that loopback would hear every close is refuted (it was lost in 4 of 9); the 30 s it predicted for a
  lost close holds, 2 of 2.
* *The control:* `killed-gap` without the keep-alive held about 30 s in 3 of 6 rounds, reset 1.4 and 2.0 s after the
  new server in 2, and within 1 s in 1: the gap run's 3 of 3 above did not repeat. With it, 3 of 3 within 0.4 s.
* With the keep-alive no redialled session's server logged `timed out`: every view's session stayed open until its server
  was stopped, as priced below. Every check but these passed, except `before.step` (and `before.scroll` once), the
  page's known visit fault, in 3 rounds; the run's exit is 1 for those and for the held rounds.

*Price* (bytes *measured* above, the rest *derived* from quinn sending one ping each interval on an idle session, not
measured): a ping is 38 B up and its ACK 35 B down, so about 73 B per interval. At 1 s: 73 B/s, a reset within about
1 s of the new server. At 5 s: about 15 B/s, within about 5 s. At 10 s: about 7 B/s, within about 10 s. At 15 s, half
the idle timeout: about 5 B/s, within 15 s. Each interval also keeps a view's session open as long as the view is, where
today it ends 30 s after its fill; on a phone the radio wakes once each interval (*theory, not measured*), which a
longer interval eases and none removes. The 1 s applied is the one measured; another is a one-constant change.

**Verdict** (scope: the native client in one Android emulator on loopback, the server ended by SIGTERM or SIGKILL
mid-fill and restarted on the same port and key file 2 s later, no ask after it, behaviour not time): yes, without the
keep-alive a SIGTERM restart whose close is lost leaves the view's fill waiting about 30 s, 2 of 2 such rounds, and a
SIGKILL with a gap does in 3 of 6. With quinn's keep-alive at 1 s on the native client every round, 6 of 6, ended at
its close or within 0.5 s of the new server and the fill was whole within 3.7 s of it. Not measured: any interval but 1 s, a
phone's radio or battery, a real network's loss of the close, the page in a browser (its own row).

*For the owner, in plain words:* the narrow case was not narrow. Without a ping, when the server was stopped or killed
and came back 2 seconds later, the phone often had nothing left to send, so it never learned the old connection was
gone: it waited 30 seconds in 5 of 12 rounds. With the phone pinging once a second, every round reconnected within
half a second of the new server. The ping is now in the native client. Its price is about 73 bytes a second in all, 38 up and 35 down (*corrected 2026-12-26*: it said 70 each way)
while a view is open, and the view's connection then stays open instead of closing 30 seconds after the download. On
a phone that means the radio wakes every second while a view is open (not measured). A ping every 5 or 10 seconds would
cost less and recover within 5 or 10 seconds; which interval to keep is your choice.
