# A client that never calls `rebind` loses its network: what decides whether its connection goes on, and how soon?

*2026-12-31. Lab only: `lab/migration/`, one cloud container, veth links, quinn 0.11.11 / quinn-proto 0.11.19 as the
release locks them. Behaviour, not a phone's times. Builds on [`lab/migration/README.md`](../../../lab/migration/README.md)
(its first table: a wildcard-bound quinn client moves to the other link without `Endpoint::rebind`).*

## 1. The question and the expected answer

*Expected, to be tried and not assumed:* the connection goes on when the client sends its next packet, if by then a
route exists and the idle limit has not passed. It decides what a client of ours must set (a keep-alive, and how long)
and how long a reader waits.

## 2. A client that only receives: theory and predictions (*theory*, pushed 2026-12-31 before any run)

A client that sends nothing of its own moves only when it sends something the server sees from the new address. With no
keep-alive, the only thing it sends unprompted is an acknowledgement it still owes, or a flow-control update.

*Source, quinn-proto 0.11.19:* the default `ack_eliciting_threshold` is 1 (`config/transport.rs:546`), and an immediate
ACK is required once the ack-eliciting packets since the last ACK *exceed* it
(`connection/spaces.rs:719–721`), that is, at the second; a lone one arms the `max_ack_delay` timer
(`:727–730`), 25 ms by default (`transport_parameters.rs:60`).

So an ACK is owed from a lone packet's arrival until the next packet or 25 ms, whichever is first. A cut that finds one
owed moves the client within about 25 ms; a cut that finds none leaves it silent until its idle limit. If the cut falls
at a moment spread evenly over the spacing between the server's single packets, the share that move is the share of
time an ACK is owed:

| server's packets | ACK owed | predicted share of 40 cuts that move |
| --- | --- | --- |
| one each 10 ms | half the time (after the odd packet, 10 ms) | 1/2, 20 of 40 |
| one each 50 ms | 25 ms of each 50 | 1/2, 20 of 40 |
| one each 100 ms | 25 ms of each 100 | 1/4, 10 of 40 |
| a download at full speed | almost always; flow-control updates are owed too, and an unanswered one is sent again (RFC 9002 §6.2) | close to 40 of 40 |

The share is a property of the traffic, not of quinn: any stack that delays its ACKs has such a window; its size is
its ACK delay and its threshold.

*Results: §3, once run.*
