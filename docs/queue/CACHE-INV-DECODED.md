state: done
started: 2026-12-02 22:06 UTC
heartbeat: 2026-12-02 22:10 UTC
by: 4Fzz1MMc
outputs: findings in this file (`claude/work-ledger`); `docs/lines/client.md` §Open 4 on this branch; no code, no PR
## Resume
Done. Read at `claude/cache-arms` `bef0b652` (CACHE-WRITE-CELLS' rows and status file; `cache-options.md` §3),
`claude/phone-run-2` `4b7f4566d` (`round-2.md` §Cell S; `docs/phone-rows/raw/2026-12-01/round2/beacon.jsonl`,
`read.txt`), `claude/eval-release` (`cache-plan.md` §11.2, §11.7; `docs/av1/groups.md` §Decode in order) and
`claude/reviews-2026-11-28:docs/decisions/phone-decode-route.md` §5. Nothing run but arithmetic on pushed rows.
Nothing left.

## Result

1. **The rule (theory)**: decoded frames pay on a device only where its store moves a frame faster than its decoders
   make one, both ways: **writes** at least the fill's decoded rate (n decoders x frame bytes / one decode), else
   frames are behind at the fill's end; **reads** (with XXH3) under what a revisit would re-decode: (k + 1) decodes
   for a jump to group position k, one decode / n for a scroll back. And the store holds 37x the bytes.
2. **The phone fails the write half (measured)**: cell S, 6 loads a arm, `dbts_b1-q8-g8`: decoded writes ran
   saturated at 121-131 MB/s (median 127) against ~358 MB/s the decoders make (**derived**), 0.36x; 40 of 50 frames
   behind at every fill's end, a 4.1-4.5 s drain. Coded: 7.9-10.8 MB/s, the writer idle 60-70 % of the time, 1 behind.
3. **The desktop host passes both (measured write, derived warm read)**: writes 380-402 MB/s against a 185 MB/s
   feed; a 17 MB read ~14 ms warm against ~92 ms a frame at its fill's pace. Cold read: unmeasured.
4. **What a phone revisit would save**: a jump into a coded group costs 1-8 decodes, 134 ms to ~1.07 s, mean ~0.6 s
   (**derived**); a decoded read beats it only if the phone reads at 16-127 MB/s or better by position (**derived**),
   and beats a scroll back only at ~380 MB/s. Phone read: **unmeasured** (P1).
5. **Exact frames decoded never pay on the phone (derived)**: HTJ2K decodes at 18.9 ms a frame effective, ~900 MB/s
   decoded, 7x the measured write.
6. **Recommendation**: coded only stays, on every device. Decoded frames would buy a desktop's revisit latency
   (~80 ms a frame warm, derived) for 37x the bytes and a second writer: not worth building until a desktop cold-read
   cell and the owner say the revisit matters. The phone's P1 is for the record, not the decision.

## Findings

### 1 · Fixtures and limits

* **Phone**: cell S of round 2 (2026-12-01, `round-2.md` §Cell S), one phone, Chrome for Android, 8 cores, home
  Wi-Fi, page-view fills of `dbts_b1-q8-g8` (50 frames, 2560 x 3328, 16-bit samples; 23 208 296 B coded), 6 Williams
  rounds of none, coded, decoded, a fresh Chrome before each load. Writes by `createWritable`, one at a time, from a
  worker of its own, of random bytes at a frame's size (464 166 B coded, 17 039 360 B decoded), handed over at the
  page's progress, not by the downloader. Its own limit, quoted: "six rounds are not sized from a spread (none
  exists): a first number, not a verdict."
* **Desktop**: CACHE-WRITE-CELLS (2026-12-01), one 4-vCPU cloud container, Chromium 158 headless, synthetic frames fed
  at the three timed volumes' loopback fill rates; no decode CPU beside the writes.
* **Decode times**: the phone's 133-135 ms a frame on one decoder, ~21 frames a second over three
  (`cache-options.md` §3, Chrome 157, one evening); HTJ2K 40.4 ms on one decoder, 18.9 effective
  (`phone-decode-route.md` §5); the cloud host's 95.8-101.3 ms a frame, WebCodecs, `dbts_b1` G 1 and G 16 at Q 8
  (`groups.md` §Decode in order; no G 8 row there).
* **Reads**: none on a phone. The cloud's 22.3 ms for 27.3 MB is warm, from page cache (frame-path, quoted in
  `cache-options.md` §3).
* Largest fixture `dbts_b1` (107 MB exact): nothing here speaks for a multi-gigabyte series. No Firefox, no Safari.

### 2 · The phone's store, measured (cell S, per load)

Recomputed from `beacon.jsonl` by `round_read.py`'s own definitions (rate = frames x bytes / first write start to
last write end; behind = frames not written by the fill's end); *busy* is the writer's time in writes over that span.

| arm | loads | fill ms (median, range) | write MB/s (range) | one write ms (median of loads) | busy | behind at fill's end | drain past it, ms |
| --- | ---: | --- | --- | --- | --- | ---: | --- |
| none | 6 | 2 647 (2 541-2 833) | — | — | — | — | — |
| coded | 6 | 2 732 (2 492-3 290) | 7.9-10.8 | 14.5 (one write at 26-34 MB/s) | 0.3-0.4 | 1 | 10-19 |
| decoded | 6 | 2 793 (2 760-2 923) | 121.0-131.2 | 108.4 (145-163 MB/s a write) | 1.0 | 40 | 4 135-4 523 |

`read.txt`'s medians of the paired difference from none, same round: coded +41 ms, decoded +186 ms (the round's
fill guard is 220 ms, so both inside it). Read: **coded keeps up with room to spare; decoded is store-bound from its
first frame**, the writer never idle, so 127 MB/s is this phone's `createWritable` ceiling for 17 MB files under a
fill (**measured**). That is under the CDD's class-V floor of "at least 150 MB/s" sequential (**source**, as
`cache-plan.md` §11.2 R8 quotes it) and 0.36x of the ~358 MB/s the three decoders make (**derived**,
`cache-options.md` §3). Writes dropped whenever behind (`cache-plan.md` §11.7, P2) would keep about 10 of 50 frames
of a fill (the 10 written by its end, **measured**).

### 3 · What a revisit saves, theory with these numbers

The AV1 view decodes a group in order on one decoder (`docs/av1/README.md`: "decoders run in parallel only across
groups"), so a frame at group position k (0-7 at G = 8) waits k + 1 decodes when its coded bytes are re-decoded.

| revisit | coded (re-decode, today's D4) | decoded (read 17.0 MB + XXH3) | decoded wins where the read is at least |
| --- | --- | --- | --- |
| phone, a jump to group position 0 | 134 ms (**measured** decode) | 17.0 MB / r | ~127 MB/s (**derived**) |
| phone, a jump to position 7 | ~1.07 s (**derived**) | the same | ~16 MB/s |
| phone, a jump anywhere in a group | mean 4.5 decodes, ~0.6 s (**derived**) | the same | — |
| phone, a scroll back through groups | ~45 ms a frame over three decoders (**derived**) | the same | ~380 MB/s (`cache-options.md` §3: "≳ 0.4 GB/s read + XXH3") |
| phone, a reopen's first picture | one decode, 134 ms | one read | ~127 MB/s |
| phone, the exact series (HTJ2K, intra) | 40.4 ms; 18.9 effective | the same read | ~420 MB/s for a jump, ~900 for a scroll (**derived**) |
| desktop host, a scroll back | ~92 ms a frame at its fill's pace (**measured** fill, 4.6 s / 50) | ~14 ms warm (**derived** from 22.3 ms / 27.3 MB) | met warm; cold unmeasured |

XXH3 of 17 MB is ~1.6 ms on x86 (**derived** from CACHE-INV-DIGEST's 0.042 ms for 0.46 MB); on a phone unmeasured,
taken as small beside the read (**assumption**). The 256 MiB decoded memory window holds the last 15 frames of this
size either way: every row above is a revisit past it.

### 4 · The rule for when decoded frames pay

With f the decoded frame's bytes, d one decode, n decoders, w and r the store's write and read rates, G the group:

1. **Writes keep up**: w >= n x f / d. Else the fill ends with frames behind, and either the memory holds them, the
   writes are dropped (most frames never kept), or the fill waits (refused, R8).
2. **Reads beat the re-decode**: f / r + hash < (k + 1) x d for the revisits that matter; for a scroll back,
   f / r + hash < d / n.
3. **The store holds it**: 852 MB a series decoded against 23 MB coded, 37x (`cache-options.md` §3); with no
   eviction (Amendment 2 (c)) that is CACHE-INV-QUOTA's question.

| device | 1 write | 2 read | 3 bytes | decoded frames pay |
| --- | --- | --- | --- | --- |
| the phone (cell S) | **fails**: 127 against ~358 MB/s (**measured** / **derived**) | unmeasured; wins mid-group jumps if r >= 16-64 MB/s | 37x | **no**: most frames are never kept |
| the desktop host | **holds**: 380-402 against 185 MB/s (**measured**, ~0.5 of saturation) | holds warm, ~14 against ~92 ms; cold unmeasured | 37x | **yes, on revisits**, if cold reads hold |

One phone's flash is not every phone's: a phone writing over ~358 MB/s would pass rule 1 (no such phone measured
here). No readable key tells a fast store from a slow one (`phone-decode-route.md` S1-S3), so a device-class switch
would have to measure itself, e.g. write decoded frames only while nothing is behind: a second writer and a live
rule, for a phone that keeps ~10 of 50 frames.

### 5 · Recommendation

* **Coded only (D4) stays the cache's shape on every device** next week as on Friday. Its revisit cost on the phone,
  up to a group's decode (~1.07 s), is the group length's to shorten (an ingest trade of bytes for jump latency), not
  a decoded store's: that store cannot be written fast enough on the measured phone.
* **Decoded frames, desktop only, are not built** until (a) a cold-read cell on the cloud host (a new browser process
  on the kept profile, `cache-plan.md` §8 cell O, at 2560 x 3328) shows rule 2 holds cold, and (b) the owner says a
  desktop's revisit latency (~80 ms a frame saved, warm, **derived**) is worth 37x the bytes and a second writer.
* **P1 on a phone** (cold read + XXH3 of a 17 MB frame) is for the record: it cannot change the phone's answer while
  rule 1 fails.

## For the owner

We asked whether it is worth keeping the big decoded pictures on the device, instead of only the small compressed
ones, so that going back to a slice skips decoding it again. The phone answered on Monday: while it fills a series,
its storage takes the big pictures at about 127 MB a second, but its decoders make them about three times as fast, so
by the end of every fill 40 of the 50 slices were still waiting to be written (measured, one phone, six fills each).
The compressed slices kept up easily. So on that phone the decoded store would hold only a fifth of the series unless
the fill waited, which we refuse. On the cloud desktop the storage was fast enough, and reading a picture back took
about 14 ms against roughly 90 ms to decode it again, but that read was from warm memory; a truly cold read is not
measured. The saving would be on going back past the 15 slices kept in memory, at the price of 37 times the storage
and a second writer. My recommendation: keep only compressed slices everywhere; consider decoded ones for desktops
only after one cold-read measurement and only if you decide that desktop revisit speed matters. What would make a
phone's revisits faster is shorter AV1 groups, which is an ingest trade, not a cache one.
