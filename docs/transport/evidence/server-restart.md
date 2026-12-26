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

Each arm's server is started fresh before its visit. The view's server logs `quinn_proto::endpoint` at debug, every
process's log kept.

*Checks* (`lab/viewer-shell/whole/verdict.py` `restart`): a keyed arm passes a round when the view's session ends within
1 s of the server's end and the fill is whole within 5 s of that end, nothing failed, the view kept. The mutant is killed
when `unkeyed-killed` holds at least one round 25 s or more; `unkeyed-restarted` is reported, not judged (its close is
heard in some rounds, as before).

*Predictions (theory):* `killed` passes 3 of 3 if the client sends a packet within 1 s of the restart (an ask or a probe
for data in flight), and the restarted server's log shows `sending stateless reset`, no `invalid CID`; `unkeyed-killed` holds
3 of 3 about 30 s with `dropping packet with invalid CID` in the log. *Refuted* if `killed` holds: then the client sent
nothing to reset, and the fix does not reach the reader's case on its own.

## Results

Owed: the run above.
