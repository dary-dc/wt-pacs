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

## Results (measured, 2026-12-27)

*Fixtures and limits:* one cloud container (4 cores), headless Chromium, the userspace relay on loopback with the cellular
link of `run.mjs` (its queue as every row on file had it), one server build (`claude/release-next` `edf816bd5`, release),
the 64-frame synthetic series of `fixture.py` (61 858 122 B needed a fresh visit), one round, `open` and `jump`, arms
`cubic-restart` (no flag) and `bbr` (`--congestion bbr`). Behaviour and bytes only; no time quoted.

**The three counts side by side**, first pass (`visit-with-drop-log.jsonl`: `run.mjs` at `ab9c0bf0c` with `--drop-log`
added to its relay for this pass only, not committed):

| visit | drop log: overflow packets, bytes | relay bytes line: overflowed | relay packet line: overflowed | kernel `RcvbufErrors` |
|---|---|---|---|---|
| `cubic-restart` open | 1 852, 2 689 104 (all 1 452 B) | 2 689 104 | 1 852 | 0 |
| `cubic-restart` jump | 1 853, 2 690 556 (all 1 452 B) | 2 690 556 | 1 853 | 0 |
| `bbr` open | 28 561, 41 456 090 (28 507 of 1 452 B) | 41 456 090 | 28 561 | 0 |
| `bbr` jump | 0 | 0 | 0 | 0 |

The three agree exactly; no datagram was lost between the server and the relay. One more thing seen: in `jump` the bytes
line's *delivered* (counted leaving the relay) is up to 0.9 MB under the flow tally (counted entering the queue): bytes still
queued when the relay is stopped after the visit. So `sentPerNeeded` is the flow tally plus the drops (`1824e8b1a`).

**Second pass, the committed harness** (`lab/release-whole/rows/relay-bytes-balance.jsonl` at `1824e8b1a`; `summary.py`):

| cell | arm | delivered ÷ needed | sent ÷ needed | overflowed packets | kernel drops |
|---|---|---|---|---|---|
| open | `cubic-restart` | 1.02 | **1.06** | 1 850 | 0 |
| open | `bbr` | 1.02 | **1.82** | 34 135 | 0 |
| jump | `cubic-restart` | 1.09 | **1.13** | 1 848 | 0 |
| jump | `bbr` | 1.13 | **1.51** | 16 396 | 0 |

Both match the derived recomputation above for `cubic-restart` (1.06, 1.13) and fall in its range for `bbr` (one round).

**The check:** `link_impair_check.sh` at `ab9c0bf0c`: bytes delivered 15 000, sent 500 000, ok. Its mutant (the bytes line's
overflowed printed as 0): sent 15 000, FAIL. Three other checks failed in both runs (Gilbert-Elliott delivered, survivors on
the 1 200 kbit trace, the neighbour's time), in code this row did not touch, on a container also building.

## Verdict (scope: this relay, this container, one series)

Neither count was wrong: both were **delivered** bytes. The harness's "sent" was misnamed, and every `bytes sent for each
byte needed` it quoted was bytes delivered. What the server really sends, behind this relay's cellular queue: 1.06 a fresh
visit, 1.13 with a jump, under `cubic-restart`; plain Cubic (v0, g13) and `bbr` up to about 2.0 (derived), `bbr` 1.5–1.8
(measured, one round). Corrected in place on RELEASE-NEXT-WHOLE's, FIRST-PICTURE-UNDER-CUBIC-RESTART's and
FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE's pages and status files (`dffbd8027`). No verdict between the three `cubic-restart`
first flights moves. The waste itself (slow start overrunning the queue, ~4 % of the needed bytes sent twice under
`cubic-restart`) is the controller's, already the subject of CUBIC-ON-A-DEEP-QUEUE; no fix row here.

**For the owner, in plain words:** the test rig was counting the bytes that reached the phone and calling them the bytes the
server sent. Packets the simulated network threw away and the server had to send again were left out. With them counted, the
release candidate's controller sends about 6 % more than the picture needs on a fresh visit and 13 % when the reader jumps
to the end, not 2 % and 9 %; the older controllers send up to twice what is needed on the simulated cellular link, not the
2–18 % the pages said. The rig now counts both, and the pages that quoted the old figures say so where they quoted them.
