# What the doubted mechanisms earn: the defence

Row COMPLEXITY-DEFENCE of `docs/queue-measure-2026-12-22.md`, 2026-12-22. For each mechanism one of the five skeptic pages
(`docs/queue/COMPLEXITY-{SERVER,CLIENT,DECODE,INGEST,BUILD}/page.md`) says does not pay, or whose benefit it says is missing,
this argues the other side at its strongest, from the commit that added it, the row that measured it, the case the skeptic
missed and what broke before it, then marks it. Read at `claude/release-v0` `aa8e4958e` (the skeptics' tip), with full history
(the clone was unshallowed). Blind to the skeptics' reasons beyond their pages. Nothing edited, run or timed; no phone, no lab host.

**Per area, with every argument and its sources:** [server](server.md) · [client](client.md) · [decode](decode.md) ·
[ingest](ingest.md) · [build](build.md).

**Fixtures and limits** (of every number on these pages, each quoted from a file at `aa8e4958e` with its label): 19 DBT volumes of
one dataset, three timed (`dbts_a1`, `dbts_b1`, `dbts_c1`); ultrasound `usb_cine`/`usb_cine_rgb` are lossy-sourced, a function
check only; 4-core cloud containers without a GPU, software WebCodecs, headless Chromium; the userspace relay or netem, not a radio;
one phone on one home Wi-Fi evening (2026-11-11). Nothing here was measured on a phone over cellular. Defect histories come from
commit messages, so a defect count is a floor. Labels: *measured*, *derived*, *theory*, *source*.

## Marks

88 mechanisms (rows split where one row held two mechanisms with different answers).

| Area | Skeptic holds | Defence holds | Only an experiment tells |
| --- | --- | --- | --- |
| Server | 6 | 7 | 6 |
| Client | 2 | 12 | 7 |
| Decode | 9 | 11 | 3 |
| Ingest | 8 | 4 | 4 |
| Build | 3 | 4 | 2 |
| **All** | **28** | **38** | **22** |

**Where the skeptic holds** (the candidates for COMPLEXITY-SUMMARY): server 1 (the repeated-Initial patch), 2 (`bbr-bound`),
3 (the planner's served set), 4 (lab arms in product types), 15 (the digest pairing), Q3 (one store a series); client 1 (the
QUIC/WebSocket race), 3 (the clock's lab tick sources); decode 2, 3a, 4b, 9, 10, 12, L1, L2, L4; ingest 1, 5a, 6, 8, 9, 10, 12b,
14; build 1 (the nightly timing job), 6 (the lab steps in the gate, but for the deploy tests and host-name guards filed under
`lab:`, which should stay blocking), 7 (the native client's steps). Each area page names the row.

**Where the defence holds against a skeptic's doubt**, the strongest: the 15 s per-ask waiter (client 6: the 3 s stall watch
doubles at each firing and never resets, `downloader.js:601` and `:786`, so after three firings it waits 24 s and the 15 s waiter
is the first detector, *derived from code*); the decode overlap (decode 1: DECODE-OVERLAP-MEASURE with three decoders measured
the fill −15/−12/−19 % at 1×, the opposite of the +3.5 % the skeptic quoted from a one-decoder run); the `latest:false` arm of
ingest revisions (ingest 5b: it stops an older revision being placed over a newer one, and revisions ≥ 2 are produced today);
the dev image on both platforms (build 3: its four red runs are a registry "unknown blob" error that also failed the prod push).

## The experiments that decide the rest

Each named with its arms in its area page; ordered here by how many marks one run would settle.

| Experiment | Settles | Where it can run |
| --- | --- | --- |
| P0 on the deploy target: read path `auto` vs `pool`, interleaved, cold sessions at 64 and 256 | server 6, build 2 | the deploy target (not a phone, not the lab host) |
| One Wi-Fi rerun of `bbr` vs `cubic-restart` under ranked streams | server 8, Q4 | a phone on Wi-Fi |
| A phone on Wi-Fi, `dbts_b1`: view vs level delivery; HTJ2K vs lossless AV1 (with the ultrasound as a function check) | client 8, ingest 2 | a phone on Wi-Fi |
| D1: each site logs its upload drops for two weeks (C1, netem, as the lab substitute) | ingest 4, 11 | sites; C1 in a container |
| A phone fill, `dbts_b1`: `startOnNeed` on/off (decoder CPU, fill); `readMin` 16 KB on/off (renderer peak, re-dials) | client 2, 9 | a phone |
| One iPhone 61 MB fill, recycling on/off | client 10 | an iPhone |
| `check.mjs bench` on a phone GPU, one-pass vs two-pass paint; a timed scroll, 256 vs 64 MiB of decoded frames | decode 14, 15 | a phone |
| Container, interleaved: `POOL_CAP = 0` vs 64; grace 0 vs 2 s with a client that FINs after its last ask; 1 vs 4 tile slots through the relay; ring 8 vs 0 peak memory with the cache on | server 9, 13, 7; decode 5 | a cloud container (times between arms only) |
| Container: progress throttle on/off (page main-thread busy time); one queue vs two (ask wait, AV1 4×); the four unmutated dispatch-rig pairs | client 5, 11, 15 | a cloud container / CI |
| PGO vs plain image, N concurrent paced fills at 103 Mbit/s | build 4 | the deploy target |
| The open visually-lossless Q measurement | ingest 3 | already a question in `docs/` |

## Numbers corrected

In full, each with its source quoted, in each area page's §Numbers corrected. The ones that move a verdict:

* **Decode 1**: the skeptic's +3.5 % slower overlap is a one-decoder run; with three decoders the fill was −15/−12/−19 % at 1×
  (`docs/queue/DECODE-OVERLAP-MEASURE.md:12`), a result missing from `docs/`.
* **Decode 7**: the "near tie" of WebCodecs and dav1d pairs two unpaired runs; paired, WebCodecs is faster on every stream.
* **Server 1**: +699.5 to +701.0 ms is the cell where the first flight is dropped on purpose; at 1 % loss the 0.8 % of Chromium
  opens go from 1 166–1 174 ms to 248–252 ms, about 220 ms ahead of the owner's chosen setting at 467–471 ms
  (`docs/transport/transport-conclusions.md:1902–1903`).
* **Server 9, 11, Q3**: memory at rest is mostly the allocator's (523 MB with the pool held to one buffer); the shipped GSO cap 24
  measured −9 to −21 % CPU per ask, not the uncapped 45's −16 to −21 %; the store index costs 64 B to 5.4 KB a session.
* **Client 6, 12, 14**: the stall watch is not a fixed 3 s (above); `askDepth` 4 vs 2 measured 8.50 vs 8.00 Mbit/s; a phone reopen
  is on file (16 of 16 frames from the cache).
* **Ingest 5, 8, 12**: "no producer" is wrong for revisions ≥ 2; the server already prints `read_fast_path=` with a warning
  (`banner.rs:24`); the WAL quote is from `pacs-receiver.md:155`, not `defaults.md`.
* **Build**: `dev-server.py` is named by 145 files, not "over 20"; `docs/adr/disk-access.md:140`'s "the ring is 56–75 % of a miss"
  is wrong at its source: it is a 56–75 % CPU cut on the sandbox, and on the workstation depth 1 is a tie (`:160`).

**Checked by this session** (five citations, against the tree): `downloader.js:601`/`:786`; `TILE_SLOTS` at
`read_path.rs:26`; commit `1c75d3a27` (a WIP reader hand-off, not a slot fix); `transport-conclusions.md:1902`;
`DECODE-OVERLAP-MEASURE` fill −15/−12/−19 %. All five as the defence says.

## For the owner, in plain words

Of 88 places the skeptics doubted, about a third (28) really do cost more than they give, and those are the list to cut from.
About four in ten (38) earn their keep once you look at why they were added: several guard against a hang or a lost upload,
and a few doubts rested on a wrong number. The other quarter (22) cannot be judged from what is on file; most need one run on a
phone over Wi-Fi or one run on the server that will serve readers, and the table above says which run settles which. Nothing
was changed; COMPLEXITY-SUMMARY turns this into the short list for your decision.
