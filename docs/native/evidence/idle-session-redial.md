# An idle viewer's session: dial again on the next ask, or keep it alive

Pre-registered 2026-12-24 by the session that builds both arms, before the first counted run; the commit that adds
this page is cited in the result.

## The question and what it decides

*Found* ([`old-connection-after-change.md`](https://github.com/dary-dc/wt-pacs/blob/afb5c5a1d46b1cab494cf2d345ccea94db029e06/docs/native/evidence/old-connection-after-change.md)
§Counted run, *Beside the question*, PR 813, measured on one emulator under Compose): once the fill is done the
session ends by QUIC's idle timeout (30 s) and the trial cores dial again at once, every 30.5 s, each new connection
10–12 datagrams, asked nothing, ended by the server as "accept control bidi: timed out".

*Decides:* how a native viewer that holds what it wants spends nothing, and what its next ask then waits.

| arm | what it is | theory |
| --- | --- | --- |
| **a** | a session that ends is dialled again only once the want is not empty (`native_client::view::sessions`) | nothing sent while idle; the next ask after an idle timeout waits one handshake more |
| **b** | **a** and quinn's keep-alive, `keep_alive_interval` 10 s under the 30 s idle timeout, in `client/native/src/transport.rs` | one small packet each way every 10 s while idle, the server holding the session; no handshake on the next ask |

*Outcomes.* **b**'s median wait more than 20 ms under **a**'s, and 5 of its 6 waits under **a**'s median: **b** is
worth its cost and is proposed with its packets per idle minute stated. Otherwise a tie: **a** wins,
being simpler (no packet and no server session while idle).

*Predictions (theory).* **a**: two sessions a visit (the first ended by the idle timeout about 30 s into the 60 s
idle, the second dialled by the ask), the ask's wait one handshake more than **b**'s: on the emulator's loopback to the
runner a few ms, inside the noise. **b**: one session a visit, never ended during it. *Refuted if* **a** dials while
idle, or **b**'s session ends during the idle.

## Protocol

* **Fixtures.** The demo's first set (`dbts_a1`, as `scripts/demo-series.sh` makes it); the Compose app
  (`lab/compose-app`) on an Android 36 x86_64 emulator (Google APIs image, Pixel 6 profile, KVM) on a GitHub
  `ubuntu-24.04` runner; the server (`series-server --raw-quic`) on the runner, reached at `10.0.2.2`; no shaping.
  *Limits:* an emulator and a loopback path: **behaviour only**, no time from it is a phone's; a handshake there costs
  well under a phone's RTT, so a tie here says nothing of a phone's wait.
* **The idle visit** (`Visit.kt`, kind `idle`): frame 0 alone (reach 1), held and painted; 60 s with nothing asked;
  then frame `n/2` alone, and the wait from that ask to the frame held (`waitMs`). Dials and session ends from the
  core's events; each connection's datagrams from the server's log (`sessions.py` at PR 813's
  `afb5c5a1`).
* **Order.** Both arms' apps built in one job; 12 visits on one emulator in the seeded order
  `a a b b b a a a b b b a` (Python's `random.Random(20261224)` shuffling six of each); each visit installs its arm's
  app anew. The six waits of each arm are compared by median and by rank, as *Outcomes* says.
* **Then Compose's plain visits** as PR 813 ran them (`compose_change.sh` at `d42cd7d0`, three `plain` visits, the
  token bucket at a frame per 2 s), on arm **a**: *pass* when no session in them ends "accept control bidi: timed out".
* **Misses.** A visit without `idle.json` or with an error is reported, not dropped, and not counted; a run that does
  not reach the visits (a build or boot failure) is not counted.
* Workflow: `.github/workflows/idle-session-redial.yml` on `claude/idle-session-redial`; raw rows in
  [`idle-session-redial/`](idle-session-redial/).
