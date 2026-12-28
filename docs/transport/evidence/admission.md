# How many sessions a server admits, and what one past the bound costs

The question: the accept loop spawned a task for every connection with no bound
([`../transport-conclusions.md`](../transport-conclusions.md) §9 item 9), so one client could exhaust a host. What is
the smallest bound that keeps a host up, what does a refused page see, and what does the bound cost an admitted
session? Built and measured 2026-12-06 by queue row ENDPOINT-ADMISSION, from `claude/release-2026-12-07` at
`972b5fe3b`. The design is [`../../WIRE.md`](../../WIRE.md) §How many sessions a server admits.

## Sources (read 2026-12-06, quoted verbatim)

quinn 0.11.11 `src/incoming.rs`, the version the lock file holds:

* `Incoming::refuse`: "Reject this incoming connection attempt"
* `Incoming::ignore`: "Ignore this incoming connection attempt, not sending any packet in response"
* `Incoming::remote_address`: "The peer's UDP address"

quinn-proto 0.11.18 `src/endpoint.rs`: `refuse` returns `self.initial_close(…, TransportError::CONNECTION_REFUSED(""))`,
a packet built from the Initial keys the `Incoming` already holds, so no TLS work is spent on a refused dial.
`src/config/mod.rs`, `ServerConfig::max_incoming`: "While this limit is reached, new incoming connection attempts are
immediately refused." (default 65 536; it bounds dials not yet accepted, not sessions open, so it is no session bound.)

RFC 4291 §2.5.4 (fetched 2026-12-06): "All Global Unicast addresses other than those that start with binary 000 have
a 64-bit interface ID field (i.e., n + m = 64)", so one link, and in practice one subscriber, holds a whole /64: the bound counts an IPv6 client by its /64.

## What was built

`server/src/transport/admission.rs`: a count in all and a count per client key under one lock; a place is taken in
the accept loop before `Incoming::accept` and before a WebSocket's TLS, and given back when the session's task ends.
Defaults 1024 and 64, flags `--max-sessions` and `--max-sessions-per-address` ([`../../defaults.md`](../../defaults.md)).
Both numbers are **guesses**: nothing here measured where a host runs out. *Corrected 2026-12-16 (SERVER-LIMITS)*: the
defaults are 256 and 16, the owner's quarter of these; every run below set its bounds by flag or ran with 1024 and 64.

## Results

**Tests and mutants.** Three unit tests (`admission.rs`) and one end-to-end test on both carriers
(`server.rs`, `one_session_past_the_bound_is_refused_on_either_carrier`). Ten mutants, each killed by at least one:
the QUIC dial not checked; the WebSocket not checked; `refuse` replaced by `ignore` (the client waits out its
five-second test bound); no bound at all; no bound in all; no bound per address; a place never given back; a
client's count never given back; IPv6 counted by address, not /64; a mapped IPv4 address not made canonical.
The server suite: 157 + 7 + 1 passed.

**What a refused page sees** (*measured*, headless Chromium 158, loopback, `--max-sessions-per-address 1`;
[`lab/admission/probe.cjs`](../../../lab/admission/probe.cjs), rows in
[`lab/admission/results-2026-12-06/probe.txt`](../../../lab/admission/results-2026-12-06/probe.txt)):

| dial | result | ms |
| --- | --- | ---: |
| first WebTransport | open | 15 |
| second WebTransport | `WebTransportError` source `session`, "Opening handshake failed." | 10 |
| WebSocket | close 1006, no reason (the server logged two refusals: the browser dialled twice) | 16 |
| third WebTransport, after the first closed | open | 19 |

A page cannot tell a refusal from a server that is down. The downloader's first dial fails at once with that error;
a re-dial after a lost session tries five times a second apart (`client/transport/downloader.js`, `deadlines`;
*read*, not run against a bound).

**The bound's cost on an admitted session** (*measured*; [`lab/admission/cell.sh`](../../../lab/admission/cell.sh),
rows in [`lab/admission/results-2026-12-06/cell.tsv`](../../../lab/admission/results-2026-12-06/cell.tsv)): release
builds of the parent `972b5fe3b` and the tip, `cold_open` on loopback, 20 triples parent / tip / parent again,
the order reversed every other triple, 40 cold opens a run, one session open at a time; fixture
`us_cine_smoke` frame 0 (19 bytes), so the cell times the open, not a transfer.

| variant | session open, median of 20 run medians | first byte, the same |
| --- | ---: | ---: |
| parent | 1.9 ms | 2.2 ms |
| tip | 1.9 ms | 2.2 ms |
| parent again (A/A) | 1.85 ms | 2.2 ms |

Tip minus parent, median of the 20 paired differences: 0.0 ms on both; the tip slower in 8 of 20 pairs on the open
and 7 of 20 on the first byte, the A/A pair in 6 and 7. **A tie**, at the harness's 0.1 ms print resolution.
*Theory*: one uncontended lock and one hash-map insert per accept, well under a microsecond, against a 2 ms
handshake.

**Where this host saturates**: it was not reached. One session at a time on a 4-vCPU container, loopback, load
under 1. Nothing is claimed about the lock under a flood of dials, about a real link, or about where a host runs out
of memory or descriptors; the thousand-stalled-sessions run of §9 item 9 would size the in-all number.

## Fix 2026-12-06: places for unproved addresses (queue row ENDPOINT-ADMISSION-FIX)

The review found the bound counting a session at its first Initial, before its address is proved, and holding the place
to the handshake's end: four relays each forwarding one client Initial and nothing after held a four-place server for
quinn's 30 s idle timeout (*measured* by the review, loopback). RFC 9000 §8 (fetched 2026-12-06): "a packet is sent to
a server with spoofed source address information that identifies a victim"; §8.1.2: "Upon receiving the client's
Initial packet, the server can request address validation by sending a Retry packet (Section 17.2.5) containing a
token".

**Sources** (quinn 0.11.11 `src/incoming.rs`, quinn-proto 0.11.18, the lock file's versions, read 2026-12-06):
`Incoming::retry`, "Respond with a retry packet, requiring the client to retry with address validation", "Errors if
`may_retry()` is false."; `remote_address_validated`, "This means that the sender of the initial packet has proved that
they can receive traffic sent to `self.remote_address()`." and "If `self.remote_address_validated()` is false,
`self.may_retry()` is guaranteed to be true."; `ServerConfig::with_crypto`, "Uses a randomized handshake token key",
which the server already uses, so nothing is configured; a retry token lives 15 s (`retry_token_lifetime`, "Defaults to
15 seconds").

**Built** (`claude/endpoint-admission`, from `680dd09d0`): once half of either bound is taken (`Admission::crowded`, in
all or from the dial's client key), an `Incoming` whose address is not validated is answered with `retry` and takes no
place; its retried Initial is validated and admitted or refused as before. Options left: retry always (one round trip
more on every first picture, against `README.md` §Purpose); take the place at the handshake's end (a refused dial then
costs a TLS handshake). A refusal now only reaches a proved address, so it stays at `info`; a retry logs nothing.

**Tests and mutants.** `silent_initials_do_not_lock_out_an_honest_dial` (`server.rs`) fails on `680dd09d0` with
`CONNECTION_REFUSED` and passes on the fix; `half_of_either_bound_taken_is_crowded` (`admission.rs`). Seven mutants, each
killed: no retry; retry even a validated dial; the threshold at the bound, not half; `>=` made `>` in all and per
client; `||` made `&&`; crowded keyed by the raw address, not the /64. `the_half_rtt_flight_fits_what_a_client_keeps_undecrypted`
raises its per-address bound: its 40 relayed dials each leave a session held to the idle timeout, so from the 33rd the
server was crowded and answered with a Retry its relay does not parse. Server suites: 159+7+1, `telemetry` 162+7+1,
`lab-levers` 166+7+1.

**On the wire** (*measured*, loopback, a UDP relay classing the server's datagrams by their first byte): three
`cold_open` dials, three Retry packets at `--max-sessions 1` (half the bound is zero places, so always crowded), none
at the defaults. **In a browser** (*measured*, headless Chromium 158, debug build, `probe.cjs` unchanged at one place
an address, so every dial was asked to retry; [`lab/admission/results-2026-12-06-fix/probe.txt`](../../../lab/admission/results-2026-12-06-fix/probe.txt)):
the first and the third WebTransport open, the second is refused with the same "Opening handshake failed.", the
WebSocket closes 1006: the page sees what it saw before.

**The cost** (*measured*; [`lab/admission/cell.sh`](../../../lab/admission/cell.sh), rows in
[`lab/admission/results-2026-12-06-fix/cell.tsv`](../../../lab/admission/results-2026-12-06-fix/cell.tsv)): release builds
of the parent `680dd09d0` and the tip `2e119a6b4`, 20 quadruples parent / tip / tip crowded / parent again, the order
reversed every other quadruple, 40 cold opens a run, one session at a time, `us_cine_smoke` frame 0 (19 bytes),
loopback, load under 1 on 4 vCPUs.

| variant | session open, median of 20 run medians | first byte, the same | slower than the parent, of 20 pairs (open) |
| --- | ---: | ---: | ---: |
| parent | 2.2 ms | 2.5 ms | |
| tip | 2.1 ms | 2.5 ms | 4 (faster 9) |
| tip crowded | 2.4 ms | 2.7 ms | 17 (faster 1) |
| parent again (A/A) | 2.1 ms | 2.5 ms | 6 (faster 8) |

Paired median differences: tip 0.0 ms, A/A 0.0 ms: **an unloaded open is a tie.** A crowded open pays **+0.2 ms on
loopback** (open and first byte), the Retry's exchange and its token's sealing and opening. *Theory*: on a real link it
pays one round trip more, only while the server is crowded and only for a dial with no token. Not measured: a real
link, spoofed sources (relays stand in for them), a flood of Initials, where the host saturates (not reached).

**Verdict, with its scope.** Initials from unproved addresses hold at most half the places, and an honest dial opens
while they do (the test, loopback). The cost falls only on a crowded server's new dials. The numbers stay guesses.

## Verdict, with its scope

A dial past the bound is refused before any TLS work, on both carriers, and costs an admitted session nothing this
cell can see (loopback, one session at a time, one fixture). The numbers 1024 and 64 stay guesses until the stall run
sizes them (256 and 16 since 2026-12-16, guesses too). Not merged: for the owner's release.

## 2026-12-08: a port forward that rewrites the source address

The question: the bound keys each session on the address the socket sees (`admission.rs` `client_of`, fed by
`server.rs`'s `incoming.remote_address()` and the WebSocket's TCP peer). Where a forwarder in front of the server
rewrites that address, is every client one key? Raised 2026-12-07 by a read-only review of `claude/release-v0`;
answered from sources, *not run* (no podman on this host). *Corrected 2026-12-08 by its review*: the table's WebSocket
column read "its own key" under `compose.yml`, true before nginx tunnelled the WebSocket on 443, not after.

**Sources (read 2026-12-08, quoted verbatim).** `podman-run(1)`, docs.podman.io *latest*: "For rootless bridge
networks, port forwarding uses rootlessport by default, a userspace proxy. It attempts to preserve the original
client source IP for remote TCP clients when nft or iptables is available in the rootless network namespace; UDP,
loopback, and same-host connections typically still see a rewritten source address. Setting
rootless_port_forwarder="pasta" in the [network] section of containers.conf(5) switches to pasta's kernel-level
forwarding via pesto, which reliably preserves the original client IP for both TCP and UDP. This option is
experimental and its behavior is subject to change." podman-compose 1.6.0 `podman_compose.py`: a file with no
`networks:` gets one, `nets["default"] = None`, and a lone network is every service's (`self.default_net =
list(nets.keys())[0]`), so each service joins a bridge network.

**Which deployments it reaches** (*derived* from the files and the sources above):

| deployment | QUIC (UDP 4433) | WebSocket |
| --- | --- | --- |
| rootless podman, `podman-compose -f compose.yml` (deploy/README.md §With podman, rootless) | every client one key | every client one key: nginx's (TCP 443) |
| docker, `compose.yml` alone, a remote client | its own key (kernel DNAT) | every client one key: nginx's (TCP 443) |
| either runtime with `compose.host.yml` (the server binds the host's socket) | its own key | its own key (TCP 4433) |

With `compose.yml` the WebSocket reaches the server through nginx's tunnel on 443, so the server sees nginx's address
for every WebSocket reader under any runtime (deploy/README.md §The WebSocket on 443, *One address behind nginx*).

Where every client is one key, the server's bound is 16 sessions for everyone (64 until 2026-12-16), and from 8 open sessions every new
QUIC dial pays a Retry round trip (WIRE.md §How many sessions a server admits).

**Options and their cost.** *Fix in code* (trust a forwarded address): QUIC carries no header naming the client, so
there is nothing to read under rootlessport; for the WebSocket behind nginx, the PROXY protocol or a bound in nginx
(deploy/README.md §The WebSocket on 443), not built. *Fix by the deployment*: `compose.host.yml` under rootless podman (not run with
it, deploy/README.md §Run it), or the experimental pasta forwarder; either a deployer's choice, nothing to build.
*Document*: one line under §With podman, rootless, naming the effect and both ways out, and that
`--max-sessions-per-address` set to `--max-sessions` keeps one bound only. *Leave*: a rootless deployer meets a
16-session server and no log line saying why.

**Verdict, with its scope.** Document in V0. No V0 host runs rootless podman on `compose.yml`: the lab host runs
docker with `compose.host.yml`. The internet deployment's WebSocket readers are one key behind nginx whatever the
runtime, a limit of its own already documented there. *Not measured*: the rewritten address itself, under any podman
version.

## 2026-12-16: a closed page's session stays counted to the idle timeout

The question: with the bound at 16 a client address, the release's CI went red on the viewer's phone check
(`client/viewer/check.mjs --phones`, `fullScreen` waiting for the fill), green at 64. Why, and is a reader refused?

**Measured** (this host, loopback, the gate's 3-frame `grey-16` series, one run each but where noted; the server
patched locally, not committed, to print each admission and each place given back with its time):

| browser | `--max-sessions-per-address` | sessions open at once from 127.0.0.1, at most | a place given back | `--phones` |
| --- | --- | --- | --- | --- |
| Chromium 141.0.7390.37 (playwright 1.56.1, the CI's) | 16 | 16, then the full-screen page's dial refused | about 30 s after it was taken | red, as in CI |
| the same | 64 | 22 | the same | green |
| Chrome for Testing 158.0.8127.88 | 16 | 1 | within 0.4 s of the page closing | green, 5 runs of 5 |

Under Chromium 141 a closed page (`context.close()`, or the browser closed) sends nothing the server reads as the
end of its session, so the server holds it to the QUIC idle timeout (about 30 s here, quinn's default where
`--max-idle-timeout-ms` is unset; *derived* from the times above, not read from the source). The phone check opens
16 pages in about 28 s in one browser, every one from 127.0.0.1 (`barOnPhones`: 7 sizes × strip off and on, and two
pages with the series link), so the next page is past the bound. Chrome 158 ends the session when the page closes.

**Fix.** The check's server is started with `--max-sessions-per-address 64` (`check.mjs`, `host()`): the check is
one browser opening pages faster than any reader, not a reader. The product's 16 is unchanged. Shown: the check red
under Chromium 141 with the flag at 16, green at 64 (two runs).

**What it leaves a reader** (*derived*, not run): on a browser that behaves as Chromium 141 does, sixteen pages
opened from one address within about 30 s, closed or not, refuse the seventeenth until one times out. *Changed 2026-12-22*: a
page closed or left now gives its place back (§2026-12-22); pages kept open still count. A reader
paging through series one tab at a time stays well under it; several readers behind one NAT share it, as
§2026-12-08 says.

## 2026-12-22: the page closes its sessions when the reader leaves

The question: §2026-12-16 left a reader on a browser that behaves as Chromium 141 holding a place for each page it
left until the idle timeout. Does closing the sessions on `pagehide` give the place back, and does it cost the
back-forward cache a reader has?

**The check** (`client/viewer/check.mjs --leave`, in `client/viewer/run_check.sh`): the server with
`--max-sessions-per-address 1`; a reader's page (no `?check=1`, whose end closes the view itself) filled, then left,
by going to another page or by closing its tab; 1 s later a page in a fresh profile, so its frames come off the wire,
must fill within 15 s. Each way on a server of its own.

**Measured** (a 4-core cloud container, loopback, the gate's 3-frame `grey-16` series, the TS client; playwright 1.63.0
driving each browser by `CHROME_PATH`):

| page | Chromium 141.0.7390.37 (playwright 1.56.1's, the CI's) | Chrome for Testing 159.0.8154.112 |
| --- | --- | --- |
| `claude/release-v0` `524e57ed0` | red, both ways: the next page's dial `Opening handshake failed`, no fill in 15 s (1 run; 1 more with one server for both ways) | green (1 run) |
| `pagehide` → `View.close()` alone, through the view worker | red, both ways (2 runs) | green (2 runs) |
| `pagehide` → `View.close()`, which also posts `close` to each downloader itself | green, 3 of 3, interleaved | green, 3 of 3, interleaved |

The close that goes page → view worker → consumer → downloader does not reach the session before the page's workers
end; one message straight from the page to each downloader does. The server's log shows each closed page's session
`closed by peer` (read, one run, under `RUST_LOG=info`). Not timed: how long the place takes to come back under the
1 s, and a reader's wait on reopening (the close runs on the page left, not on the new page's dial).

**The back-forward cache** (*source*, not measured: headless playwright restored no page from the cache here, a plain
JSON page included, so neither browser's behaviour could be read; *corrected 2026-12-27*: Playwright launches Chromium
with `--disable-back-forward-cache`, and without it the full Chromium binary restores pages, §2026-12-27). Chromium's own test,
`content/browser/back_forward_cache_features_browsertest.cc` (main, read 2026-12-22), quoted:

> `// Pages with inactive WebTransport should be cached.` … `window.onpagehide = event => { transport.close(); };` …
> `EXPECT_TRUE(rfh_a->IsInBackForwardCache());` … `ExpectRestored(FROM_HERE);`

and, of a dedicated worker's: `// Confirms that a page using a dedicated worker with a closed WebTransport is cached
as WebTransport is not a sticky feature.` So an open session keeps a page out of the cache (*derived*: it is a
non-sticky blocking feature, `kWebTransport`), and the page at `524e57ed0` never had the cache: the change costs a
reader none. Closing on `pagehide` makes the page eligible, and a page restored from it would have no session, so
the page reloads on a `pageshow` that is `persisted`; what a reader sees then is a reload, as before.

**Verdict**, scope Chromium 141 and 159 on loopback, one page at a time: a page left gives its place back within 1 s.
The phone check's `--max-sessions-per-address 64` stays (it opens pages faster than a reader). Other engines not run.

**For the owner, in plain words.** When a reader left a page, an older Chrome kept its connection to our server open
for about half a minute, and the server counted it against the reader's address, so a reader flicking through many
series could be turned away. The page now hangs up itself as the reader leaves, and the server frees the place at
once. Going back to the page reloads it, which is what already happened.

## 2026-12-27: how often a page left into the real cache holds its place on Chromium 141

**Decision.** Does a reader's page, left with the back-forward cache on, keep its place at the server past 1 s on the
gate's Chromium, and so does `viewer.js` or `View.close()` need to end the sessions before the browser chooses to keep
the page? Outcomes: no refusal in 30 runs, nothing to fix (the rows say so); one or more, the simplest change that ends
the sessions first, named with what it removes, then 30 runs of it interleaved against the unchanged page.

**Protocol** (pre-registered 2026-12-27 by the worker that runs it, before the first counted run). Fixture: the gate's
3-frame `grey-16` series, the TS client, `--max-sessions-per-address 1`, loopback. Run: `lab/page-cache-hold/repeat.sh 30`,
the `--leave` of `client/viewer/check.mjs` at `9294846345` (its last way is the real cache; the page's code is the
branch's, unchanged since), on GitHub's `ubuntu-24.04` runner under playwright 1.56.1's full Chromium
(`.github/workflows/page-cache-hold.yml`). Per run: restored from the cache or not; the fresh page 1 s after the leave
filled or refused, with the failures as printed. *Prediction* (theory, §2026-12-27): refusals only in runs where the
page is kept, as an open WebTransport keeps a page out; refused in no run refutes the held place as a recurring cost;
refused in a run not restored refutes the theory that the cache's choice is what holds it. Behaviour only: no time from
the runner is quoted.

**Measured, the unchanged page** (run 52060040182, `1af1acb729`, Chromium 141 under playwright 1.56.1, 30 runs; rows:
`lab/page-cache-hold/rows-52060040182.tsv`): the fresh page 1 s after the leave was **refused in 17 of 30** (`Opening handshake
failed`); **every refusal was in a run whose page was not restored** (17 of 21 not restored), and every restored page
(9 of 9) had given its place back. The two ways without the cache, another page and a closed tab, passed 30 of 30.
So the prediction is refuted the other way round: the place is held when the browser does *not* keep the page.
*Theory*, not shown: the page's `pagehide` only posts `close` to its workers, whose sessions are still open when the
browser checks the page; an open WebTransport makes it ineligible, the page is dropped with its workers frozen, and the
sessions end only at the server's idle timeout. A reader on such a browser who leaves a page and opens another within
seconds can be refused.

**The fix tried** (`5bf1c3f61c`, `client/view/view.js` `View.close()`): end the view's worker and its downloaders at
once in the page, instead of posting `close` and ending them 1 s later. What it would have removed: the `close`
message to each worker and the 1 s timer. Its theory: a worker's termination closes its WebTransport (the stand-in's
1 s refill on Chromium 159 here, 2 of 2 green with it, was consistent). **Protocol for its arm** (pre-registered at
`b0ef3ea650`, before its counted run): 30 runs of the unchanged view (`66f9e247e4`) and 30 of the fix, interleaved in an
order seeded 20261227 (`lab/page-cache-hold/interleave.sh`), same runner, browser and fixture. *Prediction*: the fix
refused in 0 of 30; one refusal refutes it.

**Measured, interleaved** (run 52061465239, `5bf1c3f61c`; rows `lab/page-cache-hold/rows-52061465239.tsv`), and a
second 30 of the unchanged page alone (run 52061154655, `66f9e247e4`, the same page; `rows-52061154655.tsv`):

| page | runs | refused 1 s after the leave: real cache | another page, no cache | tab closed | restored |
| --- | --- | --- | --- | --- | --- |
| unchanged, run 52060040182 | 30 | 17 | 0 | 0 | 9 |
| unchanged, run 52061154655 | 30 | 18 | 0 | 0 | 9 |
| unchanged, interleaved | 30 | 21 | 0 | 0 | 8 |
| fix, interleaved | 30 | **30** | **30** | **30** | 0 |

In all 90 unchanged runs a refusal came only in a run not restored. **The fix is refuted, and reverted**: on Chromium
141 a terminated worker's session is not closed, so its place is held at every way of leaving. *Derived*: on 141 a
place is given back only when the worker itself runs `session.close()`; the unchanged page's held place is a page torn
down before its workers do (*theory*, the same mechanism as the fix's). So an end in the page cannot be had by
terminating; the remaining candidates (closing on an earlier signal than `pagehide`, or a session the page can close
itself) are a design choice: the next section.

**Verdict**, scope Chromium 141 (playwright 1.56.1) on a GitHub `ubuntu-24.04` runner, loopback, one page at a time,
`--max-sessions-per-address 1`: a reader's page left with the cache on and not kept holds its place past 1 s in 56 of the
64 runs where it was not kept (56 of 90 in all); a page kept gives it back (26 of 26). Chromium 159 here: never (§2026-12-27 above).
What a reader pays (*derived*, not measured): one place for up to the server's idle timeout, which refuses a page only
when that address is at its bound, and the bound applies only past half the server's places (§2026-12-25).

**For the owner, in plain words.** On the older Chrome the gate uses, when a reader leaves a page and the browser
decides not to keep it, our connection is often cut without a goodbye, and the server keeps the reader's place
reserved for a while. That happened in more than half of the tries. It only turns a reader away if their address is
already at its limit on a busy server. The obvious quick fix, shutting the page's background workers at once, made it
worse (every leave held a place), so it was taken back; a better fix needs a design choice and is queued.

## 2026-12-27: ending a left page's sessions before Chromium 141 checks it, a design

**Decision.** Which change, if any, ends a left page's sessions on Chromium 141 before the browser decides whether to
keep it, at no cost to 159? Outcomes: a change that gives the place back in every interleaved run ships, its form
and what it removes named; one that does not is reverted and nothing is done, with why.

**A reader's cost first** (*derived*, §2026-12-25 and the section above): a held place refuses a page only when that
address is already at its bound, and the bound applies only past half the server's places. On Chromium 159 the browser
ends the sessions itself (8 of 8 under the real cache, the `pagehide` close removed). Which Chromium release between
141 and 159 changed that is not known here, and other engines were not run. So the change is for readers on older
Chromium builds at a busy server. That is a small cost, but not none.

**Candidates, simplest first, and what rules each out** (sources read 2026-12-27 by this worker):

1. *Close on an earlier signal.* The HTML standard's *unload a document* (html.spec.whatwg.org, document-lifecycle),
   quoted: "Fire a page transition event named pagehide at oldDocument's relevant global object" (step 10.2), then
   "Update the visibility state of oldDocument to "hidden"." (10.3). So on a navigation `visibilitychange` comes
   *after* `pagehide`: no earlier, and ruled out. A tab switch also fires it with no leave, so it would hang up on a
   reader who comes straight back. `beforeunload` runs first. The standard's *beginning navigation*, step 25.1:
   "Let unloadPromptCanceled be the result of checking if unloading is canceled", before the response is fetched
   (25.9). The browser's request for the next page then runs while the old page's workers are still running.
   web.dev's *bfcache* (read 2026-12-27): "The `beforeunload` event won't make your pages ineligible for bfcache in
   modern browsers' bfcache". Against it, the same standard: a 204 or 205 response, or `Content-Disposition:
   attachment`, "cause navigation to abort and the navigable to stay on its original active document". A page closed
   at `beforeunload` can therefore stay shown with no session, and no event says so. **Survives**. *Corrected
   2026-12-27:* this design first added a reopen for that case, a reload at the next touch or key; it cancelled a
   slow leave the reader asked for and was removed (the next section). The viewer starts no such navigation.
2. *Wait in `pagehide` for the workers' `closed`.* An event handler returns before any reply can arrive: steps 10.2
   and 10.3 run one after the other, with no await. A synchronous wait means spinning the main thread on a
   `SharedArrayBuffer` the worker sets. That needs cross-origin isolation, and the product's pages send no COOP/COEP
   (only `client/viewer/crafted.mjs`, a lab page, does). **Ruled out**: it would add headers to the server and a busy
   wait to the page for one old browser.
3. *Hold the session where the page can close it synchronously* (the page's main thread). That undoes the downloader
   in a worker (`docs/client/evidence/frame-store-owner.md` §3) for a leave on one old browser. **Ruled out** at this
   cost.
4. *Nothing.* This is a valid outcome if (1) does not give the place back.

**Chosen: (1).** `viewer.js` also calls `view.close()` on `beforeunload`. A second call is a no-op, because the view's
triggers are already aborted. ~~If the page is still running after a navigation that did not unload it, the reader's
next touch or key reloads it.~~ (removed, the next section.) Theory: the close gains the time from `beforeunload` until the browser checks the
page, at least the browser's request for the next page. The 26 of 26 pages kept above show that the close, once run,
gives the place back. It removes nothing: the `pagehide` close stays, for a leave that fires no `beforeunload`
(web.dev: "avoid using it unless absolutely necessary"; which leaves fire it on a phone is not measured).

**Protocol** (pre-registered 2026-12-27 by the worker that runs it, before its counted run). `lab/page-cache-hold/interleave.sh`
30 against 30, seeded 20261227: the unchanged page at `66f9e247e4` against the fix (its rev in
`.github/workflows/page-cache-hold-fix.yml`), with `client/viewer/viewer.js` added to the files each arm checks out.
Same runner (`ubuntu-24.04`), Chromium 141 under playwright 1.56.1, fixture and check as above. The unchanged arm is
the fix's own mutant: it differs from the fix only by the fix's lines. *Prediction*: the fix refused 1 s after the
leave in 0 of 30 at all three ways, and the unchanged arm refused in about half its runs, as in the 90 above. One
refusal of the fix refutes it, and it is reverted. Behaviour only: no time from the runner is quoted.

**Measured, interleaved** (run 52066942528, `dea04a9074`, the fix at `da2e3de60c`; GitHub `ubuntu-24.04`, Chromium
141.0.7390.37 under playwright 1.56.1 as the job log names it; rows `lab/page-cache-hold/rows-52066942528.tsv`):

| page | runs | refused 1 s after the leave: real cache | another page, no cache | tab closed | restored |
| --- | --- | --- | --- | --- | --- |
| unchanged (the fix's mutant), `66f9e247e4` | 30 | 20 | 0 | 0 | 9 |
| fix, `beforeunload` close | 30 | **0** | 0 | 0 | **30** |

The prediction held. In the unchanged arm every refusal came in a run not restored (20 of 21), as in the 90 runs
above. One more unchanged run filled but was not restored. In the fix arm every page was also kept and restored, 30
of 30 against 9 of 30 (*derived*: with its sessions closed first, the page is eligible for the cache). A reader going
back still sees a reload, as before, because a restored page reloads on `pageshow`.

**Verdict**, scope Chromium 141 (playwright 1.56.1) on a GitHub `ubuntu-24.04` runner, loopback, one page at a time,
`--max-sessions-per-address 1`, a leave by `goto` for `about:blank` (a navigation that fires `beforeunload`): closing on
`beforeunload` gives the place back at every leave (0 of 30 refused, against 20 of 30). **Kept.** On Chromium 159 the
`pagehide` close stays. The new path's cost there is not run under the real cache, and the gate's stand-in sends no
`beforeunload`. Not measured: a leave that fires no `beforeunload` (the `pagehide` close alone, as before), the
reload on the next touch after a navigation that unloads nothing (removed, the next section), and other engines.

**For the owner, in plain words.** The page now hangs up a little earlier, at the moment the reader starts to leave
rather than when the old page is being put away. On the older Chrome that was enough: in 30 tries the reader's place
came back every time, against 10 of 30 before. As a side effect, the browser could keep the old page for a quick
step back every time. ~~If a link that the reader follows turns out to be a download and the page stays, the page
reloads at the reader's next touch.~~ That reload sent a reader who tapped while a slow next page loaded back to the
viewer, and it was removed (the next section).

## 2026-12-27: the `beforeunload` close without a reload at the next touch

**Decision.** How does a page closed at `beforeunload` treat a navigation that does not unload it, without cancelling
one that does? Outcomes: the reload's listeners are dropped if the viewer starts no navigation that does not unload and
the close still gives the place back; else a reopen that cannot fire before the navigation ends.

**Found** (the fix's review, Chromium 141 on a stand-in page, `lab/page-cache-hold/touch-during-leave.mjs`): the
`pointerdown` and `keydown` listeners added at `beforeunload` reload the page. A tap or a key while a next page that
answers 1.5 s later is on its way reaches that page 0 of 30 and 0 of 30, against 30 of 30 without them.

**Chosen: drop the two listeners and their comment.** The viewer starts no navigation that does not unload (*read*,
`client/viewer/index.html` and `viewer.js`): its links are the list's `/` and the images' credit, both pages, and the
report button saves through `a.download`, which fired no `beforeunload` on Chromium 159 (the review). A navigation
that did not unload would leave the page shown with no session, as any closed view; the product makes none. It
removes two lines and a comment; the `beforeunload` close and the idempotent `View.close()` stay.

**Checks.** The gate's `--leave` drives the product's viewer: a page left for a next page that Playwright answers
1.5 s later, tapped and keyed 300 ms into the wait, must reach that next page. Here, Chromium 159: green with the
change, red with the listeners put back (the viewer reloaded). The stand-in now injects `viewer.js`'s `beforeunload`
listener as it stands (its view a stub), so it fails again if the reload returns: 3 of 3 a cell reached, and 0 of 3
with the listeners put back, Chromium 159.

**Protocol** (pre-registered 2026-12-27 by the worker that runs it, before its counted run).
`.github/workflows/page-cache-hold-fix-2.yml`, the same job as the fix's (GitHub `ubuntu-24.04`, Chromium 141 under
playwright 1.56.1): (1) `lab/page-cache-hold/interleave.sh 30`, seed 20261229, the fix at `da2e3de60c` (its rows'
label `unchanged`) against this change (label `fix`, its rev in the workflow). *Prediction*: this change refused 1 s
after the leave in 0 of 30 at all three ways, as the fix was; one refusal refutes it. (2)
`touch-during-leave.mjs 30`: *prediction* the viewer's listener reaches the next page 30 of 30, tap and key.
Behaviour only: no time from the runner is quoted.

**Measured, interleaved** (run 52076957224, `eee3f15d6c`, this change at `69dcea3762`; GitHub `ubuntu-24.04`, Chromium
141.0.7390.37 under playwright 1.56.1; rows `lab/page-cache-hold/rows-52076957224.tsv` and `touch-52076957224.tsv`):

| page | runs | refused 1 s after the leave: real cache | another page, no cache | tab closed | restored |
| --- | --- | --- | --- | --- | --- |
| the fix, with the reload, `da2e3de60c` | 30 | 0 | 0 | 0 | 30 |
| this change, without it, `69dcea3762` | 30 | **0** | 0 | 0 | **30** |

The stand-in, same run: the viewer's listener as it stands reached the next page 30 of 30 (tap) and 30 of 30 (key),
as without any listener (30, 30), against 0 and 0 with the reload (the review's run 52073278683). Both predictions held.

**Verdict**, scope Chromium 141 (playwright 1.56.1) on a GitHub `ubuntu-24.04` runner, loopback, one page at a time,
`--max-sessions-per-address 1`, a leave by `goto` for `about:blank`; the tap on a stand-in page and, in the gate, on the
product's viewer on this container's Chromium 159: dropping the reload costs the `beforeunload` close nothing (0 of 30
refused) and a reader's tap no longer cancels a slow leave. **Kept.** Not measured: a navigation that does not unload,
which the viewer does not start, and other engines.

**For the owner, in plain words.** The earlier fix added a "reload when touched" safety net for a case the viewer never
causes. It backfired: a reader who tapped while the next page was still loading was sent back to the viewer. The net is
gone. The early hang-up stays and still gives the reader's place back every time (30 of 30), and a tap while waiting
now lands on the page the reader asked for (30 of 30). The gate now tests that tap on the real viewer.

## 2026-12-24: behind nginx's tunnel every WebSocket was nginx's address

The question: in published mode nginx's `location /id/` dials `server:4433` itself, and the server counted a WebSocket
by the address of the socket it accepted (`websocket.rs`, `admit(peer.ip())`), so every reader's WebSocket counted
against nginx's one address (*derived* from the code, 2026-12-24). Does the per-address bound hold behind the tunnel?

**The check** (`.github/workflows/gate.yml`, deploy job, the step after *The WebSocket through nginx on 443*;
`deploy/websocket_readers.mjs`): `compose.yml` up with a test certificate, `EVERY_SERIES=1`, the 3-frame `grey-16`
series. One reader, the runner, opens 16 WebSockets through `wss://127.0.0.1/id/67726579` and holds them; another
reader, a `node:22.22.0-alpine` container on the compose network with its own address, dials `wss://web/id/…` once;
then the first reader dials a 17th. Behaviour only, no time read.

| build | the first reader's 16 | another reader's first | the first reader's 17th |
| --- | --- | --- | --- |
| `claude/release-v0` `f893d7743` + the check (`eeab8dcf4`, run 51486715382) | opened 16 | **refused** | refused |
| the fix (`6dabeba2c`, run 51488821300) | opened 16 | **opened** | refused |

**Measured** (behaviour, one run each): before the fix, the defect as derived, one reader's 16 WebSockets turn every
other reader's away; after it, the other reader is admitted and the first reader's 17th is still refused, so the bound
holds per reader through the tunnel. Before, every step ahead of it green; after, the whole deploy job green.

**The fix.** nginx sends `X-Real-IP $remote_addr`; under `--websocket-behind-proxy` the server takes a WebSocket's
place at its upgrade request, by that address (400 naming none, 503 past the bound). Of the two forms the brief named,
exempting nginx's address from the per-address bound was simpler in code but leaves one reader free to take all 256
places; this one keeps the bound per reader and adds a flag, a header read and a second point where a place is taken.
What it moves: behind the proxy a place is taken after TLS, not before it, so TLS handshakes in flight are bounded by
nginx's upstream connections rather than by the 256. *Theory*, not measured: the bound is the nginx image's default
`worker_connections 1024` per worker (`worker_processes auto`, one per CPU; read from the pinned
`nginx:1.29-alpine-slim` image's `/etc/nginx/nginx.conf`), two connections a tunnel, each held at most the server's
10 s handshake deadline (`websocket.rs` `HANDSHAKE`). Tests, each mutated:
`behind_a_proxy_each_named_reader_is_bounded_by_its_own_address`,
`a_named_reader_is_ignored_unless_behind_a_proxy` and `a_named_reader_takes_no_place_unless_behind_a_proxy` (`server.rs`); `OnlyATunnelledServerTakesTheReaderFromItsProxy`
(`deploy/compose_test.py`). The origin check is unchanged (its test, `a_page_from_another_origin_is_refused_on_both_wires`, untouched and green).

**Scope.** Docker compose on a GitHub runner, one runner address and one container address; nginx's `$remote_addr` is
the address Docker hands it (the bridge gateway for the runner's own dials), so behind a NAT or a CDN every reader
there is still one address. Rootless podman's port forward was not run: if it rewrites a TCP reader's source as
§2026-12-08 found it does for UDP, nginx sees one address and the bound is still everyone's. `compose.host.yml` is
unchanged (each WebSocket dialled directly).

**For the owner, in plain words.** On the published site the WebSocket fallback goes through the web server, which
connects to our server on the reader's behalf. Our server only saw the web server's address, so it thought all
fallback readers were one person and let only 16 sessions in at once, across everyone; the gate showed a second reader
turned away while a first held 16. The web server now passes on each reader's address, and our server counts by that,
only on the listener where the web server is the one caller. Each reader again gets 16, with 256 in all.

## 2026-12-25: one address bounded only once half of the bound in all is taken

**Change** (by the server line, 2026-12-25; the reason in [`../../WIRE.md`](../../WIRE.md) §How many sessions a server
admits): the per-address bound applies only once half of `--max-sessions` is open, so an uncrowded server admits any
number of sessions from one address. **Checked** by server tests only (*not measured*): loopback, one address, the
`wtransport` and `tungstenite` test clients; 17 sessions from one address admitted at the defaults and the 17th refused
with 32 places in all, on each carrier; both fail on the parent. A probe or check that wants one address refused now
also bounds the sessions in all: `probe.cjs` passes `--max-sessions 2`, the viewer check twice its per-address bound,
so their earlier runs above keep their meaning; neither rerun.

**For the owner, in plain words.** Readers who share one public address, a hospital's or an office's, could open only
16 pages at once even on an idle server. Now they open as many as they need while the server is under half full; once
it is half full, each address is held to 16 again, so one site cannot crowd out the rest.

## 2026-12-26: an address bounded only once half of the places are established

**Change** (a fix of the 2026-12-26 server defect hunt's admission finding; the reason in
[`../../WIRE.md`](../../WIRE.md) §How many sessions a server admits): a place counts toward the half that applies the
per-address bound only once its peer has answered (`Admitted::established`: after the QUIC handshake on the raw
session, after the WebTransport CONNECT, at a WebSocket's admission). The Retry trigger (`Admission::crowded`) and
the bound in all still count every place. **Checked** by server tests only (*not measured*): loopback, the
`wtransport` and quinn test clients, relays from 127.0.0.x standing in for forged sources. 32 dials whose answers are
dropped, from four addresses, under 64 places: one address still opens a 17th session (failed on the parent). Four
Initials forwarded from four addresses and nothing after, under four places: the first two are answered with an
Initial, the last two with a Retry, and two honest sessions open beside them. Mutants, each seen failing: `crowded`
counting established places (the Retry test, the lock-out test, two unit tests); `admit`'s trigger on every place
(the 17th-reader test, a unit test); no mark after the CONNECT, or at either WebSocket admission (the per-address
tests on that carrier). Added 2026-12-27 after the change's review, each seen failing under its mutant:
`an_established_place_is_given_back_however_its_session_ends` (eight places, two an address: two sessions refused for
their origin and two closed by the reader, then three from one address all admitted; fails when `Drop` keeps the
established count), `a_place_marked_established_twice_is_counted_once` (a unit test; fails with the once-only guard
removed) and `raw_quic_sessions_count_as_established` (32 places: 16 raw QUIC sessions from one address, the 17th
refused; fails with no mark after the raw handshake).

**For the owner, in plain words.** Dials that never finish their handshake, which anyone can send from made-up
addresses, could make the server look half full and so cut readers behind one address back to 16 pages. Now only
sessions that have answered count toward that. Made-up dials still count toward the challenge the server sends once
it is half full and toward the 256 in all, so they still cannot fill the server.

## 2026-12-27: the page's leave and return under the back-forward cache, in the gate

The question: `viewer.js`'s `pagehide` close and `persisted` `pageshow` reload (§2026-12-22) could each be removed with
the gate green. Can the gate's `--leave` check (`client/viewer/check.mjs`) see a page left into the cache and restored?

**Why no page was restored here before** (*source*, playwright-core 1.63.0 `lib/coreBundle.js`, `chromiumSwitches`,
read 2026-12-27), quoted:

> `"--disable-back-forward-cache",` `// Avoids surprises like main request not being intercepted during page.goBack().`

**Measured, a plain page** (this 4-core container, playwright 1.63.0, Chromium 159.0.8154.112, 1 run each): with that
switch dropped, a page left for `about:blank` or another origin and gone back to fires a `persisted` `pageshow` on the
full Chromium binary (the one `CHROME_PATH` names in the gate), not on Playwright's headless shell; with the switch, on
neither. A restored page fires no `load`, so `goBack()` must wait for `commit` alone.

**Measured, the viewer under the real cache** (the gate's 3-frame `grey-16` series, the TS client, `--max-sessions-per-address 1`;
a filled reader's page left for `about:blank`, a fresh page filled 1 s later and closed, then `goBack()`; the page must
be restored and then filled as a new page within 15 s):

| browser | unmutated | `pageshow` reload removed | `pagehide` close removed |
| --- | --- | --- | --- |
| Chromium 159, here, 24 runs interleaved (seed 20261227) | green 8/8 | red 8/8, the old page left as it was | green 8/8 |
| Chromium 141, CI's gate, 1 run per push | green 1 of 2; red 1: not restored | red 1: the place not back 1 s after the leave, not restored | not run |

On 159 the browser itself ends the left page's sessions, so the cache cannot show the `pagehide` close. On 141 the page
was restored in 1 of 3 runs, and in one it held its place past 1 s (*theory*, not shown: the sessions not yet ended
when the browser chooses whether to keep the page, an open WebTransport keeping it out, §2026-12-22's source). Three runs
are too few to say how often.

**The check, so** (in the gate since 2026-12-27): the cache's events stand in for it. A page is sent a `persisted`
`pagehide`; 1 s later a fresh page must fill; then it is sent a `persisted` `pageshow` and must become a new page that
fills within 15 s. What the stand-in lacks: the browser's own choice to keep or restore the page, and its freezing of
the page's workers. Chromium 159 here, 18 runs interleaved: unmutated green 6/6, `pageshow` reload removed red 6/6 (no
new page), `pagehide` close removed red 6/6 (the fresh page refused); the two other ways stay green without the close.
CI's gate, Chromium 141, 1 run per push on `claude/viewer-page-cache-test`: unmutated `f19bdf0092` green; `pageshow`
reload removed `64dca31961` red, no new page; `pagehide` close removed `678e6021f4` red at all three ways, the next page
refused. So on 141 the two older ways already caught a missing close, on 159 only the stand-in does. Raw rows: the
runs' job logs (gate, product) and, on `claude/work-ledger`, this check's row directory under `docs/queue/`.

**Owed:** how often 141 under the real cache holds a place past 1 s: the next section.

**For the owner, in plain words.** The page's two lines that handle a reader going back to it (hang up on leaving,
reload on coming back) had no test. Now the gate checks both, by sending the page the two signals a browser sends. The
real browser cache could not be used for the gate: on the gate's older Chrome it kept the page only some of the time.

