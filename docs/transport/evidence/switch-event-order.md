# At a network switch, what does a page hear first, and can a new session leave over Wi-Fi while the old one answers?

*Pre-registered 2026-12-22 by the queue row that ran the emulator's data-off re-check, before any run of this study; the
questions and their decisions are the queue's, quoted below. Behaviour only: no time here is a phone's.*

## Why on the emulator, and its scope

[`emulator-network-switch.md`](emulator-network-switch.md) §Re-check with `mobile_data_always_on` at 0: with that
setting at 0 the emulator ended the session at both switches, one re-dial each, 10 of 10 each way, as the phone did. So
these questions run on it **with the setting at 0**, and their answers hold for that setup only: one runner, `android-36`
x86_64, Chromium `162.0.8232.0` from the snapshot builder (revision `1779747`, not Google Chrome, not the phone's 158),
the emulator's NAT (the server sees one address for both networks). At Wi-Fi's return the emulator keeps the cellular
network for its linger, 30 s; the phone's window is unread.

## The questions (the queue's brief, quoted)

> (1) Does `change` (or `online`) reach the page before `transport.closed`? Before: dialling on the event can pay, and the
> phone measures how much. After or never: `change=redial` cannot win on Wi-Fi lost. (2) When Wi-Fi returns while mobile
> lives, does a session dialled on the event leave over Wi-Fi while the old session still answers? Yes: connect first,
> then let go, is buildable in the page. (3) Does a page's HTTP/3 `fetch` with a response in progress survive the switch,
> on a server that accepts a moved connection (name it; stock nginx is expected to refuse)? No: HTTP/3 `fetch` has no
> advantage here and its phone cell is dropped. Yes: it stays a candidate. *Checked by:* 20 switches each way per
> question; the order of events per switch, not their times; Chromium's source at that version quoted beside each answer.

**(3) is not run here.** It needs a server that answers an HTTP/3 `GET` slowly and accepts a moved connection, and
Chromium told to use QUIC for that origin under a test certificate; the repository has neither (its server speaks
WebTransport only). It stays open, owed to a row of its own.

## Protocol

The data-off cell as run (`android-emulator-data-off.yml` at `f16f7a738`, a one-run workflow, `emulator_switch.sh` with `MOBILE_DATA_ALWAYS_ON=0`,
`--fill 60 --pace 1000`, Wi-Fi off at 8 s and on at 20 s of each round), with three additions:

* **Two arms, interleaved.** `built` (the client as it is) and `built&change=recycle` (on `change` or `online` the
  downloader dials a second session while the first still delivers, then retires the first:
  `client/transport/downloader.js` `recycle()`). 20 rounds, each arm once a round in an order shuffled by seed
  `20261222` (`handover.py --seed`): 20 switches each way per arm.
* **The sockets.** adbd as root; every 1 s, each UDP socket to the server's port from `/proc/net/udp` and `udp6`, named
  by the network whose address it holds (`emulator_networks.py sockets`, `sockets.jsonl`).
* **The order.** `emulator_networks.py order` (`order.jsonl`): per switch, the page's events after it **by the order the
  worker posted them** (`observe.js`, not their times): the first `change`, the first `online`, the `closed` of the
  session open at the switch and how it closed (error or code); the first dial after the switch, whether it was ready
  before that `closed`, and the sockets' networks in the last reading before that dial and in the first reading after its
  ready that holds a new port.

**Prior look, not counted.** The data-off run's 10 rounds (arm `built`) read this way before this page was written:
Wi-Fi to mobile, `change` first in 9 of 10, `closed` first in 1; the return, `change` first in 10 of 10, the `closed`
about 30 s later; no `online` in any. This study counts only its own run.

**Predictions** (*theory*; Chromium at `c3980b7950b4`, the snapshot's `got_revision`). WebTransport's client opens one
connected UDP socket per session on the default network at the dial and watches no network change:
`net/quic/dedicated_web_transport_http3_client.cc` creates it as "`CreateDatagramClientSocket( DatagramSocket::DEFAULT_BIND,
target_network_, …)`" then "`socket_->ConnectAsync( server_address, …)`", and names no network-change observer. A lost
connection reaches the page as `third_party/blink/renderer/modules/webtransport/web_transport.cc`'s "`WebTransportError::Create(
isolate, /*stream_error_code=*/std::nullopt, "Connection lost.", …)`"; `change` comes from
`third_party/blink/renderer/modules/netinfo/network_information.cc`'s "`DispatchEvent(*Event::Create(event_type_names::kChange));`".
The two travel by separate paths, so:

* (1) Wi-Fi lost: a race between the socket's failure and the browser's network notice; mostly `change` first, as in
  the prior look. Wi-Fi back: `change` first in every switch, since the old session lives until the cellular network's
  teardown 30 s later.
* (2) At Wi-Fi's return the recycle arm's new session is dialled on the new default, Wi-Fi, and is ready while the old
  session's socket is still on the cellular network and has not closed with an error.

| question | outcome | what it leads to |
| --- | --- | --- |
| (1), Wi-Fi lost | `change` before `closed` in 20 of 20 | dialling on the event can pay: the phone measures how much |
| (1), Wi-Fi lost | `closed` first in 20 of 20, or no `change` | `change=redial` cannot win on Wi-Fi lost |
| (1), Wi-Fi lost | a mix | a race: dialling on the event can pay only in the share where `change` came first, said with the count |
| (1), Wi-Fi back | `change` before `closed` in 20 of 20 | the event comes while the old session lives: (2) decides what to do with it |
| (2) | 20 of 20: the new socket on `WIFI`, the old on `CELLULAR` in the reading before the dial, the new session ready before the old one's `closed` | yes: connect first, then let go, is buildable in the page (on the emulator's 30 s window) |
| (2) | any switch without a new dial, with the new socket not on `WIFI`, or the old closed by error first | not shown: each switch reported as it fell |

A void round (not started on Wi-Fi, or not done in its budget) is reported and not rerun. A switch whose socket reading
is missing (none before the dial, or none with a new port after its ready) is counted as unread for (2), not as either
answer.

Rows: `switch-event-order/2026-12-22/`.

**A run not counted.** Run 51073121544 started on the push of the tools' commit (`0d33aaf0b`), before this study's
workflow change, as the data-off cell; it was cancelled while installing the emulator, before any round. No row of it
exists.

## Results, 2026-12-22 (*measured*, the counted run)

Run 51073353299 of `android-emulator-data-off.yml` at `e696a266c`, the study's first and only run; `android-36`, Chromium
`162.0.8232.0` (tabs by intent), `mobile_data_always_on` found `1`, set `0`, `0` after the rounds (`always-on.txt`);
checks 1 and 2 as before (two networks, two addresses; 3 of 3 each way). 20 rounds × 2 arms in the seed's order, no
round void, no page failure, 60 frames each; 80 switches. Raw rows:
[`switch-event-order/2026-12-22/`](switch-event-order/2026-12-22/) (`order.jsonl` is the table's source; `server.log`
with its colour codes stripped). Only the order of events is read; no time below is a phone's.

| question | read | result |
| --- | --- | --- |
| (1) Wi-Fi lost, `built` | `change` before the session's `closed` | **20 of 20**; every `closed` an error ("Connection lost."); no `online` |
| (1) Wi-Fi back, `built` | `change` before the session's `closed` | **20 of 20**; 19 closed by error at the cellular network's teardown, 1 not closed before the round ended (below); no `online` |
| (1) both arms | any `online` | none in 80 switches: only `change` reaches the worker |
| (2) Wi-Fi back, `recycle`, as pre-registered | the first dial after the switch: old socket `CELLULAR` before it, new socket `WIFI` after its ready, ready before the old `closed` | **17 of 20**; in 3 (rounds 1, 6, 15) the new socket was on `CELLULAR`: **not shown**, by the table |
| (2), the same 20 switches, every dial | the type the latest `change` before each dial named, and its socket (`emulator_networks.py dials`, `dials.jsonl`) | *not pre-registered*, order only: 24 dials, **every one directly after a `change` naming `cellular`, none after one naming `wifi`** (the `wifi`-naming `change` came after the dial each time). The 3 misses are among the 4 earliest first dials after the return (rounds 1, 5, 6, 15, ordered by the readings' clock); round 5's left on `WIFI`. Those 4 rounds dialled again on a later `change`, also naming `cellular`, and that dial left on `WIFI`; the 16 other first dials left on `WIFI`. *Corrected 2026-12-22, on review:* this row said the 3 misses came "on a `change` still naming `cellular`" and that "the dial on the first `change` naming `wifi`" left over Wi-Fi in 20 of 20; no dial in the run was made on a `change` naming `wifi`, so both are withdrawn |

*The one return not closed.* `built` round 2: the cellular network (id `110`) stayed up past the round's end
(`watch.jsonl`), so the session was still alive when the page closed it. The 30 s linger is not a
fixed window here: something kept that network longer, not read. Read by the data-off page's rule, this switch is a
`kept`; the data-off verdict rested on 10 of 10 and is not changed by it, but this run's `built` arm gives 19 of 20 `died`
at the return, said here.

*Wi-Fi lost in the `recycle` arm* (not a question here): the first `change` started a dial that failed in 16 of 20
switches, the network then being none; a later dial, as the cellular network came up, carried the session on (in 4
the first dial was ready, on `CELLULAR`).

**Answers, with their scope** (the emulator with `mobile_data_always_on` at 0; one runner, one image, Chromium 162 from a
snapshot builder; 20 switches each way per arm).

* **(1) Before.** `change` reached the page's worker before `transport.closed` at every switch both ways; `online` never
  came. By the brief, dialling on the event can pay, and the phone measures how much. *Source* (`c3980b7950b4`): the
  session's socket is made once, "`CreateDatagramClientSocket( DatagramSocket::DEFAULT_BIND, target_network_, …)`", and
  the client file names no network-change observer, so the session learns of the switch only by its own failure, while
  `change` comes from the browser's network notice (`network_information.cc`, "`DispatchEvent(*Event::Create(event_type_names::kChange));`").
  The order is *measured*; that the notice wins the race on a phone is not.
* **(2) Not shown (17 of 20).** A page that recycles on `change` dialled over cellular in 3 of 20 returns. Every dial
  after a return, 24 in all, came on a `change` naming `cellular`, so the type the event names does not separate the 3
  from the 17; what the rows show is that the 3 were among the 4 earliest first dials, and that a later dial in the same
  rounds left over Wi-Fi (*measured*, order only). No trigger that avoids an early dial over cellular is shown.
  *Source* (*theory*, `c3980b7950b4`): the network service asks for no network, passing "`net::handles::kInvalidNetworkHandle,`"
  as the target network (`services/network/web_transport.cc`), "`// An invalid NetworkHandle.`" (`net/base/network_handle.h`);
  the socket is made at the dial, "`CreateDatagramClientSocket( DatagramSocket::DEFAULT_BIND, target_network_, …)`"
  (`dedicated_web_transport_http3_client.cc`), so it takes the route the system holds at that moment, which
  `navigator.connection.type` read at the event does not report. *Corrected 2026-12-22, on review:* this answer said
  dialling on the `change` naming `wifi` left over Wi-Fi in 20 of 20 and that connect first, then let go, looks buildable
  if the page waits for that notice; no dial was made on such a `change`, so both are withdrawn. A trigger for it is a
  new question.
* **(3) Not run** (§The questions); run 2026-12-22 by its own row: [`http3-switch.md`](http3-switch.md), yes on that fixture.

## For the owner, in plain words

The Android emulator now acts like your phone when Wi-Fi drops and comes back, once its "mobile data always active"
setting is off. With that setting, two things were seen in 80 switches on the emulator. First, when Wi-Fi goes or comes
back, the page is told the network changed before the connection breaks, every time, so reacting to that notice could
save the reader a wait (how much is a phone question). Second, opening a new connection when Wi-Fi comes back, before
dropping the old one, went over Wi-Fi in 17 of 20 returns and over mobile data in 3, and those 3 were among the
earliest reconnects after the switch. Every reconnect was started on a notice that still said "cellular", so waiting for
a notice that says "Wi-Fi" was never tried, and no rule for when to start is shown yet (corrected 2026-12-22: this said
waiting for that notice works). The third question, HTTP/3 downloads across a switch, was not run: it
needs a different test server.
