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
| network card | *NIC* ÷ *L*; on a shared network volume *NIC* ÷ ((1 + *m*) · *L*), as every cold byte crosses the card twice | 10 Gbit/s **(A)** |
| CPU | cores × ~400 MB/s ÷ *L* | ~31 sessions a core at 103 Mbit/s **(D**, the ADR's *Background*, from [`link-conditions.md`](../../transport/link-conditions.md)**)**; 8 cores **(A)** |
| memory | the RAM left to sessions ÷ (a session's buffers + its share of the page cache) | §3: ~10 MB + a frame held, and 4 MiB + a frame of cache, a filling session **(D** from quinn's send window, **S)** |

**The table**, sessions per host before each resource is full, the first one in bold (D, from the rows above; the
host 8 cores, 10 Gbit/s, 32 GiB with three quarters to sessions **(A)**; *m* = 1 past RAM, 0.1 a study mostly cached).
Frame size moves only memory and the operations, below:

| storage, miss share | 20 Mbit/s | 103 Mbit/s | 300 Mbit/s |
| --- | --- | --- | --- |
| NVMe, cold (*m* = 1) | **device 336**; NIC 500; CPU 1 280 | **device 65**; NIC 97; CPU 249 | **device 22**; NIC 33; CPU 85 |
| NVMe, *m* = 0.1 | **NIC 500**; CPU 1 280; device 3 360 | **NIC 97**; CPU 249; device 652 | **NIC 33**; CPU 85; device 224 |
| throttled volume, cold | **device 20** | **device 4** | **device 1** |
| throttled volume, *m* = 0.1 | **device 204**; NIC 500 | **device 40**; NIC 97 | **device 14**; NIC 33 |
| shared network volume, cold | **NIC 250** (the filer's own limit not known) | **NIC 49** | **NIC 17** |
| shared network volume, *m* = 0.1 | **NIC 455** | **NIC 88** | **NIC 30** |

Memory carries ~1 400–1 800 filling sessions on that host at every link rate (§3), so it is never first there. It is
first on a small host: with 3 GiB to sessions **(A)**, ~220 fills at 164 kB, below NVMe's 336 at 20 Mbit/s and the
card's 500 **(D)**.

**The operations, by frame size (D):** a cold session asks *L* ÷ *f* frames a second: at 103 Mbit/s 805 at 16 kB, 79
at 164 kB, 6.4 at 2 MB. The throttled volume's 51 MB/s is 3 190 reads a second at 16 kB, so if its cap on operations
is lower (not measured here; such volumes sell both caps), operations bind before bandwidth at 16 kB and the device's
row above is optimistic for small frames. And one read at a time cannot feed one session there: 16 kB in 1.3 ms is
12.3 MB/s, 98 Mbit/s, under the 103 asked **(D** from the **M** latency**)**; §2 is the answer.

**So, in theory, the owner's guess holds (D):** wherever reads are cold the device is full first on NVMe and on a
throttled volume, at every rate and frame size in the targets' band, and on a shared network volume the card is,
because it carries the bytes twice. The pool's 512 threads come later still: ~64 reads in flight fill the NVMe
(asked-frame-readers.md, *Where the reads wait*). The CPU binds first nowhere in this table; the card does wherever
reads are warm.

**Its limits.** Every session here fills at its link rate at once, the worst case: a reading session spends most of
its time idle (75 KB, [`../../adr/transport-idle-sessions.md`](../../adr/transport-idle-sessions.md)). Two device
parameters stand for curves the device does not have (NVMe's one-read bandwidth is far below 840 MB/s). Only
NVMe's and the volume's bandwidths are measured, on one workstation and one cloud rig.

## 2 · Four reads at once against one, asked frames only

A read takes *t* ≈ *t*<sub>lat</sub> + *f* ÷ *B*. More reads at once shorten the latency part only, so they pay below
**f\* ≈ *B* · *t*<sub>lat</sub>** and not above it **(D)**: NVMe 840 MB/s × 71 µs ≈ **60 kB** (71 µs: 16 missing 16 KiB
tiles in 1.14 ms at depth 1, **D** from the ADR's §2 `v36`, whose host is not this NVMe's for certain); the throttled volume 51 MB/s × 1.3 ms ≈ **66 kB** in its
burst, × 4.9 ms ≈ **250 kB** after it **(M** latencies, §11**)**.

One session, the planner's eight asks served (`ASKS_AHEAD`), the device idle otherwise **(D)**:

| storage | frame | eight at one at a time | eight at four at once | gain | the asked frame first, 1 → 4 at once, if the device shares its bandwidth | held while reading, 1 → 4 |
| --- | --- | --- | --- | --- | --- | --- |
| NVMe | 16 kB | 0.72 ms | 0.29 ms | −59 % | 0.09 → 0.15 ms | 16 → 64 kB |
| | 164 kB | 2.1 | 1.7 | −20 % | 0.27 → 0.85 ms | 164 → 656 kB |
| | 2 MB | 19.6 | 19.2 | −2 % | 2.4 → 9.6 ms | 2 → 8 MB |
| throttled volume, burst | 16 kB | 12.9 | 5.1 | −60 % | 1.6 → 2.6 ms | 16 → 64 kB |
| | 164 kB | 36 | 28 | −22 % | 4.5 → 14 ms | |
| | 2 MB | 324 | 316 | −2 % | 41 → 158 ms | 2 → 8 MB |
| throttled volume, after | 164 kB | 65 | 36 | −45 % | 8.1 → 18 ms | |
| | 2 MB | 353 | 324 | −8 % | 44 → 162 ms | |

**Across session counts (D):** each extra read in flight is worth something only while the device has room for it:
NVMe fills at ~64 reads in flight **(M)**, so four at once gains at 1 and 16 sessions, less at 16 than at 1 (16 × 4
already fills it), nothing from 64; the volume fills at 1 + *B* · *t*<sub>lat</sub> ÷ *f* reads, ~5 at 16 kB and 1–2 at
164 kB and over, so from 2 to 5 sessions on. Past that point four at once only holds memory: 3 × *f* more a session
for the read's time, which at saturation is the device's queue wait, growing with sessions. At 256 sessions of 2 MB
frames, 1.5 GB held for no gain; at 16 kB, 12 MB.

**The crossing (D):** four at once is worth its memory below ~60–250 kB a frame and below the device's own depth in
sessions; above either, it gains under ~10 % and, if the device shares its bandwidth rather than serving in order, makes
the asked frame itself land ×2.2–3.9 later at 164 kB to 2 MB. Whether the devices share or serve in order is not known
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
§Results, one 4-core host, headless Chromium, the send window one of two explanations not checked there**)**.

**Is the second buffer needed? (D)** It overlaps the next read with the current write. When the link is the limit,
quinn's 10 MB already queued ahead covers a read for 10 MB ÷ *L*: 4 s at 20 Mbit/s, 0.78 s at 103, 0.27 s at 300. The
slowest read above is 44 ms (2 MB, the volume after its burst), so the link never waits on the disk with or without
the second buffer, until the device's queue alone passes those times, at saturation, where no buffer helps. When the
device is the limit, quinn's buffer is empty, the write returns at once, and the overlap is that call alone,
microseconds. Either way the second buffer adds no depth; the kernel's window gives the depth. **Prediction: the fill
without its second buffer ties today's on the wait and the rate at every count below saturation**; it saves one frame
a fill (≤ 2 MB) and the `Ahead` state. The arm is `F1`, `--fill-one-buffer` on a `lab-levers` build (§What the runs
add). **Refuted if** `F1`'s fill rate or the warm asker's p50 differs from `F10`'s by more than `F10` differs from its
copy `F10aa`, in the same direction in every round, at a count below the one where `F10`'s device busy time reaches
~100 %; at and past that count no prediction is made.

**The least that keeps the disk from being waited for (D):**

* one buffer, the frame being read;
* quinn's send window ≥ the link's bandwidth-delay product + *L* × the slowest read: at 100 ms (quinn's
  `EXPECTED_RTT` above, **A** for the targets' RTT), 1.3 MB + 0.6 MB ≈ **1.9 MB at 103 Mbit/s**, 3.75 + 1.65 ≈ **5.4 MB
  at 300**; today's 10 MB is 5× and 1.9× that;
* the kernel's window ≥ *L* × the device's latency, by Little's law, so the device always has the next reads queued:
  63 kB at 103 Mbit/s and 184 kB at 300 on the volume's 4.9 ms, ~1 MB for a 2 MB frame's own transfer. Today's 4 MiB
  is 4–66× that. A smaller window has never been run: row 260 ran a larger one (2 × the frame) and tied **(M**, the
  ADR's §9**)**.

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
| the device's sectors read, reads and busy time per cell (`/sys/block/<dev>/stat`), and the page cache's refaults and activations (`/proc/vmstat` `workingset_refault_file`, `workingset_activate_file`) | §1's device at each count; §4's double read as device bytes ÷ bytes served | new columns on every row |
| paced fills past RAM, past their first window (8 MiB a session, at 103 Mbit/s by `server_ab --gap-us`), at 1, 16, 64 and 256 sessions, beside one asked session re-reading a region it has read twice | §1 under fills; §4: the co-tenant's miss share, rising past the point the fills' windows outgrow the cache | `run.sh --fills --past-ram`, after the cells above's frames; `fills.tsv` |
| the send window at 2 MB (`--send-window-bytes`, a product flag) against today's 10 MB, and an A/A | §3: memory a session against the fill's rate | the fill stage's arms |
| the fill without its second buffer at today's send window (`F1`, `--fill-one-buffer`, a lab lever: `FillReader` advises the next frame as today and starts no read of it) | §3's prediction that the second buffer ties | the fill stage's fourth arm |
| the same stage inside a memory limit where *N* × (10 MB + 4 MiB + *f*) passes it (`MEM_MAX`, a second pass in a user cgroup by `systemd-run --user --scope`; the run stops before its cells where the host cannot make one) | §4 on any host, without a thousand sessions | `MEM_MAX` |
| `FRAME_BYTES` 16 000 and 2 000 000 besides 164 000, forced misses on every host, past RAM where the disk has room (one series at a time) | §2's crossing and the asked frame's wait at 2 MB | env, no code |
| `lru_gen`, `max_sectors_kb` and `MemAvailable` in `host.txt` | which list rule §4 is under; a 2 MB frame's requests | `host.txt` |

**Its budget,** printed by `--plan` (at 164 kB on a 16 GiB host): the fill stage's fresh frames take the series from
~103 GiB to ~167 GiB, ~231 GiB with `MEM_MAX` (four arms; three made it ~151 and ~199); `FILL_SESSIONS` shrinks it. A smoke run is in §Results.

**The one-buffer arm's lever (2026-12-23):** `--fill-one-buffer` reaches the fill reader of every session's planned
fill and not the asked frames' reader; with it no read is in flight when `read` returns, the advice is unchanged, and
without it the next frame's read still starts. Each is a test in `server/` that fails on its mutant. The fourth arm
adds a third to the fill stage's frames and time (the budget above).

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

The same smoke with the fourth arm, 2026-12-23 (the same command and container, its own 20 GiB series): all four arms ran
to the summary, in order.py's order; only `F1`'s server logs carry the lever's warning, and its rows fill every column.
Untimed, one round: no number is taken from it.

