# Review of SHORT-QUEUE-FILL-CAUSE: protocol

Row SHORT-QUEUE-FILL-CAUSE-REVIEW (`docs/queue-measure-2026-12-22.md`), blind: this session wrote none of the work.
Pushed before the first counted visit.

## Decision

Does the row's cause hold: is the 10-packet queue's loss quinn's pacing burst?

| outcome | leads to |
| --- | --- |
| reproduced and the burst floor lowered fills behind 10 packets | the cause stands; the verdict's "no fix" rests on its sources, its "out of reach" is reread |
| reproduced, the lowered floor still does not fill | the cause is incomplete: a fix row for the reading |
| not reproduced | the row's read is a blocker |

## Fixtures

`claude/first-flight-pause-short-queue` `751595282` (docs-only past the row's `b6a80f592`), `series-server` release
built in this container; `fixture.py` series (64 frames, 61 858 122 B); `link_impair.py` cellular (103/19 Mbit/s,
23 ms each way). The row's own `diag/relay-arrivals.diff` and `diag/run-relay-extra.diff` applied in scratch.
Variant `b5`: the same tree, quinn-proto's `MIN_BURST_SIZE` 10 → 5 by a `sed` after the patches in
`scripts/patch_crate.sh` (scratch, a probe of the cause, not a proposed fix). One 4-core cloud container, headless
Chromium, one flow; container times only between arms interleaved here.

## Step R, reproduce (one visit, not counted)

`--congestion cubic-restart`, `--queue-pkts 10`, `open`, base build, arrival and drop logs; read with the row's
`diag/bursts.py`. P-R: every overflow falls in a burst of 11 or more packets; none in a burst of 10 or fewer.

## Step C, counted

Arms `base` and `b5`, both `--congestion cubic-restart`; `open`; `--queue-pkts 10`, 3 rounds; then the link's own
100 ms queue, 2 rounds; `run.mjs`'s seeded order, seed `short-queue-fill-cause-review-2026-12-27/<cell>`.

* P-C1 (theory: a 5-MTU burst plus a refill's one or two stays within 10): `b5` fills behind 10 packets in 2 of 3
  rounds and `base` in none. Refuted by `b5` filling in fewer than 2.
* P-C2: behind the 100 ms queue the two fill within 25 % of each other (information on what the floor costs, not
  a fix's timing).

## Results

Fixtures and limits as above; relay self-timing p99 0.24–0.32 ms on every visit, none void; every frame exact.

**Read against the row's work.** Protocol `922d31f1c` precedes its rows `ed4642ca1` on `claude/work-ledger`. Its
`diag/bursts.py` on its own logs gives its table: `cubic-restart` 3 362 bursts, 595 of 10, 94 of 11 and 3 of 12, 96
overflows in 95 bursts, all of 11 or 12; `cubic` 100 overflows in 95 bursts of 11 to 15. Of the bursts of 11 or more,
2 (each arm) lost nothing, so the table's "95 bursts, every one of them" means every overflow's burst, not every long
burst (m3). Counting every packet (not only those over 1 000 B), no overflow's burst holds a small packet, and the long
bursts carry 10 to 14 MTUs of bytes, 11 in all but 6 (**measured**, `diag/`): more than the 10-MTU bucket, so a refill during the burst,
as the row read. The step-2 rows give its table (frames, fills, overflowed) exactly.

**Source read** (quinn-proto 0.11.19 `connection/pacing.rs`, **theory**): `optimal_capacity` clamps
`window × 2 ms / RTT` to `MIN_BURST_SIZE * mtu` … `MAX_BURST_SIZE * mtu` with `const MIN_BURST_SIZE: u64 = 10;`;
`delay()` adds tokens for the time since `prev` and moves `prev` only when the bucket is short, so a bucket left
partly full since an earlier wait refills mid-burst. Unchanged on quinn's `main` (read 2026-12-27:
`const MIN_BURST_SIZE: u64 = 10;`); 0.11.19 is crates.io's newest.

**Step R, reproduced** (`repro/`, one visit, base, `cubic-restart`, behind 10): 30 of 64 frames in 60 s, 100
overflows of 20 722 sent; all 100 fall in the 98 bursts of 11 to 13 packets, every one of which lost one; none in the
3 221 bursts of 10 or fewer. Read lag p99 156 µs. P-R held.

**Step C, counted** (`rows/`, `cubic-restart` both, interleaved):

| queue | arm | rounds 0, 1, 2 | overflowed of sent (server to client) |
| --- | --- | --- | --- |
| 10 packets | `base` | 28, 29, 31 of 64 frames in 60 s | 107 of 19 370, 102 of 19 977, 102 of 21 175 |
| 10 packets | `b5` (burst floor 5) | fill 12.5, 16.5, 12.4 s | 123 of 43 390, 127 of 43 379, 162 of 43 390 |
| 100 ms | `base` | fill 5.33, 5.32 s | — |
| 100 ms | `b5` | fill 5.34, 5.34 s | — |

* **P-C1 held**: halving quinn's burst floor alone turns 28–31 frames into a fill in 12–17 s behind 10 packets; the
  overflow rate falls from ~0.5 % to ~0.3 %. The cause is the burst (**measured**, this scope).
* **P-C2 held**: behind the link's own 100 ms queue the floor costs nothing measurable (+0.2 %, within the tie).

**Sources** (re-read 2026-12-27): Prause & Akselrod (PDF) and Irazabal et al. (PDF) read in full text, the quoted
sentences verbatim. Ericsson's page served this container a 5 KB stub; a fetching tool's extract gave the quoted
sentence "radio base stations are typically provisioned with large buffers." (not seen in raw text here).
The V0 default is BBR (`claude/release-v0` `tuning.rs`: "The default, BBR, starts at quinn's 240 000 bytes").

**PR 1063** (`5c8d11a8a`, docs only): merged onto `claude/release-v0` `2c2fc1849` in scratch with no conflict; line docs
within 12 288 B; `check_links.py` 3 unresolved, the base's same 3; CI on the commit green (gate, gate (product),
parts, deploy).

## Findings

No blocker. Minors (for the gather of minors, no fix row):

* **m1.** "out of reach of the public `Controller` trait" / "private `MIN_BURST_SIZE`": true of the trait, but the
  repository already patches quinn-proto 0.11.19 (`scripts/patch_crate.sh`, three patches in `patches/`), so a
  one-line patch reaches it, as step C did. The "no fix owed" verdict stands on its other leg only: readers' radio
  queues are deep (sourced), the default controller is BBR, and a 10-packet queue elsewhere is unsourced. The
  evidence file should say so.
* **m2.** The 100 ms cell shows a 5-MTU floor costs nothing here; behind 10 packets it does not reach the 16-packet
  fill (12–17 s against 7.4–9.2 s), so a floor change would be a partial cure for an unsourced case. Recorded, not
  proposed (`CLAUDE.md`: no build for a future that may not arrive).
* **m3.** The page's table: "95 bursts, every one of them" reads as every long burst; 97 long bursts, 95 lost one.

Ready to merge: `claude/short-queue-fill-cause`, `5c8d11a8a` (PR 1063), m1 to be gathered.

**For the owner, in plain words:** I rebuilt the server and ran the same visit behind a 10-packet buffer: it showed
30 of 64 frames in a minute, and every one of its 100 drops fell in a clump of 11 or more packets, never in a smaller
one. Then I changed only the network library's smallest clump from 10 packets to 5: the same link filled all 64
frames in 12 to 17 s, and behind a normal buffer that change made no difference (5.3 s both). So the cause is the
library's clumps, as the row said. One correction: the row said that setting is out of our reach, but we already
patch that library, so it is a one-line change if a short buffer ever turns up on a reader's link; the sources say
mobile networks keep deep ones, and the shipped controller (BBR) fills anyway, so nothing changes now.
Cloud-machine measurements, not a phone's.
