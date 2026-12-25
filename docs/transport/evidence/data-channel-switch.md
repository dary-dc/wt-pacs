# Does a WebRTC data channel, its ICE restarted at a network change, keep its association where WebTransport is re-dialled?

*Pre-registered 2026-12-23 by the queue row that builds the rig, before any run.* Candidate H of
[`docs/native/evidence/candidate-discovery.md`](../../native/evidence/candidate-discovery.md) (§2.6, §3): "a WebRTC data
channel with ICE restart", the one family listed that would keep a browser's continuity on iOS with no app. No switch
had run with it. Behaviour only: no time from this rig is a phone's ([`emulator-network-switch.md`](emulator-network-switch.md)).

## The decision

| outcome | what it leads to |
| --- | --- |
| the channel `kept` at every switch, both ways, no byte lost | H earns a cell in the phone's one sitting and a line in `design.md` |
| the channel `closed` at every switch | H is out for the network change, the order of events below as its reason; Safari and iOS stay its open scope |
| mixed | H earns a phone cell to read the closes, no design line; the closes' order of events stated |

## Protocol

**The rig.** [`emulator_switch.sh`](../../../lab/session-survival/emulator_switch.sh) as the no-cellular run of
`docs/transport/evidence/http3-switch.md` (on `claude/http3-switch-emulated` at `a8afb103d`) ran it: GitHub's `ubuntu-24.04`
runner with KVM, `system-images;android-36;google_apis;x86_64`, the Chromium snapshot `1779747`
(`ChromePublic.apk`, its SHA-256 kept beside the rows), `mobile_data_always_on` set to 0 and cellular's holders disabled,
so that cellular is down while Wi-Fi is the default, as on the phone. [`handover.py`](../../../lab/session-survival/handover.py)
drives the rounds (the rig's three files, `emulator_switch.sh` and `emulator_networks.py` with its test, are that branch's,
with the data channel's peer added): Wi-Fi off 8 s after the page is ready, on at 20 s, 60 asks one every 1 000 ms, 100 KB frames.

**Two arms, interleaved.** Each of **10 rounds** runs both, their order shuffled by `--seed 20261223`:

* `built`: the product's client over WebTransport to the product's server on the runner (the comparator: it re-dials).
* `datachannel`: [`lab/data-channel/`](../../../lab/data-channel/): the page opens an `RTCPeerConnection` and one
  ordered, reliable data channel to a peer on the runner, asks frame `i` by sending `i`, and checks each 102 400-byte
  answer whole (its index, its length, its fill byte). It calls `restartIce()` at each `navigator.connection` change
  and at a send that throws. The peer is a second page, in the runner's Google Chrome headless, with its host
  candidates unhidden (`--disable-features=WebRtcHideLocalIpsWithMdns`) so the emulator's Chromium can reach it; the
  offers and answers go through [`signalling.py`](../../../lab/data-channel/signalling.py) on the runner over `adb reverse`.

**Read per switch** (the span from a switch to the next, the last to the round's end):

* `datachannel`: `kept` (the channel never left `open` in the span), else `closed`; the bytes lost (frames asked in the
  span that never arrived whole, × 102 400); the restarts called and why; the order of events: the connection's
  changes, ICE's and the connection's states, the selected candidate pair's local network type, each restart, offer
  and answer, the channel's state.
* `built`: `handover.py summary`'s outcome (`died`, `moved`, `kept`), its re-dials and failed frames.

A round `void` (not done in budget, or not started on Wi-Fi) is reported, not rerun. A run that fails before round 0 is
a setup run and counts nothing; the first run to reach round 0 is the counted run.

## Predictions (*theory*)

1. `built` `died` at every switch with one re-dial, as in the no-cellular run's 20 of 20 each way. Refuted by a `kept`
   or a `moved`.
2. `datachannel` `kept` at every switch, no byte lost. The channel's SCTP association runs over DTLS over ICE's
   selected pair; a restart gathers new candidates and changes the pair without a new DTLS or SCTP handshake, and an
   outage of a few seconds sits inside SCTP's retransmission budget (Chromium's values not read). Refuted by a
   `closed` or a byte lost.
3. ICE leaves `connected` at Wi-Fi's loss and comes back once cellular is up and the restart's answer is set; the
   pair's local network type goes from Wi-Fi to cellular and back. Whether Chromium changes the pair before the page's
   restart (it gathers on a new network by itself) is not predicted: the order is read.

## Fixtures and limits

One runner, one image, one Chromium build on the emulator and one Google Chrome on the runner. The offers and answers
cross `adb reverse`, not the switched network: on a phone they would cross the new network, so this rig favours the
data channel by the restart's signalling (*derived*). The emulator's NAT gives the runner one address for both networks
(`emulator-network-switch.md`). Safari, iOS and a peer that is not a browser (a server's ICE-lite agent) are not shown.
No time from this rig is a phone's or a reader's wait.

## Results, 2026-12-23 (*measured*, the counted run)

The page was pushed at `a6ba864bc`; its last edits before the run (a file's name, the rig's provenance) are at
`486fd6cf3`, the run's commit. Run 51254030398 of `android-emulator-data-channel` (the one-run workflow, at `92de2c1c5`), the workflow's first: no setup run.
Chromium `162.0.8232.0` (`org.chromium.chrome`) on `android-36`; the peer in Google Chrome `158.0.8127.88` on the runner;
`mobile_data_always_on` 0, the search app's `REQUEST` for cellular disabled, cellular down before round 0 and at the last
reading before every drop, a new cellular network inside each round (`rounds.jsonl`). 10 rounds, both arms in each in the
seed's order, no round void, no page failure. Raw rows: [`data-channel-switch/2026-12-23/`](data-channel-switch/2026-12-23/) (`emulator.log` at `92de2c1c5`)
(`server.log` with its colour codes stripped, the runner's address masked in `peer-browser.log`; the rest as the run
wrote it); `summary.txt` is `handover.py summary` at the run's commit.

| switch | data channel | WebTransport (`built`) |
| --- | --- | --- |
| Wi-Fi lost, no cellular up | **`kept` 10 of 10**, no byte lost | `died` 10 of 10, one re-dial each, no frame failed |
| Wi-Fi back | **`kept` 10 of 10**, no byte lost | `died` 10 of 10, one re-dial each, no frame failed |

Every data channel round landed 60 of 60 frames whole (6 144 000 bytes), the channel open from its first frame to the
page's own close; every offer answered (4 to 7 a round), no negotiation failed.

**The order at a drop** (the page's clock from its stamp of the drop's command; round 0, the others alike):
`navigator.connection` to `none` at 0.2 s and to `cellular` at 0.5 s, each change a restart (6 to 10 restarts a drop, 2 or
3 a return); a new selected pair (local `prflx`, remote `host`) at 0.6 s; the next frame at 1.0 s. Across the rounds the first new
pair came 0.4 to 1.0 s after the drop. ICE and the
connection stayed `connected` throughout, in every round: Chromium reported no `disconnected`, so prediction 3's first
half is **refuted**. Its second half is not read: Chromium's stats give the local candidate's network type as
`unknown`. *Derived:* with Wi-Fi off and no other network up, the frames after a drop crossed the new cellular network.
Whether Chromium would have changed the pair without the page's restarts is not read (each pair change came after a
restart's answer).

**The longest wait for a frame at each switch** (*measured*, the emulator's clock; arms interleaved on one runner, so
compared only between them; no phone's or reader's time):

| switch | data channel, least / middle / most | WebTransport |
| --- | --- | --- |
| Wi-Fi lost | 44 / 1 313 / 3 261 ms | 13 / 14 / 31 ms |
| Wi-Fi back | 29 / 93 / 192 ms | 24 / 26 / 74 ms |

*Derived:* at one ask a second, the re-dial landed between asks, while the channel's frame asked across the drop waited
for SCTP to send it again on the new pair (*theory*: SCTP's retransmission timer; Chromium's values not read).

### Verdict

**Kept**, on this fixture: a WebRTC data channel with ICE restarted at each change kept its association, and every byte,
across 10 of 10 drops with no cellular up and 10 of 10 returns, where the WebTransport session beside it in the same
rounds died and was re-dialled at every switch. By the decision above, H earns a cell in the phone's one sitting and a
line in `design.md`. The verdict does not say the reader waits less: on this rig the frame asked across a drop waited
longer on the channel than on the re-dial. Its scope: one emulator image, Chromium 162 against a browser peer, the
signalling outside the switched network (it favours the channel), a pace of one ask a second; Safari, iOS and a server's
ICE agent are not shown.

*For the owner, in plain words:* the browser's other real-time connection, the one video calls use, survived every
Wi-Fi switch on the emulator without being rebuilt, while the product's connection had to be rebuilt each time. That
makes it worth one test on the phone, where it matters most for iPhones, which have no other way to keep a connection
alive across a switch without an app. It did not make the reader wait less here: a frame asked during the switch typically waited about a
second longer on the data channel, which had to resend it, than on the rebuilt connection; no frame was lost on either. Nothing in the product changes from this.
