# Upstream draft: quinn's BBR enters ProbeRtt at every new connection's first acknowledgements

**A draft, not sent.** Sending it is the owner's word. It is written from
[`evidence/bbr-clock-at-start.md`](evidence/bbr-clock-at-start.md), whose readings it quotes. The patch it proposes is the one
this server carries, `patches/quinn-proto-0.11.19-bbr-clock-at-start.patch`.

## In plain words

BBR keeps an estimate of the path's shortest round trip and refreshes it every 10 seconds by briefly sending almost
nothing (ProbeRtt). quinn starts the 10-second clock unset and reads unset as expired, so every new BBR controller, a new
connection's or a path's after a migration to a new address, enters ProbeRtt at its first batch of acknowledgements, before
it has measured anything. For about 200 ms and a round trip it holds a window of four packets. On a fast link that is most
of the time to the first useful bytes.

## The text for the issue

> **BBR: a new controller enters ProbeRtt at its first ACK, because the min-RTT clock starts unset**
>
> In `quinn-proto` 0.11.19, `src/congestion/bbr/mod.rs`, `is_min_rtt_expired` returns `true` while
> `probe_rtt_last_started_at` is `None`, and `Bbr::new` leaves it `None`. So the first `on_end_acks` that is not app-limited
> moves every new controller into `Mode::ProbeRtt` and its window to the ProbeRtt minimum, held for 200 ms plus a round
> trip once in-flight bytes fall under it.
>
> Other BBR implementations start the clock with the controller: draft-cardwell-iccrg-bbr-congestion-control-00
> `BBRInit()` sets `BBR.rtprop_stamp = Now()`; Linux `tcp_bbr.c` `bbr_init` sets `bbr->min_rtt_stamp = tcp_jiffies32`;
> Chromium's `BbrSender::MaybeUpdateMinRtt` does not expire a min RTT "if none was ever available".
>
> Starting the clock alone is not enough in quinn: `min_rtt` starts at zero and `on_ack` replaces it only when the clock
> has expired or a lower sample arrives, so for 10 s it would stay zero and the target window with it. The first sample has
> to be taken while none is held, as Chromium does.
>
> Measured with a WebTransport server on quinn 0.11 and Chrome on a shaped veth link (1000 and 300 Mbit/s, 40 ms): the
> first frame (about 2 MB) arrived ≥ 350 ms after its request in 32 of 40 visits unpatched and in 0 of 40 patched, median 269–278 ms
> against 485–486 ms. With a native quinn client on an emulated 20 Mbit/s, 80 ms link, every new connection's controller
> entered ProbeRtt within its first 2 s unpatched (72 of 72) and none patched.
>
> A possible fix, keeping `Bbr::new`'s signature:
>
> ```diff
> @@ impl Controller for Bbr {
> -        if self.is_min_rtt_expired(now, app_limited) || self.min_rtt > rtt.min() {
> +        if self.min_rtt.is_zero() || self.is_min_rtt_expired(now, app_limited) || self.min_rtt > rtt.min() {
>              self.min_rtt = rtt.min();
>          }
> @@ impl ControllerFactory for BbrConfig {
> -    fn build(self: Arc<Self>, _now: Instant, current_mtu: u16) -> Box<dyn Controller> {
> -        Box::new(Bbr::new(self, current_mtu))
> +    fn build(self: Arc<Self>, now: Instant, current_mtu: u16) -> Box<dyn Controller> {
> +        let mut bbr = Bbr::new(self, current_mtu);
> +        bbr.probe_rtt_last_started_at = Some(now);
> +        Box::new(bbr)
>      }
> ```
>
> Setting the stamp in `Bbr::new` instead (taking `now`) is the same behaviour and changes a public signature. A test:
> build a controller, `on_sent` one packet, `on_end_acks` 5 ms later: the mode stays `Startup`; 10 005 ms later it is
> `ProbeRtt`.
>
> One thing the fix does not change: `on_ack` runs before the `RttEstimator` takes the same ACK's sample, so the first
> `rtt.min()` a controller sees is the configured initial RTT (333 ms by default), with or without the fix. On a path
> slower than that, BBR's min RTT stays at the initial RTT for 10 s. That may deserve its own issue.

## What is not claimed

The numbers are a lab rig's, not a real link's. On a shallow queue and with 1 % random loss (the evidence page's §5) the
patched build also sent 0.03–0.11 more bytes for each byte needed than the unpatched one, its Startup's overshoot starting
sooner; the issue's text does not claim the fix is free there. Nothing here was measured past the first 2 s of a
connection.
