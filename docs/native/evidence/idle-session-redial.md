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

## Counted run (2026-12-24, run 51528024948 at `144119210`, the protocol at `cb8205506`)

*Measured*, behaviour only; fixtures as §Protocol; all 12 idle visits and 3 plain visits ran, none missed or in error.
Raw rows: [`idle-session-redial/run-51528024948-144119210/`](idle-session-redial/run-51528024948-144119210/)
(`idle/idle.jsonl` a row per visit, `*/host/server.out` the server's log).

| arm | next ask's wait, ms (6 visits, sorted) | median | sessions a visit | ended in the idle | server datagrams a visit, median |
| --- | --- | --- | --- | --- | --- |
| **a** | 151.3, 151.4, 151.5, 151.7, 151.8, 252.1 | 151.6 | 2, all 6 | at 30.4–30.7 s, all 6 | 1 849 |
| **b** | 151.4, 151.5, 151.6, 201.8, 201.9, 302.8 | 176.7 | 1, all 6 | none | 1 844 |

* *Limit of the instrument:* the visit polls for the frame every 50 ms, so the waits fall on 50 ms steps and a
  handshake on this loopback (well under 50 ms, *theory*) cannot show. Read as: no difference this fixture can see.
* The predictions hold: **a** dialled only for the ask (no dial while idle), **b**'s session never ended while the app
  ran and ended on the server 30 s after the app was stopped. The datagrams are a frame's (about 900 a frame) and
  the same in both arms (b/a 1.00×); **b**'s pings do not show against them.
* **The plain visits on a** (three, as PR 813's): each one session of 47 800–47 914 datagrams carrying all 56 frames,
  and no other; PR 813's plain twins had the same session and then four connections each, 10–12 datagrams, ended
  "accept control bidi: timed out". *Pass.*

## Verdict (scope: one emulator, Compose, loopback, the wait read to 50 ms)

**a**: a session that ends is dialled again only when the want is not empty. **b** did not answer sooner (its median
is the higher, 2 of its 6 waits under **a**'s median), so the rule gives the tie to the simpler; **b** would also hold
a server session for as long as an idle app runs. Not decided here: the wait on a phone, where the handshake **a** adds
after an idle timeout is one round trip and more (*theory*) and could be measured with a finer clock than the visit's.

*For the owner.* When nobody is looking at new images, the app used to reconnect to the server every 30 seconds for
nothing; now it reconnects only when the reader asks for an image it does not have. Keeping one connection alive
instead was tried side by side on an emulator and was no faster there, so the simpler fix stays. On a real phone the
first image after a long pause may wait one extra round trip; that is not measured.

## The desktop window (2026-12-24, behaviour only)

The window (`client/native/src/window.rs`, `--paint-thread view` and `core`) ran `download` on one session and ended
the process on its error. *Measured* (behaviour, a CI runner, loopback, the server's idle timeout 300 ms):
`view::tests::the_windows_downloader_answers_after_an_idle_timeout` on that path (`f37ce6283`, run 51538063968) fails
with `Ok(Err(connection lost: timed out))` while the viewer is idle, so the window, *by reading*, exits about 30 s after
its reader last asked. The fix is rule **a** in the window's downloader, `native_client::view::redialling`; on the fix
(`6fa29e7f2`, run 51539102795) the test passes and the gate's native part is green with nothing skipped, the window
under Xvfb with every paint thread among it. `sessions` was not reused: it would need the
cache, the depth and the bounded read as three more parameters at its four callers, and it retries a failed dial where
the window ends. No time from this is a reader's; the `ui` paint thread fills the series once and is unchanged.

## A redial asks only what is owed (2026-12-27)

*Found* (*measured*, the React Native trial, run 52020444626 at `334706678` on `claude/react-native-runs-the-page`, PR 1011): with the page's store as
the view, `sessions` redialled after each idle timeout and the new session asked the view's whole last want, delivered
frames included, since the store does not resend its want as frames arrive. Each of 56 frames was delivered about 4
times in the trial's runs. Rule **a** stands; what it asked was wrong.

*The fix* (`claude/native-redial-owed`): `sessions` keeps the want less each frame delivered under it, and a new session
starts from that. The running session is not told, so its asks are unchanged; a new want from the view replaces it whole.
Once all is delivered the owed want is empty and no session is dialled. `download`, `Asking` and the view are unchanged.

*Checked* by `view::tests::a_redial_asks_none_of_the_frames_delivered` (frame 0 delivered, frame 1 held at a decoder,
the session ended by a 300 ms idle timeout: the next session asks frame 1 only, then none, and a later want of frame 0
brings it). It fails on `claude/release-v0` at `2c2fc1849` and on a mutant that never removes a delivered frame, four
runs of each; it passes five runs of five on the fix.

*Counted* (*measured*, protocol in the row's status file before the run; a scratch test, not committed, in
`view.rs`'s test module: the synthetic 56-frame series of `series(56)`, 152 110 frame bytes, the server's idle timeout
300 ms, loopback in one cloud container, the want `0..56` set once and never resent as the store does, each job answered
done at once with no decode; 2.1 s, seven idle timeouts; arms interleaved a b b a b a a b). Rows:
[`idle-session-redial/redial-asks-owed.txt`](idle-session-redial/redial-asks-owed.txt).

| arm | runs | frame bytes delivered per byte needed | deliveries | sessions dialled |
| --- | --- | --- | --- | --- |
| a, the release tip | 4 | 3.00×, all 4 | 168 | 3 |
| b, the fix | 4 | 1.00×, all 4 | 56 | 1 |

Limits: frame payload bytes reaching the decoders, not the wire's (the trial's first fill was 1.04× on the wire, its
framing); **a**'s ratio grows by one fill per idle timeout, so its value is the window's, not a constant; the stand-in
view has no store, no paint and no decode; nothing here is a phone's.

*For the owner.* When a connection went quiet and was replaced, the new one asked the server again for every image the
viewer had asked for at the start, even those it already had, so a series of 56 images came 3 to 4 times. The
downloader now remembers what it has handed on and asks the new connection only for the rest; once everything is in,
it does not reconnect at all. On the test series, before: 3.00× the bytes needed in 2.1 s; after: 1.00×.

## The window's redial asks only what is owed (2026-12-27)

*Found* (*measured*, behaviour only, a scratch test, one cloud container): the window's `redialling` handed each new
session the view's last want, and `window.rs` sends its want only on an intent, never as frames arrive, so an idle
window redialled after each idle timeout and asked its whole last want again: a fill each time without `--cache`, a
decode of each frame from the cache with one. The rule of the section above was not yet true of the window.

*The fix* (`claude/window-redial-owed`): `sessions`' owed want (the view's want less each frame `Done` under it,
replaced whole by a new want) moved into one function, `view::owed`, which both `sessions` and `redialling` start
from; it relays each `Done` to the running session's downloader. `download`, `Asking`, the window and the views are
unchanged; a frame refetched after a failed cache read (`Done.refetch`) stays owed, as before.

*Checked* by `view::tests::the_windows_redial_asks_none_of_the_frames_delivered`, the twin of `sessions`' test for
`redialling`. It fails on `6f9a2ee8ea` 3/3 ("a frame delivered came again") and on the mutant that keeps every frame in
the owed want 3/3, where `sessions`' test fails too; `view::` passes 12/12 in each of three runs on the fix.

*Counted* (*measured*, protocol pushed to the row's status file before the runs, ledger `5293c7c49d`; a scratch test
in `view.rs`'s test module, not committed: `series(4)`, frames 0 and 1 of 4 802 frame bytes, the server's idle timeout
300 ms, loopback, `redialling(.., held 1, cache None, depth 4)`, the want `[0, 1]` set once, each job answered done at
once with no decode, 2.1 s a run; arm a the parent `6f9a2ee8ea`'s `redialling` copied into the test, arm b the fix;
interleaved a b b a b a a b in one process). Rows: [`idle-session-redial/window-redial-asks-owed.txt`](idle-session-redial/window-redial-asks-owed.txt).

| arm | runs | frame bytes delivered per byte needed | deliveries |
| --- | --- | --- | --- |
| a, the parent | 4 | 7.00×, all 4 | 14 |
| b, the fix | 4 | 1.00×, all 4 | 2 |

Limits: frame payload bytes reaching the decoders, not the wire's; **a**'s ratio grows by one fill per idle timeout, so
7.00× is this 2.1 s window's, not a constant; with `--cache` arm a would decode from the cache rather than refetch
(*by reading*, not run); the stand-in view has no store, no paint and no decode; nothing here is a phone's.

*For the owner.* The desktop window had the same fault the trial cores had: when it sat idle, each quiet connection
was replaced by a new one that asked again for every image last requested, even those already shown. It now uses the
same bookkeeping as the trial cores, written once, and asks a new connection only for what is still missing; once all
is in, it does not reconnect. On the test series, before: 7.00× the bytes needed in 2.1 s; after: 1.00×.
