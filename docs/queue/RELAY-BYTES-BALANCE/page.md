# RELAY-BYTES-BALANCE: which count is wrong, and what the server sends per byte needed

2026-12-27, one cloud container (4 cores), no phone. Behaviour and byte counts only; no time is quoted.

**Decision.** Whether `lab/release-whole`'s "bytes sent for each byte needed" can be quoted under the owner's rule
(bytes as sent for each byte needed), and if not, what replaces it on the pages that quoted it.

## Cause (read in the source, `lab/scripts/link_impair.py` at `2af1a74c7`)

* `Pipe.offer` drops an overflow (`self.overflowed += 1; self.bytes[2] += size; return`) **before**
  `link.count(flow, size, …)`. So the `flow client … bytes` line `run.mjs` sums into `toClientBytes` counts only
  packets the queue accepted, that is, **delivered** to the client.
* The udp tally's `server->client sent N` is `Pipe.sent`, counted in `ready()` as packets leave the relay toward
  the client: also **delivered**, not what the server sent.
* `run.mjs` set `sentPerNeeded = toClientBytes / needed`: delivered bytes per byte needed.

Both counts are right; the ratio was misnamed. A dropped packet is not in the delivered bytes; its resend is.
The server sent delivered + lost + overflowed + codel bytes. Plus one count no relay line holds: a datagram the
kernel drops from the relay's socket buffer before the relay reads it (`/proc/net/snmp` `Udp: RcvbufErrors`);
this container's count was 1 378 before any visit, all from `link_impair_check.sh`'s floods.

So the parent page's "no room for 2.7 MB sent again" reasoned from a delivered count as if it were a sent one:
1.02 × needed delivered + ~1 850 × 1 452 B overflowed (~0.044 × needed) ≈ **1.06 × needed sent** (derived).

## Recomputed from the rows on file (derived)

Sent = (`toClientBytes` + 1 452 B × (`s2c` lost + overflowed)) ÷ needed, needed = `toClientBytes` ÷ the old
`sentPerNeeded`. The 1 452 B per dropped packet is the parent row's drop log; a smaller dropped packet makes the
figure an upper bound. No row lost a packet to the loss model (`s2c` lost 0 everywhere). Medians of 5 rounds;
every cell in `recomputed.txt` (by `recompute.py`, rows of `lab/release-whole/rows/` at `2af1a74c7`).

| rows | arm | delivered ÷ needed | **sent ÷ needed** |
|---|---|---|---|
| cellular (three commits) | v0 | 1.02–1.18 | **1.02–2.01** (open 1.02, scroll 1.74, restart 2.01) |
| | g13 | 1.02–1.18 | **1.02–1.99** (open 1.99, scroll 1.80, refused 1.70) |
| | next (`cubic-restart`) | 1.02–1.09 | **1.02–1.13** (open, scroll, refused 1.06; jump 1.13; restart 1.12) |
| Wi-Fi (three commits) | v0, g13 | 1.02–1.08 | 1.02–1.09 (no overflow but v0's jump) |
| | next | 1.02–1.11 | **1.02–1.18** (open 1.09, jump 1.18, restart 1.17) |
| first flight, cellular | `cubic-restart` 12 000 / 38 400 / 240 000 | 1.02, jump 1.09 | **1.06, jump 1.13**, in all three |
| | `bbr` | 1.02–1.18 | **1.02–1.70** (scroll 1.70, jump 1.49) |
| first flight, Wi-Fi | `cubic-restart`, three | 1.02, jump 1.13 | **1.09, jump 1.20** |
| | `bbr` | 1.02–1.10 | 1.02–1.10 (no overflow) |
| pause, restart, 10 and 32 packets | `cubic-restart`, three | 1.02–1.09 | **1.02–1.13** (pause 1.02, restart 1.11) |
| | `bbr` | 1.02–1.11 | **1.02–1.97** (open 1.97 at 10, 1.90 at 32; restart 1.66) |

The three `cubic-restart` first flights stay equal to each other in sent bytes as in delivered (overflow 1 850–1 861
each), so no verdict between them moves. What moves is every comparison against the other controllers on cellular:
plain Cubic's (v0, g13) and `bbr`'s visits send up to about twice the bytes they need behind this relay's queue,
where the pages said 1.02–1.18. (Every row here ran behind the relay's 1.29 MB byte limit, per
FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE-REVIEW's B1, so the depth labels 10 and 32 do not describe the queue.)

## Fix (`lab/`, `claude/relay-bytes-balance`)

* `link_impair.py`: the udp plane prints `udp bytes :PORT client->server delivered … lost … overflowed … codel … |
  server->client …` from the byte counts `Pipe` already kept (the tun plane's line, the same counts). The new line
  matches none of the regexes other harnesses read the tally with (`server->client sent`, `udp :\d+`).
* `run.mjs`: `sentPerNeeded` is the four server->client byte counts over needed; `deliveredPerNeeded` keeps the old
  read; `kernelDrops` is the visit's `RcvbufErrors` delta. `summary.py` prints both ratios and `—` for an old row's sent.
* `link_impair_check.sh`: through 15 000 B of queue, 500 × 1 000 B in: delivered 15 000–17 000 and the four counts
  together exactly 500 000.

## Results

*Pending in this file:* the check's mutant, one visit with the three counts side by side.
