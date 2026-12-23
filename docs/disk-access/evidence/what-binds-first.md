# What binds first as sessions grow: the disk, memory, the network card or the CPU

*Theory, 2026-12-22, from the owner's question "the disk may be full before the threads are". Nothing here is timed.
It builds on [`../../adr/disk-access.md`](../../adr/disk-access.md) *Proposed: disk reading at scale* and
[`asked-frame-readers.md`](asked-frame-readers.md), and does not repeat them. Labels: **(M)** measured, with its
source; **(D)** derived here; **(S)** a source quoted verbatim; **(A)** an assumption, named so a host's own figure
can replace it.*

## The decision

Which resource a host runs out of first decides which lever is worth a run. If the device binds first, the read path's
threads and rings do not set sessions per host and no lever of the read path moves it; if memory binds first, the
buffers a session holds do; if the network card or the CPU, the disk is not the question.

| outcome | leads to |
| --- | --- |
| the device binds first wherever reads are cold (§1) | the hosts' runs measure the device and what wastes it (the double read, §4), not the pool's threads |
| memory binds first somewhere the targets reach | the send window and the fill's buffers become the lever (§3) |
| the network card or the CPU binds before the device even when cold | the disk questions close for that host class |

## 1 · What binds first

**The per-session demand, at a link rate *L*, frame size *f* and miss share *m* (the share of bytes served that the
device must read) (D):**

| resource | sessions it carries | its figure |
| --- | --- | --- |
| device bandwidth | *B* ÷ (*m* · *L*) | NVMe *B* ≈ 840 MB/s **(M**, the ADR's §2, saturated at ~64 in flight**)**; throttled network volume 51 MB/s **(M**, §11 *A series past RAM*, sequential**)**; shared network volume: whatever its link to the filer gives, at most the host's own card **(A)** |
| device operations | ops cap ÷ (*m* · *L* ÷ *f*) | an asked frame is one read (a 2 MB frame at least two requests, the device's `max_sectors_kb`, not measured here); no ops cap is measured on any class here |
| network card | *NIC* ÷ *L* on transmit; on a shared network volume also *NIC* ÷ (*m* · *L*) on receive, never the lower, as the card is full duplex (~~*NIC* ÷ ((1 + *m*) · *L*), as every cold byte crosses the card twice~~, corrected 2026-12-23) | 10 Gbit/s, full duplex **(A)**; a half-duplex or shared uplink is not assumed |
| CPU | cores × ~400 MB/s ÷ *L* | ~31 sessions a core at 103 Mbit/s **(D**, the ADR's *Background*, from [`link-conditions.md`](../../transport/link-conditions.md)**)**; 8 cores **(A)** |
| memory | the RAM left to sessions ÷ (a session's buffers + its share of the page cache) | §3: ~10 MB + a frame held, and 4 MiB + a frame of cache, a filling session **(D** from quinn's send window, **S)** |

**The table**, sessions per host before each resource is full, the first one in bold (D, from the rows above; the
host 8 cores, 10 Gbit/s, 32 GiB with three quarters to sessions **(A)**; *m* = 1 past RAM, 0.1 a study mostly cached).
Frame size moves only memory and the operations, so it is the paragraph below the table, not a column of it:

| storage, miss share | 20 Mbit/s | 103 Mbit/s | 300 Mbit/s |
| --- | --- | --- | --- |
| NVMe, cold (*m* = 1) | **device 336**; NIC 500; CPU 1 280 | **device 65**; NIC 97; CPU 249 | **device 22**; NIC 33; CPU 85 |
| NVMe, *m* = 0.1 | **NIC 500**; CPU 1 280; device 3 360 | **NIC 97**; CPU 249; device 652 | **NIC 33**; CPU 85; device 224 |
| throttled volume, cold | **device 20** | **device 4** | **device 1** |
| throttled volume, *m* = 0.1 | **device 204**; NIC 500 | **device 40**; NIC 97 | **device 14**; NIC 33 |
| shared network volume, cold | **NIC 500** on transmit, or the filer first (its limit not known) | **NIC 97** or the filer | **NIC 33** or the filer |
| shared network volume, *m* = 0.1 | **NIC 500** on transmit, or the filer | **NIC 97** or the filer | **NIC 33** or the filer |

*Corrected 2026-12-23:* the shared volume's rows read ~~NIC 250 / 49 / 17~~ cold and ~~455 / 88 / 30~~ at *m* = 0.1,
from a card counted as carrying each cold byte twice; a full-duplex card carries the filer's bytes on receive and the
served bytes on transmit, so its limit is the transmit side's, as on every other row, and whether it or the filer binds
first is not known.

Memory carries ~1 400–1 800 filling sessions on that host at every link rate (§3), so it is never first there. It is
first on a small host: with 3 GiB to sessions **(A)**, ~220 fills at 164 kB, below NVMe's 336 at 20 Mbit/s and the
card's 500 **(D)**.

**The operations, by frame size (D):** a cold session asks *L* ÷ *f* frames a second: at 103 Mbit/s 805 at 16 kB, 79
at 164 kB, 6.4 at 2 MB. The throttled volume's 51 MB/s is 3 190 reads a second at 16 kB, so if its cap on operations
is lower (not measured here; such volumes sell both caps), operations bind before bandwidth at 16 kB and the device's
row above is optimistic for small frames. Whether one read at a time feeds one session there is not derivable from
the rows held: 1.3 ms is a whole random 256 KiB read's p50 in the burst **(M)**, so a 16 kB read takes at most that,
and one at a time gives at least 12.3 MB/s, 98 Mbit/s **(D)**. *Corrected 2026-12-23:* this read ~~one read at a time
cannot feed one session there~~, taking 1.3 ms as a 16 kB read's time.

**So, in theory, the owner's guess holds (D):** wherever reads are cold the device is full first on NVMe and on a
throttled volume, at every rate and frame size in the targets' band, and on a shared network volume the card's
transmit side or the filer, which first is not known (~~the card, because it carries the bytes twice~~, corrected
2026-12-23: the card is full duplex). The pool's 512 threads come later still: ~64 reads in flight fill the NVMe
(asked-frame-readers.md, *Where the reads wait*). The CPU binds first nowhere in this table; the card does wherever
reads are warm.

**Its limits.** Every session here fills at its link rate at once, the worst case: a reading session spends most of
its time idle (75 KB, [`../../adr/transport-idle-sessions.md`](../../adr/transport-idle-sessions.md)). Two device
parameters stand for curves the device does not have (NVMe's one-read bandwidth is far below 840 MB/s). Only
NVMe's and the volume's bandwidths are measured, on one workstation and one cloud rig.

## 2 · Four reads at once against one, asked frames only

A read takes *t* ≈ *t*<sub>lat</sub> + *f* ÷ *B*. More reads at once shorten the latency part only, so they pay below
**f\* ≈ *B* · *t*<sub>lat</sub>** and not above it **(D)**: NVMe 840 MB/s × 52 µs ≈ **43 kB** (52 µs: 16 missing 16 KiB
tiles in 1.14 ms at depth 1, 71 µs a read, **D** from the ADR's §2 `v36`, whose host is not this NVMe's for certain,
less a 16 KiB read's transfer at 840 MB/s, 19.5 µs). On the throttled volume ***f\** is not derivable from the rows
held** **(M**, §11**)**: its 1.3 and 4.9 ms are the p50 of a whole random 256 KiB read at depth 1, transfer included,
at one size. In the burst that read moves at least 262 144 B ÷ 1.3 ms ≈ 200 MB/s, and how its 1.3 ms splits into
latency and transfer is not known; after the burst 262 144 B ÷ 4.9 ms ≈ 53 MB/s, the sequential cap, so the read is
all transfer, *t*<sub>lat</sub> ≈ 0, and more reads at once gain nothing there at any frame size **(D**, if the cap
holds at depth 4**)**. A run at two frame sizes, at depths 1 and 4, gives both: two sizes solve *t* for
*t*<sub>lat</sub> and *B*, and depth 4 shows whether the cap holds. *Corrected 2026-12-23:* this read ~~60 kB~~ on the
NVMe (71 µs taken as latency alone) and ~~51 MB/s × 1.3 ms ≈ 66 kB in its burst, × 4.9 ms ≈ 250 kB after it~~, which
counted the volume's transfer twice.

One session, the planner's eight asks served (`ASKS_AHEAD`), the device idle otherwise **(D)**:

| storage | frame | eight at one at a time | eight at four at once | gain | the asked frame first, 1 → 4 at once, if the device shares its bandwidth | held while reading, 1 → 4 |
| --- | --- | --- | --- | --- | --- | --- |
| NVMe | 16 kB | 0.57 ms | 0.26 ms | −55 % | 0.07 → 0.13 ms | 16 → 64 kB |
| | 164 kB | 2.0 | 1.7 | −16 % | 0.25 → 0.83 ms | 164 → 656 kB |
| | 2 MB | 19.5 | 19.2 | −2 % | 2.4 → 9.6 ms | 2 → 8 MB |
| throttled volume, burst | any | not derivable (above) | | | | |
| throttled volume, after | any | 8 *f* ÷ *B* | 8 *f* ÷ *B* | none | *f* ÷ *B* → 4 *f* ÷ *B* | *f* → 4 *f* |

*Corrected 2026-12-23:* the NVMe's rows read ~~0.72 / 0.29 ms, −59 %, 0.09 → 0.15~~, ~~2.1 / 1.7, −20 %, 0.27 → 0.85~~
and ~~19.6, 2.4~~ at *t*<sub>lat</sub> 71 µs; the volume's read ~~−60 / −22 / −2 %~~ in its burst and ~~−45 / −8 %~~
after it, from the split above.

**Across session counts (D):** each extra read in flight is worth something only while the device has room for it:
NVMe fills at ~64 reads in flight **(M)**, so four at once gains at 1 and 16 sessions, less at 16 than at 1 (16 × 4
already fills it), nothing from 64; the volume after its burst is full at one read, and in its burst its depth is not
derivable (above) (~~1 + *B* · *t*<sub>lat</sub> ÷ *f* reads, ~5 at 16 kB and 1–2 at 164 kB and over~~, corrected
2026-12-23, from the split above). Past that point four at once only holds memory: 3 × *f* more a session
for the read's time, which at saturation is the device's queue wait, growing with sessions. At 256 sessions of 2 MB
frames, 1.5 GB held for no gain; at 16 kB, 12 MB.

**The crossing (D):** by the model above, four at once gains 0.75 × *t*<sub>lat</sub> ÷ (*t*<sub>lat</sub> + *f* ÷ *B*)
of eight asks' time: 37.5 % at *f\**, and under 10 % past ~6.5 *f\**. Taking **10 % as the bar** its memory must earn
(3 × *f* more held a session for the read's time; **A**, a bar, not a measurement), four at once is worth it on the NVMe
below ~**280 kB** a frame (164 kB, the script's default, gains 16 %) and below the device's own depth in sessions;
on the volume after its burst, at no frame size; in its burst, not derivable. Above either, if the device shares its
bandwidth rather than serving in order, it makes the asked frame itself land ×3.4–3.9 later at 164 kB to 2 MB on the
NVMe, ×4 on the volume after its burst. *Corrected 2026-12-23:* this read ~~below ~60–250 kB a frame … above either, it
gains under ~10 %~~ and ~~×2.2–3.9~~, which the table's own 164 kB row contradicted. Whether the devices share or serve in order is not known
here, and it decides the sign at large frames: a run at 2 MB frames does.

## 3 · The fill's own depth

**What the fill holds (from the code, `server/src/media/read_path.rs` `FillReader::read`):** the frame it reads now,
handed to quinn whole and held until acknowledged; the next frame's read started at once into a second buffer; and
`FILL_WINDOW`, 4 MiB past that frame, advised to the kernel a quarter at a time. The pipeline then writes the frame,
and that write waits for room in quinn's send window. Its default:

> `const EXPECTED_RTT: u32 = 100; // ms` … `const MAX_STREAM_BANDWIDTH: u32 = 12500 * 1000; // bytes/s` … `const
> STREAM_RWND: u32 = MAX_STREAM_BANDWIDTH / 1000 * EXPECTED_RTT;` … `max_concurrent_uni_streams: 100u32.into(),` …
> `stream_receive_window: STREAM_RWND.into(),` … `send_window: (8 * STREAM_RWND).into(),`
> **(S** quinn-proto 0.11.19, the version in `Cargo.lock`, `src/config/transport.rs`**)**

> "Returns the maximum amount of data this is allowed to be written on the connection" … `(self.max_data -
> self.data_sent)` … `.min(self.send_window.saturating_sub(self.buffered_data))` **(S** the same, `src/connection/streams/state.rs`, `write_limit`**)**

So a session whose link is slower than its reads holds **10 MB of frames in quinn**, unacknowledged or unsent,
whatever the frame size, as long as the client grants the flow-control credit **(D)**; the server sets no send window
of its own (`--send-window-bytes` is unset by default). Measured beside it: a filling session's peak RSS was 10.1–12.1
MB on the exact series whether it moved 70 or 292 MB **(M**, [`../../server/session-cost.md`](../../server/session-cost.md)
§Results, one 4-core host, headless Chromium, the send window one of two explanations not checked there, which row 171 below answers in part**)**.

**Is the second buffer needed? (D)** It overlaps the next read with the current write. When the link is the limit,
quinn's 10 MB already queued ahead covers a read for 10 MB ÷ *L*: 4 s at 20 Mbit/s, 0.78 s at 103, 0.27 s at 300. The
slowest read above is ~39 ms (2 MB at 51 MB/s, the volume after its burst, all transfer; ~~44 ms~~, corrected
2026-12-23 with §2's split), so the link never waits on the disk with or without
the second buffer, until the device's queue alone passes those times, at saturation, where no buffer helps. When the
device is the limit, quinn's buffer is empty, the write returns at once, and the overlap is that call alone,
microseconds. Either way the second buffer adds no depth; the kernel's window gives the depth. **Prediction: the fill
without its second buffer ties today's on the wait and the rate at every count below saturation**; it saves one frame
a fill (≤ 2 MB) and the `Ahead` state. No such arm exists: it needs a lab lever (§What the runs add).

**The least that keeps the disk from being waited for (D):**

* one buffer, the frame being read;
* quinn's send window ≥ the link's bandwidth-delay product + *L* × the slowest read: at 100 ms (quinn's
  `EXPECTED_RTT` above, **A** for the targets' RTT), 1.3 MB + 0.5 MB ≈ **1.8 MB at 103 Mbit/s**, 3.75 + 1.47 ≈ **5.2 MB
  at 300**; today's 10 MB is 5.6× and 1.9× that (~~1.9 MB, 5.4 MB, 5×~~, corrected 2026-12-23 from the 39 ms above);
* the kernel's window ≥ *L* × the device's latency, by Little's law, so the device always has the next reads queued:
  63 kB at 103 Mbit/s and 184 kB at 300 on the volume's 4.9 ms (a whole 256 KiB read's time, so an upper bound), ~1 MB for a 2 MB frame's own transfer. Today's 4 MiB
  is 4–66× that. A smaller window has never been run: row 260 ran a larger one (2 × the frame) and tied **(M**, the
  ADR's §9**)**.

**Measured beside it (M**, [`link-conditions.md`](../../transport/link-conditions.md) §ASKAHEAD, row 171, one host,
Chromium through the product's downloader, a 13.6 MB series**):** `series-server --send-window-follows-cwnd`, a lab
lever setting the send window to the congestion window and two largest frames, cut RSS a session where the window
binds: **9.1 → 4.6 MB** at 18 Mbit/s (9.4 → 6.0 and 9.5 → 7.9 behind deeper queues), and at 103 Mbit/s 9.4 → 6.0,
9.4 → 6.7, 9.5 → 7.2 and 9.7 → 7.9. The fill was worse beyond its spread in 8 of 16 cells, in the source's words: "It is
+0.7–1.4 % at 18 Mbit/s behind 360 and 800 ms FIFOs, and +5–11 % at 103 Mbit/s behind 20 ms and CoDel" (line 288), and
its rule: "an ask 0.3–2.1 s sooner and 1.5–4.5 MB less server memory a session, against a fill 30–210 ms longer"
(line 297), "a trade-off, not adopted". Its limits: one host, **174 of 320 runs `VOID`** (line 250), 309 Mbit/s past
that host's ceiling (line 252). So the send window is the memory a filling session holds, and shrinking it has a
measured cost on the fill, largest at the 103 Mbit/s this page is built on. (*Corrected 2026-12-23:* ~~by +0.7 to
+0.9 %~~, the two 18 Mbit/s, 46 ms cells only, which understated the cost at 103 Mbit/s about tenfold.)

So the memory lever of a fill is the send window, ~10 MB a session, not its second frame buffer. This corrects the
ADR's *What limits sessions per host* row, which counted ~2 frame buffers a fill (~10 MB at 4.8 MB frames) and so made
memory a concern only for large frames: at any frame size a filling session holds up to ~10 MB **(D)**, which
[`session-cost.md`](../../server/session-cost.md)'s 10.1–12.1 MB fits.

## 4 · When memory past the page cache runs short

The page cache keeps file pages on two lists:

> "Freshly faulted pages start out at the head of the inactive list and page reclaim scans pages from the tail. Pages
> that are accessed multiple times on the inactive list are promoted to the active list, to protect them from
> reclaim" … "the refault distance (out-of-cache) can be seen as a deficit in inactive list space (in-cache)" …
> "after which refaulting pages can be activated optimistically to compete with the existing active pages."
> **(S** Linux v6.12, `mm/workingset.c`, its header comment**)**

> "The amount of data read may be decreased by the kernel depending on virtual memory load." **(S** posix_fadvise(2),
> quoted in asked-frame-readers.md**)**

**What follows for many fills (D):**

1. Advised pages and frames already served sit together on the inactive list, oldest evicted first. A fill reads each
   frame once, so what it has served goes first: the right order, while the inactive list holds more than every fill's
   advised-but-unread bytes, ~*N* × (4 MiB + *f*), 1.1 GB at 256 fills of 164 kB, 4.4 GB at a thousand.
2. Below that, advised pages leave before their fill reaches them: 4 MiB is 0.33 s of a fill at 103 Mbit/s, 1.7 s at
   20. The fill then reads them again: the device reads those bytes twice, on the resource that is already first (§1),
   and the slower device keeps the next advised pages waiting longer, so more of them go. This feeds itself.
3. Those re-read pages refault at a short distance, so the kernel activates them, by the rule quoted. They then
   compete on the active list with the pages a second access put there: a study someone re-reads, the series' index.
   **So yes: past that point, the fills' read-ahead can evict what other sessions need**, first through the double read
   and then through the active list. With the multi-generation LRU on (`/sys/kernel/mm/lru_gen/enabled`) the lists are
   different and this reasoning is not checked.
4. The kernel may also shorten the advice under that load (quoted above), which caps the double read but takes away
   the fill's depth (§3), not measured here.

What cuts it, cheapest first: a smaller `FILL_WINDOW` (§3's least is well under 4 MiB below saturation); the send
window, which is anonymous memory that pushes the page cache down; RAM. None is decided: §4 needs the run below.

## What the runs add

DISK-READERS-PLAN's run (`lab/disk-readers/run.sh`, asked-frame-readers.md §Protocol) measures asked frames at one
frame size, closed loop; its fill cells read 16 frames and print a miss share that cannot reach steady state. It
records no device counter, no page-cache counter and no memory pressure. Its pre-registered cells are run as written;
the change adds after them, on the same hosts:

| adds | answers | in the script |
| --- | --- | --- |
| the device's sectors read, reads and busy time per cell (`/sys/block/<dev>/stat`), and the page cache's refaults and activations (`/proc/vmstat` `workingset_refault_file`, `workingset_activate_file`) | §1's device at each count; §4's double read as **read twice**, the device's bytes ÷ (the fills' bytes + *N* × a fill's unserved last window, that overhang measured at the open pass's fewest sessions, so 1.0 there by construction: that cell is the baseline, not a result, and a reading under 1 means the kernel shrank its advice, §4 item 4), the warm asker's bytes out of it and its own misses the co-tenant's signal; refaults and activations raw only, readable as the limited pass less the open one, since a series the host wrote refaults on its first read (*corrected 2026-12-23*: ~~device bytes ÷ bytes served~~, which a first read and the overhang moved, the review's smoke) | new columns on every row |
| paced fills past RAM, past their first window (8 MiB a session, at 103 Mbit/s by `server_ab --gap-us`), at 1, 16, 64 and 256 sessions, beside one asked session re-reading a region it has read twice | §1 under fills; §4: the co-tenant's miss share, rising past the point the fills' windows outgrow the cache | `run.sh --fills --past-ram`, after the cells above's frames; `fills.tsv` |
| the send window at 2 MB (`--send-window-bytes`, a product flag) against today's 10 MB, and an A/A; a fixed 2 MB rather than `--send-window-follows-cwnd` because on loopback no link holds the congestion window down, so that lever would size the window by loopback, not by the targets' link, where row 171 already measured it | §3: memory a session against the fill's rate; on loopback's ~0 RTT the bandwidth-delay part is ~0, so 2 MB is above the least there; at the targets' 100 ms it is at §3's least for 103 Mbit/s (1.8 MB) and under it for 300 (5.2 MB), so a 300 Mbit/s cell is not the window's verdict | the fill stage's arms |
| the same stage inside a memory limit where *N* × (10 MB + 4 MiB + *f*) passes it (`MEM_MAX`, a second pass in a user cgroup by `systemd-run --user --scope`; the run stops before its cells where the host cannot make one) | §4 on any host, without a thousand sessions | `MEM_MAX` |
| `FRAME_BYTES` 16 000 and 2 000 000 besides 164 000, forced misses on every host, past RAM where the disk has room (one series at a time) | §2's crossing and the asked frame's wait at 2 MB; with the arms' one and four ask slots, the volume's latency and whether its cap holds at depth 4 | env, no code |
| `lru_gen`, `max_sectors_kb` and `MemAvailable` in `host.txt` | which list rule §4 is under; a 2 MB frame's requests | `host.txt` |

**The series must be big enough:** `--fills` needs `FILL_NEED` more frames than the pre-registered cells, and refuses
a series made by them ("needs N unread frames"); make the series at `--fills --plan`'s size, or run `--fills` first.

**Its budget,** printed by `--plan` (at 164 kB on a 16 GiB host): the fill stage's fresh frames take the series from
~103 GiB to ~150 GiB, ~200 GiB with `MEM_MAX`; `FILL_SESSIONS` shrinks it. A smoke run is in §Results.

**Not in the script:** the fill without its second buffer (§3) needs a lab lever in the server, `--fill-one-buffer`,
built and tested before the hosts run; it is queued as its own row with its review.

**Two defects of the script, fixed on the way (found by the smoke below):** `--past-ram DIR/NAME.sbnd` made the series
at `DIR/../NAME/NAME.sbnd`, not at the path given, then a second one under the output directory, then stopped (the
page's own `/data/past-ram.sbnd` would have written `/past-ram/`); and a filesystem on a whole disk (no partition) left
the device unnamed, so `host.txt` printed `?` for its scheduler. Both fixed in `run.sh`. Each invocation still reads
from the same frame on, so a second run on one series is warm by the first's reads, which its miss shares show.

**Limits, named now.** Loopback: no network card, so §1's card column is never measured, and the client shares the
host. `--gap-us` paces the client's reading, not a link: at quinn's defaults (quoted above) the client takes up to 100
streams of up to 1.25 MB each before it reads them, so a fill runs that far ahead before the pace holds (**D**, if
`server_ab` keeps those defaults). One device a host.

## Results

None yet. A smoke run of the fill stage in a 4-vCPU cloud container on 2026-12-22 (`ROUNDS=3 SESSIONS=1 FILL_SESSIONS="1 4"
FILL_ROUNDS=1 FILL_MIB=4 run.sh --fills --past-ram`, a 20 GiB series on a 16 GiB host, its virtual disk) proved the
stage runs to its summary with every column filled: device bytes and busy time, refaults and activations, the warm
asker's rows beside the fills, the three arms in order. Untimed, one round, one host's virtual disk in use by nothing
else known: no number is taken from it.

**Rerun 2026-12-23 with the read-twice measure**, the same command and container class (4 vCPU, 16 GiB, ext4 on a whole
virtio disk, `lru_gen` absent, 15.7 GiB available, nothing else known on the disk; a 20 GiB series the script made):
exit 0, the cells 6 s. Each fill's unserved last window measured 3 870 816 B a session (0.92 × `FILL_WINDOW`) at one
session; **read twice 1.00 in all six cells**, at four sessions 31 883 264 B ÷ (16 400 000 + 4 × 3 870 816) exactly
in two arms, within one page in the third. The refaults were again 4 096 B a device page in every cell (1 946 and 7 784)
with nothing read twice, which is why they are out of the summary. Untimed, one round, no pressure: it shows the measure
reads 1.0 where nothing is read twice, not that it rises where something is. Rows:
`claude/work-ledger:docs/queue/DISK-FILLS-FIRST-FIX/smoke/`.

