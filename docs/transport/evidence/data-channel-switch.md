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
