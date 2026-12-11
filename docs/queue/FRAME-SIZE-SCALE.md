state: done
started: 2026-12-10 23:59 UTC
heartbeat: 2026-12-11 01:16 UTC
by: YrQKkp7i
outputs: claude/frame-size-scale 0c56f791c (from claude/ranked-deep-cause e01d4b480): docs/adr/stream-shape.md §Frame size and ranked streams (2026-12-11); docs/lines/release.md; lab/ranked-deep-cause run.mjs (LONG form), session.mjs (+ test, mutated); lab/frame-size-scale/ (run.sh, scale.py, sessions.py, rows-1211.jsonl 180 visits, scale-1211.txt, rows-sessions-1211.jsonl). No PR (none named), nothing merged, product code untouched; gate not run (lab and docs: check_links 0 unresolved, comment budget ok, session_test green)
## Resume

2026-12-11 01:16 UTC: done. Nothing to resume.
2026-12-11 00:58 UTC: a container restart cut round 3 in its dbts_b_max block; rounds 0-2 and round 3's usb_cine and dbts_b1 kept, the cut block's 2 rows dropped; round 3 dbts_b_max then round 4 running (FIRST=3 RUNS=1 FIXTURES=dbts_b_max-q8-g8 run.sh; FIRST=4 RUNS=1 run.sh).

2026-12-11 00:37 UTC: the counted run continues (rounds pushed to claude/frame-size-scale as they land). Seen so far: P's slow DBT fills on LOSS and LONG come with a second server session in the visit (a stall-resume, by the server logs); the bytes of such visits are the first session's only: read again from the logs by time after the run. *Corrected 2026-12-11 01:16 UTC: not the general cause; read by time over all 180 visits, a session the client left shows in 8 of 120 release visits and 2 of 60 AB visits; the release's slow DBT fills come with its cwnd held near 8 Mbit/s (Result item 3).*

2026-12-11 00:16 UTC: built (fixtures in 3.6 min: usb_cine-q8-g8 64 x 512x512 8-bit, 468 KB, 7.3 KB a frame; dbts_b1-q8-g8 50 x 2560x3328 10-bit, 23.2 MB, 464 KB; dbts_b_max-q8-g8 53 x 3328x4096 10-bit, 32.8 MB, 619 KB; servers P, A). Smoke (not counted, /home/user/fss/smoke.jsonl only): RTT read 301 ms LONG, 41 ms LOSS; cwnd at the first ask P 331 KB, AB 3.9 MB on LONG with dbts_b_max, so frames in flight differ by controller. Counted run started: `bash /home/user/fss/run.sh` (the driver: per round, the three fixtures in turn, run.mjs FORMS=LOSS,LONG CELLS=J1,J3 ARMS=P,AA,AB RUNS=1 FIRST=k, OUT=lab/frame-size-scale/rows-1211.jsonl, rows pushed after each round). A resume rebuilds as above and runs it with FIRST= the next round. Then `python3 lab/frame-size-scale/scale.py lab/frame-size-scale/rows-1211.jsonl`, the verdict, the ADR section.
2026-12-11 00:03 UTC: tools built; rig pushed (b2374dfe8). Fixtures being fetched and ingested (/home/user/fss/fixtures.sh), servers building (/home/user/src-p, src-a; targets /home/user/tgt-p, tgt-a). A resume reruns those two and continues.
2026-12-11 00:01 UTC: theory and rule written below, before any row. Building in /home/user/rdc (worktree of claude/frame-size-scale):
ingest/tools.sh, then fixtures usb_cine, dbts_b1, dbts_b_max (exact + -q8-g8) into /home/user/demo-series with the
ingest() of scripts/demo-series.sh; servers P = d5def12b7 + log.patch, A = 83d56fb8c + log.patch (AB is A under
--congestion bbr), each in its own CARGO_TARGET_DIR, as RANKED-LEVERS' Resume 20:41. Next: a smoke, then the counted rows
(run.mjs with the LONG form added), rows pushed as they land.

Claimed 2026-12-10 23:59 UTC.

## Theory (written 2026-12-11 00:01 UTC, before any row)

**The arm.** RANKED-LEVERS adopted nothing: its rule picked **AB** (a stream a frame, asks ranked above the fill, under
`--congestion bbr`) and left the adoption to the owner (its Result item 8). This row measures AB against the release P,
so it reads "the candidate" where the brief says "the adopted arm"; AA (P again) is the noise floor.

**Every quantity counted in frames** (read in the code; P = `claude/eval-release` `d5def12b7`, A = `83d56fb8c`):

| quantity | where | in frames | what it becomes as frames grow (*derived*) | a byte or time form, where theory favours one |
| --- | --- | --- | --- | --- |
| the memory window | `client/view/controller.js` `memoryWindow`, `nearestGroups` | 256 MiB of decoded frames, but **at least two groups** (`Math.max(2, floor(w/g))`), and the store's budget `max(budget, 2g)` | bytes while w >= 2g; past that the two-group floor overrides the 256 MiB: 16 decoded frames of a 3328x4096 10-bit frame (27.3 MB) are 436 MB | the floor in bytes: smaller groups for big frames, or one group, so the budget holds |
| the client's ask depth | `client/transport/downloader.js` `askDepth: 4` | the first 4 frames of a want go as asks, ranked above the fill | 4 small frames (US, ~10-20 KB) are below one BDP, so the asks alone cannot fill the path; 4 large ones (~2 MB) are several BDPs, so the 4th ask waits behind 3 whole frames | asks until one BDP of bytes (cwnd), at least one frame |
| decoders' outstanding | `perDecoder: 2` x up to 3 decoders | 6 frames handed to decode | bounded by decode time, not the link; it scales with frame work, so it is a fair unit | none |
| the keep part's horizon | `serveKeep` | goodput x 10 s / mean frame bytes | already a time form | none |
| W's margin (lab only, `--send-window-follows-cwnd`) | `server/src/transport/lab_levers.rs` | cwnd + 2 x the largest frame | 2 x ~2 MB = ~4 MB above cwnd, many BDPs on a 20 Mbit/s path: W stops holding anything back for large frames | cwnd + rate x a time (one RTT), not frames |
| what the writer begins before a jump | P: one stream's credit (~6 MiB, bytes); A/AB: the run, the whole want, held only by quinn's 10 MB send window (bytes) | P ~6 MiB / frame; A the want | small frames: the whole want is begun at once (US: the series); large: ~3 frames P, ~5 A (*derived*, frame sizes read once built) | already bytes |
| a frame's stream (A) | one uni stream a frame | 1 | the unit of priority and of abandonment | none: this is what the row asks about |

**Frames in flight.** F = BDP / frame bytes, BDP = path rate x round trip. On the forms below, *derived* with the frame
sizes to be read from the built fixtures: usb_cine (~10-20 KB a frame, guessed) F >> 1 on both; dbts_b1-q8-g8
(~460 KB, RANKED-LEVERS) F ~ 0.2 on LOSS and ~4 on LONG; dbts_b_max-q8-g8 (~1.5-2.5 MB, guessed) F < 0.1 on LOSS and
~1 on LONG. The setup check reads F from the server: `cwnd` at each ask (log.patch's "ask written") over the
fixture's median frame bytes.

**What a stream per frame gains or loses as F falls toward one and below** (*theory*):

1. **A jump overtaking buffered bytes.** With one stream (P) the asked frame waits behind everything already written to
   it: at the jump that is up to the stream's credit (~6 MiB), i.e. ~6 MiB / rate (2.5 s at 20 Mbit/s) regardless of
   frame size, *but* with small frames the opening fill is often already across by the jump (US: the series is ~1 MB),
   so there is little to wait behind. With ranked streams (A, AB) the asked frame waits only behind the packets already
   in flight (one cwnd, ~one BDP). So **AB's gain on the jump grows with the bytes still buffered at the jump**, which
   grows with frame size: a tie or a small gain on the US clip, the largest gain on the largest fixture.
2. **A stale frame's tail.** When F < 1 a frame takes more than a round trip to send; a jump in the middle of one
   leaves its tail. P must send that tail before the ask (it is on the same stream); A/AB preempt it (quinn sends the
   highest-priority stream's data first) and leave it pending; only a stream of its own could be abandoned (a reset,
   not built). The tail is up to one frame: ~0 on US, ~460 KB on dbts_b1 (0.18 s at 20 Mbit/s), ~2 MB on the largest
   (~0.8 s). Predicts the same order as item 1.
3. **Retransmit ordering** (`docs/adr/stream-shape.md` §1: quinn re-queues a lost stream behind every stream already
   queued). With ranks, a lost packet of the asked frame is retransmitted ahead of the fill (its rank), so a large
   asked frame under loss recovers sooner than on the shared stream, where its retransmissions are in order but behind
   nothing either. With small frames and many streams, loss on low-ranked fill frames waits behind the ranked ones:
   the fill's tail can be later. Predicts a possible small fill cost on US under LOSS, none on large frames.
4. **Under `bbr`** the router's queue stays short, so fewer stale bytes have left quinn when the jump comes; this
   helps in proportion to stale bytes, so again more on large frames.

**Predictions** (AB / P, fill after the jump and the jump, each fixture x form x cell):

| fixture | LOSS (F < 1 but US) | LONG (F > 1 but the largest ~1) |
| --- | --- | --- |
| usb_cine | fill tie (or a small cost, item 3); jump tie or helps (little buffered) | fill tie; jump tie or helps |
| dbts_b1 | helps both (RANKED-LEVERS: fill x0.19-0.24, jump x0.09-0.12) | helps both, less than LOSS (the client's decode, ~30 Mbit/s, bounds part of it) |
| dbts_b_max | helps both, the most of the three on the jump | helps both |

The question "does it fit large frames as well as small" is answered **yes** if AB costs in no reading on any fixture;
**no** where it costs.

**Setup checks, by a reading, before the verdict** (the owner's 12-10 rule):

* LONG's round trip, read from the server's `rtt_us` at the ask, is near 300 ms and LOSS's near 40 ms, plus queueing;
  if not, the forms are not what they say and every row is void.
* F read from the server (cwnd at the ask / median frame bytes) orders usb_cine > dbts_b1 > dbts_b_max on each form,
  and LONG > LOSS for each fixture; the brief's "above and below one" is said per fixture from these readings.
* P's frames written ahead of the jump are bounded near 6 MiB (bytes), AB's by the want or 10 MB: the written-ahead
  frames fall as frames grow, in both arms (P: ~6 MiB / frame).
* AB is under BBR: its lost bytes on LONG fall to near zero against P's (as RANKED-LEVERS read on DEEP18), or the arm
  is not what it says.

**The rule, before any row.** As RANKED-LEVERS: Williams order (`lab/order.mjs`) over P, AA, AB per fixture, form and
cell; 5 rounds; ratio of medians of `fillMs` (the fill after the jump) and `jumpMs`, percentile bootstrap 95 %;
floor max(5 %, 30 ms / median P, |AA / P - 1|); **helps** below 1 - floor with the interval's top under 1, **costs**
above 1 + floor with its bottom over 1, else a **tie**; fewer than 4 kept visits: **provisional**. Timings from kept
visits (the relay's guard), bytes from all; failed visits counted and named beside the verdict (RANKED-LEVERS-REVIEW
M1). Cells J1 (to the last frame) and J3 (to frame 20), 300 ms after frame 0 is shown. Forms: LOSS (`run.mjs`, 20
Mbit/s, 20 ms one way, 200 packets, Gilbert-Elliott 1 %) and **LONG** (new: 50 Mbit/s, 150 ms one way, a 300 ms queue,
0.1 % random loss; BDP ~1.9 MB, *derived*).

**Never claimed here**: a real link, a phone, hardware decode, the lab host, Firefox or Safari; the container's client
decodes in software and bounds fills near 30 Mbit/s (RANKED-LEVERS), so LONG's 50 Mbit/s is partly client-bound.

## Result

1. **Timings (*measured*, by the rule written before the rows)**: AB (ranked streams under `bbr`) against the release P
   costs in none of 24 readings and helps in 23 (4 provisional), from a 7 KB frame (`usb_cine`) to a 615 KB one
   (`dbts_b_max`), on LOSS and LONG: DBT fill x0.19-0.32, jump x0.08-0.18; US LOSS fill x0.43, jump x0.002-0.03; US LONG
   J1 fill a tie.
2. **Failures**: on `dbts_b1` over LONG 5 of 10 AB visits failed "frame 2 of its group did not decode"; 0 of the 50
   other AB visits, 0 of 120 release visits. Not monotone in frame size (`dbts_b_max` 0 of 10); cause unread.
3. **Prediction refuted**: the gain does not grow with frame size (jump x0.08-0.16 `dbts_b1`, x0.11-0.18 `dbts_b_max`).
   Most of it is likely the controller (*derived*, no PB arm): the release's cwnd at the ask stays 44 KB (LOSS) and
   331 KB (LONG), ~8 Mbit/s on both paths, AB's 0.34-0.77 MB and 1.3-2.6 MB. The US fill gain (predicted a tie) fits that.
   *Corrected 2026-12-11 (FRAME-SIZE-SCALE-FIX, B1 of `FRAME-SIZE-SCALE-REVIEW.md`): the release's window does not stay
   there; 44 and 331 KB are one early slow-start reading at the first ask. At the session's end its cwnd is 87-112 KB on
   LONG (2.3-3.0 Mbit/s at 302 ms) after 11.5-15.5 congestion events, and 23-37 KB on DBT LOSS after 52-75
   (`FRAME-SIZE-SCALE-REVIEW/path-end.txt`, *measured*): Cubic backing off at each random loss over a long round trip
   (*theory*), not a held or capped window. The controller's share is *measured* on LOSS only (RANKED-LEVERS' PB / P),
   *theory* on LONG (no PB arm).*
4. **Frames in flight** (cwnd at the first ask / mean frame): release US 2.7 / 8.5, `dbts_b1` 0.10 / 0.72, `dbts_b_max`
   0.07 / 0.54 (LOSS / LONG); AB DBT 0.6-1.3 / 2.8-4.2. Order as predicted; above one only for AB's DBT on LONG.
5. **Setup checks**: RTT 42-44 / 301-315 ms; written ahead P 14 and 11 frames (6.45, 6.64 MB), AB the 16-frame want.
   **Failed check**: AB's lost bytes on LONG are 0.7-3.1 MB, not near zero (P 0.02), and 11-15 MB in three of four DBT
   LOSS cells; the arm's `bbr` is shown by its cwnd instead. *Corrected 2026-12-11 (FRAME-SIZE-SCALE-FIX, m3): that
   check was chosen after the rows; the arm is `bbr` by its launch arguments (`lab/ranked-deep-cause/run.mjs`
   `ARGS.afbbr`), and the failed check's premise (`bbr` loses nothing behind a deep queue) is refuted under LONG's
   0.1 % random loss.*
6. **Derived, not measured**: the memory window's two-group floor overrides the 256 MiB budget for large frames
   (`dbts_b_max`: 16 decoded frames, 436 MB); the ask depth and W's margin are frame counts a byte or time form would fit
   better (ADR table).
7. Fixtures and limits: the three `-q8-g8` view series with their exact series; the largest fixture's view frames are
   only 1.3x `dbts_b1`'s, and the product's largest frames (exact, 3.9 MB) are in no cell; the userspace relay, one
   4-vCPU container, headless Chromium, software decode; 5 rounds, 180 visits, 6 void, 5 failed; bytes from each visit's
   first session. No phone, no real link, not the lab host. *Corrected 2026-12-11 (FRAME-SIZE-SCALE-FIX, m1, n1, n2):
   2 void (both P, `usb_cine` LOSS J1 round 3 and LONG J1 round 2), not 6; frames in flight divide by the mean frame
   written, twice-sent frames included, where §Theory said the median (immaterial for near-uniform frames); the 5
   rounds use 5 of the 6 orders of three arms (`AA, P, AB` never), so positions are not balanced (AB first twice, last
   twice).*
8. **Owner**: nothing new to decide; for AB's adoption (already yours) this adds that the ranked decode failure is the
   blocker, not frame size. Proposed rows, not appended: the failure's cause (it reproduces at 5 of 10 on `dbts_b1` over
   LONG, a cell to debug on); PB against AB on LONG, to split the controller from the stream shape; the memory window's
   floor in bytes.

*For the owner:* the question was whether giving every frame its own prioritised stream still works when frames are
big, not only for small ultrasound frames. On the timings it does: from a 7 KB ultrasound frame to a 615 KB DBT frame,
on a lossy 20 Mbit/s path and a long 300 ms path, the candidate was never slower than today's release and was usually
four to ten times faster after a jump. But most of that speed seems to come from the BBR sender, not from the streams:
today's release keeps its sending window at about 8 Mbit/s on both paths, whatever the link offers. And the candidate
failed outright in half its visits of one DBT volume on the long path, with a frame that would not decode, which the
release never did. So frame size is not what holds the candidate back; that decode failure is, and it should be found
before the candidate goes further.

*Corrected 2026-12-11 (FRAME-SIZE-SCALE-FIX, B1, M1, m2), the paragraph above kept as written:* "never slower" should
read "never measurably slower": on the ultrasound clip over the long path the fill was 10 % slower at its point, inside
the noise. And the reason given for today's release being slow was wrong. Its sending window was read once, early,
while the connection was still speeding up, and that reading looked like a steady 8 Mbit/s. By the end of each visit
the window is smaller still (about 2-3 Mbit/s on the long path), because both test paths drop a few packets at random
and the release's sender (Cubic) cuts its speed at each loss and, over a 300 ms round trip, takes a long time to climb
back; BBR does not react to such losses that way. So nothing caps the release; it keeps backing off. How much of the
candidate's speed is BBR rather than the streams is measured only on the lossy path, in an earlier run. And that speed
has a price on the lossy path: in three of its four DBT cells the candidate put 1.5 to 2 times the frame bytes on the
wire and about 40-48 % of what it sent was lost (11-15 MB a visit, against the release's 0.1-0.2 MB:
`FRAME-SIZE-SCALE-FIX/loss-bytes.txt`, *derived* from the rows). On a link shared with other traffic, or paid by the
byte, that would cost (*not read* here).
