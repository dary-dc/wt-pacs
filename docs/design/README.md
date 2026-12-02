# The design, for Friday's discussion

The entry for the owner and the team, 2026-12-04: what the system is, the decisions that shape it most, what we do
not know, and what next week asks. Plain words first; every number keeps its label (**measured**, **derived**,
**theory**, **source**) and the fixture it came from. State as of 2026-12-02 04:30 UTC; a decision's own page is
where it is kept current, not here.

## What it does

A radiologist opens a breast DBT stack or an ultrasound clip in a browser, on a phone over wireless or on a desktop,
and should see a first picture fast, the whole series soon after, and every slice they scroll to without a wait. Any
slice they ask to see exactly is the original, bit for bit, and checked. All of it at the least server and network
cost a reading session (`README.md` §Purpose, the one statement of the goal).

## The system on one screen

The map is drawn from the code, one diagram a flow (opening a study, the fill, a jump, cine, window and level, the
exact frame and its check, a refused frame, where the cache sits): [`ARCHITECTURE.md` §The system, one screen per
flow](https://github.com/dary-dc/wt-pacs/blob/41c5096e0fc501d9dae26bfe40b629bb50828d4f/docs/ARCHITECTURE.md#the-system-one-screen-per-flow)
(PR 451, under review; once merged it is [`../ARCHITECTURE.md`](../ARCHITECTURE.md)). In one sentence: the PCS hands
each series over already encoded; the server keeps it as one file and sends frames over one WebTransport stream; in
the browser a downloader asks for frames in the order the reader needs them, decoders unpack them, and the view
worker paints them, keeping the compressed bytes so nothing is sent twice.

## The decisions, most impact first

The starting ranking is [the inventory of 12-01](https://github.com/dary-dc/wt-pacs/blob/1591da7f4e3df19483ea497e6aedd36f80c931b7/docs/queue/DESIGN-PAGES/inventory.md) §C;
the owner's amendments since overrule it. Each decision gets a page of its own: the delivery, client and wire pages
come beside this file from `claude/design-pages` (rows DESIGN-PAGES-DELIVERY, -CLIENT, -WIRE); the link in each
line is today's evidence.

| # | decision, in one line | for Friday | page |
| --- | --- | --- | --- |
| 1 | **What is sent first.** A small lossy AV1 view of the whole series first, the exact slice on request; or the exact series alone; or a *resolution preview* (a smaller level of the exact slice, shown first where the slice is about twice the screen or more, never enlarged). Which wins depends on the link and the series' size ([link profiles §5, derived](https://github.com/dary-dc/wt-pacs/blob/1d237ba9513e444f75a8d687a82b6e789f40b44a/docs/transport/link-profiles.md)) | the AV1 view by default; the other two from the page's URL (built, PR not yet open) | delivery |
| 2 | **The final image is lossless, and checked.** Each exact slice carries a digest of its pixels; only a slice that matches is marked *Lossless*. The AV1 view claims nothing and is labelled neutrally, *AV1 view* ([`frame-integrity`](https://github.com/dary-dc/wt-pacs/blob/aabe77bf8793d94854e15a3ee40a4210ad88e427/docs/decisions/frame-integrity.md)) | in the release (PRs 452, 457 merged) | delivery |
| 3 | **A window ahead of the scroll.** Ask the slices nearest the reader first, in the direction they scroll, drop asks already passed, whole groups at a time; loading the whole series is the case where the window reaches its end ([`ask-model.md` §12, theory](https://github.com/dary-dc/wt-pacs/blob/2386f6fe8f7c772b6da75a4fde922356b6ac30a9/docs/client/evidence/ask-model.md)) | designed; two review blockers being fixed; default only if timed better, else a setting | client |
| 4 | **The cache keeps compressed frames, never evicted.** The downloader stores each slice's coded bytes in the browser's file area, so a scroll back, a second *Lossless* press or a reopen reads them locally ([`cache-plan.md` §11](https://github.com/dary-dc/wt-pacs/blob/6a036d29f55b3e48575099e66305183532893edb/docs/client/evidence/cache-plan.md)) | built (PR 458), under review; untimed on the real volumes | client |
| 5 | **The view worker.** The view, its memory of decoded slices and the painter run off the page's thread. With the page kept busy the page view dropped about 6 cine frames in 100 and the worker none, on the phone and the laptop; everything else tied (measured, phone round 2, [`round-2.md`](https://github.com/dary-dc/wt-pacs/blob/4b7f4566d72de04d9cc6fd9f74b467939a6d813a/docs/phone-rows/round-2.md)) | decided 12-01; the page view to be removed by commit (row SIMPLIFY-BUILD-VIEW) | client |
| 6 | **WebTransport is the one wire**, one shared stream, asks before the bulk; a WebSocket can be chosen from the URL to compare ([QUIC against TCP, sources](https://github.com/dary-dc/wt-pacs/blob/1591da7f4e3df19483ea497e6aedd36f80c931b7/docs/queue/QUIC-TCP-SOURCES/notes.md)) | WebTransport by default; WebSocket switch built (PR 464) | wire |
| 7 | **The phone decodes, not the network, on a fast link.** Over home Wi-Fi the view arrives in about 0.3 s (derived) and the phone's three decoders are busy 83 % of the fill (measured), so the exact series, cheaper to decode, filled faster: 1.74 s against 3.68 s, then 2.41 s with a copy overlapped (measured, days apart) ([diagnosis](https://github.com/dary-dc/wt-pacs/blob/a9424daca11e556b663e7a2f0c71fa0089238f0d/docs/decode/README.md)) | known; three cheap levers queued for a phone cell | delivery |
| 8 | **The server reads a frame inline when the page cache holds it, through io_uring on a miss**, and serves asks in the order they come; the client alone decides the order ([`disk-access.md`](../adr/disk-access.md)) | in the release | wire |
| 9 | **What the PCS must send.** It is the one writer of metadata; nothing in the product route makes the AV1 view yet, and almost every archive ultrasound clip is lossy or colour, refused or served without a view (measured on headers) ([`pacs-sync`](https://github.com/dary-dc/wt-pacs/blob/aabe77bf8793d94854e15a3ee40a4210ad88e427/docs/decisions/pacs-sync.md)) | unchanged; the demo's series are made by the lab's ingest | (the map) |

## What we do not know

* **Fixtures.** Three timed DBT volumes (`dbts_a1`, `dbts_b1`, `dbts_c1`) of one dataset; the largest, `dbts_b1`, is
  107 MB exact, so no claim reaches a large series. Only `dbts_b1` has slices about twice a phone screen, so the
  resolution preview is measured on one volume.
* **Devices.** One premium phone on one home Wi-Fi link; desktops stood in for by a 4-core cloud host without a GPU,
  and the laptop's Chrome for the view decision. No Safari anywhere, Firefox's store unrun.
* **Links.** Characterized in theory only (`docs/transport/link-profiles.md`); every timed cell ran on a relay or an
  emulated link, not a radio. Next week's demos run on 5G, which nothing here has measured.
* **Ultrasound.** No lossless-sourced breast ultrasound clip; `usb_cine` is lossy-sourced, a function check only.
* **Reading.** No reader study: the AV1 view's quality setting was chosen by no measurement, which is why the view
  claims nothing.
* **Memory and the cache.** The phone ran 9.3 GB into swap in round 2's memory cell, and round 1's +1.45 GiB after
  worker loads is unexplained; the cache is not yet timed on a phone or on the three volumes.

## Next week's questions

* **Links**: real profiles for home Wi-Fi and 5G, against the eight predictions written beforehand (link profiles §7).
* **Transport**: the WebSocket against WebTransport on real links (a tie is predicted below about 500 Mbit/s); the
  initial window and `bbr`.
* **The deliveries by size**: when a small series is best sent exact and whole, when a large one wants a preview
  first, and how to preview a multi-gigabyte series.
* **Large series**: public fixtures large in bytes and in slices, to test the window and the preview at real size.
* **The cache's three open parts**: a digest for view frames from the ingest; decoded frames on devices whose storage
  keeps up; a full store and the browser's quota on a phone.
* **The phone's decode**: reuse one copy buffer, code the view in tiles, single-frame groups (about 1 % more bytes,
  derived), each one timed phone cell.

Words used here are defined once in [`../glossary.md`](../glossary.md).
