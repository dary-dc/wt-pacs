# Ingest — the link from the site to the PACS

*Queue row 154, LINKTCP, 2026-10-11. Theory only: read from sources, nothing built, nothing timed. The decision is the
owner's of 2026-10-11 — **the hospital→PACS link is TCP** (HTTPS) — and this document writes down its reasons and what
QUIC would have to show before it returns. Every choice left open is the owner's (§8).*

*Corrected 2026-10-26* ([`pacs-receive-design.md`](pacs-receive-design.md) §1–§2): the sender is the **PCS** (the
hospital-side component, another team's), and what it sends is a **submission package**, one file per series; this
file's "site" is the PCS's host. The package's proof is its **XXH3** (in its name), not a bundle SHA-256. The owner
accepts different transports per link (10-25/26): one application handler, a TCP or a QUIC listener chosen by config
(§11, proposed).

**The link in question.** The site's ingest uploads coded bundles and their metadata, files of ~0.1–50 MB, a few to a
hundred GB a day, from a wired host in a hospital network to the server, over a WAN of ~10 Mbit/s–1 Gbit/s at 10–150 ms
RTT. It is the reverse of the viewer's fill: **the site sends, the server receives**, and nothing on it is interactive.
The viewer's own transport (WebTransport over QUIC, [`../ARCHITECTURE.md`](../ARCHITECTURE.md)) is not in question
here.

## Contents

1. [The answer in plain words](#1-the-answer-in-plain-words)
2. [CPU per byte](#2-cpu-per-byte)
3. [UDP on the way out](#3-udp-on-the-way-out)
4. [Long fat paths: what a TCP host needs](#4-long-fat-paths-what-a-tcp-host-needs)
5. [What QUIC's advantages are worth here](#5-what-quics-advantages-are-worth-here)
6. [Published bulk-transfer comparisons](#6-published-bulk-transfer-comparisons)
7. [Resumable upload over HTTPS](#7-resumable-upload-over-https)
8. [What would have to be true for QUIC to win](#8-what-would-have-to-be-true-for-quic-to-win)
9. [The owner's decisions](#9-the-owners-decisions)
10. [Sources](#10-sources)
11. [The carrier for the PCS's packages](#11-the-carrier-for-the-pcss-packages)
12. [The carrier, built](#12-the-carrier-built)
13. [Which QUIC carries the upload](#13-which-quic-carries-the-upload)
14. [The transport seam, now that the sender is ours](#14-the-transport-seam-now-that-the-sender-is-ours)

## 1. The answer in plain words

* **QUIC's wins are for a different link.** They come from a faster handshake and 0-RTT on short connections,
  loss recovery without head-of-line blocking when many streams share a lossy path, and migration when a phone
  changes networks. An upload from a wired host over one long-lived connection has one handshake a day, little
  loss, nothing to multiplex that parallel TCP connections cannot carry, and an address that does not move (§5).
* **QUIC's costs fall on this link.** QUIC in user space spends **~2–3× the CPU per byte** of kernel TCP with
  segmentation offload — 3.5× before Google optimised it, ~2× after (Langley et al. 2017; de Bruijn and Dumazet 2018),
  ~3× against TCP with TSO on one 10G testbed (Ploch 2022) — and the expensive side is the **receiver**, which here is
  our server (Zhang et al. 2024: 2.5× on the receiving client, 744 K datagrams against TCP's 58 K per GB) (§2).
  **At a few GB a day this is noise** (100 GB at 4 ms/MB is ~7 core-minutes a day); it decides only the peak rate one
  connection can reach, and both stay far above 100 Mbit/s on a server core.
* **The decisive cost is reachability.** Google found **4.4 % of clients could not use QUIC** in 2016, "commonly found
  in corporate networks … behind enterprise firewalls" (Langley et al. §7.2), and today's firewall vendors — Palo
  Alto, Zscaler, Cisco, SonicWall, Microsoft Defender — **recommend blocking QUIC** so that TLS inspection works. HHS's
  HICP asks hospitals for default-deny egress through web proxies. **No published rate exists for hospitals** — the
  inference is that UDP/443 is shut more often there than on average, not a measurement (§3). A QUIC uploader
  therefore needs a TCP fallback anyway (RFC 9308 §2), which is the link the owner chose.
* **TCP needs tuning on a long fat path, not a new protocol.** Linux's defaults cap one upload's in-flight data at
  `tcp_wmem[2]` = 4 MiB, ~670 Mbit/s at 50 ms and ~220 at 150 ms; a receiver before kernel 6.16 caps it lower still
  (6 MiB of receive buffer, ~500 / 170 Mbit/s). Up to 100 Mbit/s the defaults suffice; for 1 Gbit/s a site host
  raises a few sysctls (§4). A QUIC stack needs the same: its flow-control windows have the same bandwidth × RTT floor.
* **Published comparisons favour QUIC on short web loads and lossy access links, and TCP on bulk at high rate.**
  None measured an upload, none at our RTT with CPU, and several found the **congestion controller**, not the protocol,
  decided the result (Yu and Benson 2021; Wolsing et al. 2019) (§6).
* **Resume and integrity are the application's, on either transport.** S3-style multipart (client-chosen parts,
  per-part checksum, idempotent part retry), tus (server-held offset, per-chunk checksum), the IETF resumable-upload
  draft (server-held offset, **no** integrity in -13) and rsync (whole-file checksum, partial files) each give a
  different mix (§7). The package's own XXH3 (this said the bundle's SHA-256) and per-frame digests are the end-to-end proof whichever is chosen.

## 2. CPU per byte

What the sender and the receiver spend on the CPU per MB moved. Every number below comes from a LAN or loopback
testbed with RTT under 1 ms: **nobody published CPU per byte at 10–150 ms RTT**, and de Bruijn notes the GSO/GRO gains
on WAN-facing servers "are less clear". Derived figures assume one saturated core, 1 MB = 10⁶ B.

| stack and side | source, setup | measured | ms of CPU per MB (derived) | core share at 1 Gbit/s · 100 Mbit/s |
| --- | --- | --- | --- | --- |
| TCP + TLS, no offload, server sends | Ploch 2022: Xeon E5-1650 v3, 10G, nginx 1.18, OpenSSL 1.1.1n | ~4 000 Mbit/s, server core saturated | ~2.0 | 0.25 · 0.025 |
| TCP + TLS with TSO, server sends | Ploch 2022, same | 4 424 Mbit/s at ~72 % of a core | ~1.3 | 0.16 · 0.016 |
| TCP + TLS, client receives (wget) | Jaeger et al. 2023: EPYC 7543, 10G, kernel 5.10, defaults | 8 010 Mbit/s, client CPU the limit | ≤ 1.0 | ≤ 0.13 · — |
| TCP + TLS (HTTP/2), Chrome receives | Zhang et al. 2024: i7-6700, 1G, 0.23 ms | 1 GB in 9.32 s at 77.5 % | 7.2 | 0.9 · 0.09 |
| QUIC, Chrome receives (no GRO) | Zhang et al. 2024, same | 1 GB in 18.60 s at 96.9 % | 18.0 | 2.25 · 0.23 |
| QUIC, quiche server, GSO | Ploch 2022 | 2 054 Mbit/s, server core saturated | ~3.9 | 0.5 · 0.05 |
| QUIC, LSQUIC / quiche server | Jaeger et al. 2023 | 3 250 / 2 530 Mbit/s (16× receive buffer) | ~2.5 / ~3.2 | 0.3–0.4 · 0.03–0.04 |
| QUIC, ngtcp2 sender, GSO | König et al. 2025: Xeon W-2145, 10G, kernel 5.15 | 4.94 Gbit/s, one sender core | ~1.6 | 0.2 · 0.02 |
| QUIC, quicly, GSO + GRO | Mukherjee et al. 2025: 25G, Linux 5.4 | 7.2 Gbit/s | ~1.1 | 0.14 · 0.014 |

**Why the gap.** Three costs, all per packet rather than per byte:

* **System calls and packets.** Kernel TCP hands the NIC 64 KB and lets it cut 1 500-byte packets (TSO), and the
  receiver merges arriving packets back into large buffers (GRO): Zhang's TCP receiver saw ~17 KB per packet reaching
  the transport, QUIC's ~1.34 KB. On transmit, de Bruijn and Dumazet measured TCP with TSO at 0.49 cycles a byte
  against UDP with GSO at 1.38 — **2.8×** — before any QUIC logic or encryption.
* **Acknowledgements in user space.** QUIC builds and parses its ACKs itself: 2.97 s of Chrome's 8.5 s packet thread
  per GB (Zhang, Table 4). ACK frequency (draft-ietf-quic-ack-frequency) cuts this; Fastly took quicly from 196 to
  466 Mbit/s on one 400 MHz core with fewer ACKs, GSO and 1 460-byte packets — **parity with TLS over TCP, but a TCP
  without TSO** (Oku and Iyengar 2020).
* **Encryption per packet.** AES-GCM over 9 000 B costs 5 100 ns in 1 500-byte packets and 2 578 ns as one unit
  (Mukherjee et al.): ~0.57 against ~0.29 ms per MB. TCP can move TLS into the kernel (kTLS) and onto the NIC: NVIDIA
  measured 25–51 % less CPU with TX offload; Netflix serves 380 Gbit/s with NIC kTLS from one host.

**What it means here.** The **server receives** the upload, and receive is QUIC's weak side (Zhang: no GRO, ACKs in
user space). quinn has GRO on Linux ([`../native/quic.md`](../native/quic.md) §1), which closes much of Zhang's gap;
how much is not measured. At this link's volumes the totals are small either way — 100 GB a day costs ~130 core-seconds
at 1.3 ms/MB and ~400 at 4 ms/MB — so CPU per byte matters for **one connection's peak** (2–5 Gbit/s for QUIC on a
server core, far above this link) and for a server taking many sites at once, not for one site.

*Not read:* Yang et al., "Making QUIC Quicker with NIC Offload", EPIQ '20 (ACM 403, no open copy) — the "up to 3.5×
the CPU cycles of optimized TCP and TLS" attributed to it reaches us second-hand only.

## 3. UDP on the way out

**Measured rates — all from 2015–2016, none for hospitals.**

| source | population | result |
| --- | --- | --- |
| Langley et al., SIGCOMM '17 §7.2 | YouTube clients reaching Google, Nov 2016 | 95.3 % used QUIC; **4.4 % could not** ("QUIC or UDP is blocked or the path's MTU is too small"), "commonly found in corporate networks"; 0.3 % rate-limited; "We have not seen an entire ISP blocking QUIC or UDP" |
| Swett, IETF 96 slides, Jul 2016 | Google properties | QUIC works 93 %; UDP blocked for the user 4.5 %; for the AS 0.2 %; rate-limited 0.3 %; Chrome loses the race to TCP 2 % |
| Edeline et al., arXiv 1612.07816 | RIPE Atlas, 2015–16 (UDP, not port 443) | 3.66 % (82 of 2 240) and 3.20 % (296 of 9 262) of probes block UDP; "especially concentrated in enterprise networks" — a claim cited from Reddy et al., not measured |

RFC 9308 (2022) §2 quotes "between 3 % and 5 % of networks" from the two 2016 sources. Later work (Rüth et al. 2018;
Zirngibl et al. 2021; Cloudflare's HTTP/3 share, 21 % of requests in 2025) measures servers and adoption, not client
blocking. *No published Chrome telemetry on blocked rates after 2017 was found.*

**Vendor guidance — recommends blocking.** The reason is the same everywhere: TLS inspection, URL filtering and DLP do
not see into QUIC, and blocking it makes browsers fall back to TCP, which they can decrypt.

* **Palo Alto Networks**, PAN-OS admin guide: "block … QUIC protocol unless for business reasons … Create a Security
  policy rule to block QUIC on its UDP service ports (80 and 443)".
* **Zscaler** (2024): "Zscaler currently recommends that enterprise customers block QUIC as a best practice".
* **Cisco Secure Firewall**: "As a best practice, we recommend you to block QUIC traffic".
* **SonicWall** (2026): "firewalls often block QUIC, forcing the browser to fall back to standard HTTPS over TCP".
* **Microsoft Defender for Endpoint**: QUIC is "not supported with network protection … block QUIC traffic via the
  Windows Firewall". Against it, Microsoft 365's connectivity principles list blocking QUIC among things "known to
  cause connectivity issues".
* **Fortinet** FortiOS 7.4.2+ defaults QUIC to *inspect*, not block.

**Healthcare.** HHS 405(d) HICP (Technical Volume 2, 2022) asks for perimeter rules "configured with a default-deny
ruleset", egress limiting for sensitive zones and outbound web proxies; NHS HSCN's perimeter guidance says an allow
list "should be applied that only allows authorised protocols, ports and applications". Neither names QUIC. A cloud
imaging gateway's datasheet (Philips' DICOM gateway for AWS HealthImaging) asks for **outbound 443/TCP only**, and AWS
HealthImaging, Google Cloud Healthcare and Azure's DICOM service document HTTPS uploads, none HTTP/3. **That UDP/443 is
shut at hospitals more often than the 4–5 % average is an inference from this guidance, not a number.**

**What a QUIC link would need as a fallback** (RFC 9308 §2, RFC 9312 §4.5–4.6, draft-ietf-happy-happyeyeballs-v3-04,
Chromium `main`):

1. A TLS 1.3 over TCP path, with its own multiplexing — RFC 9308: applications "must either be prepared to accept
   connectivity failure … or be engineered to fall back". That path is the TCP link, whole.
2. A race, or TCP delayed by 250–300 ms (Happy Eyeballs v3 recommends 250 ms; Chromium uses 1.5 × SRTT, 300 ms when
   unknown), counted as won only when TLS completes, because of TCP-terminating proxies.
3. Detection of failure after the handshake, not only of it: a firewall in 2016 let QUIC's first packets through and
   dropped the rest, a "packet black-hole" that defeated Chrome's fallback (Langley §7.5).
4. Memory of a broken network with backoff (Chromium: 5 minutes, doubling).

So QUIC on this link is **QUIC plus TCP**: two transports to build, test and support at every site, where TCP alone
reaches all of them.

## 4. Long fat paths: what a TCP host needs

**The floor.** A sender can have at most one window in flight per round trip, so the window must be at least
bandwidth × RTT (the BDP): 100 Mbit/s × 50 ms = 625 KB; × 150 ms = 1.9 MB; 1 Gbit/s × 50 ms = 6.25 MB; × 150 ms = 18.75
MB. A smaller window caps the link whatever the congestion controller does: rate ≤ window × 8 / RTT.

**Linux's defaults** (read from `net/ipv4/tcp.c` at v6.12, v6.15, v6.16 and v7.2):

| limit | default | effect at 50 ms · 150 ms |
| --- | --- | --- |
| `tcp_wmem[2]`, the sender's buffer (the site) | 4 MiB, every kernel to 7.2 | in-flight ≤ 4 MiB → ≤ 671 · 224 Mbit/s (a code reading, not measured: unsent and unacknowledged data share the buffer) |
| `tcp_rmem[2]`, the receiver's buffer (the server), to 6.15 | 6 MiB | window ≈ half of it (`scaling_ratio` starts at 128/256) → ~503 · 168 Mbit/s |
| `tcp_rmem[2]` from 6.16 (commit 572be9bf9d0d: "TCP performance on WAN is mostly limited by tcp_rmem[2] for receivers") | 32 MiB | ~2 684 · 895 Mbit/s |
| `net.core.wmem_max` / `rmem_max` | 212 992 B (×2 in the kernel) | caps only an application that sets `SO_SNDBUF`/`SO_RCVBUF` itself — which also turns autotuning off: ~68 · 23 Mbit/s |

Both buffers grow on their own (autotuning, `tcp_moderate_rcvbuf` = 1) up to these maxima. **Up to 100 Mbit/s the
defaults suffice at 150 ms; 1 Gbit/s does not fit at either RTT** without raising them.

**The site host's tuning**, for a 1 Gbit/s path (ESnet fasterdata's host-tuning pages; the kernel's `ip-sysctl.rst`):

1. `net.ipv4.tcp_wmem` maximum to at least 2 × BDP: 16 MB for 50 ms, 32–64 MB for 150 ms (ESnet's 10G profile uses
   33 554 432). The server's `tcp_rmem` likewise, or a kernel ≥ 6.16.
2. **Never set `SO_SNDBUF` or `SO_RCVBUF` in the uploader**: it switches autotuning off and caps at the core maximum.
3. `net.core.default_qdisc = fq`: pacing (ESnet reports 2–4× on 50–80 ms paths from pacing alone).
4. `net.ipv4.tcp_slow_start_after_idle = 0` on both ends: by default an idle connection's window halves every
   retransmission timeout down to the initial window, which an intermittent upload on a kept connection pays each burst.
5. The controller: Cubic is Linux's default and ESnet's advice. Mainline's BBR is still v1 at 7.2; v3 is out of tree
   (google/bbr) and specified in draft-ietf-ccwg-bbr-06. Google's WAN probes found BBR "2-20x faster than Cubic" on its
   lowest QoS class, with fq pacing required (IETF 97 ICCRG). BBR matters under random loss; a wired hospital uplink
   with a shallow buffer is where it would show.
6. **Windows hosts:** receive-window autotuning at Normal (the default) and a current build — Cubic is the default
   since Windows 10 1709, and Dropbox found Windows uploads capped at "a few hundred megabits per host" by reordering,
   fixed by RACK-TLP from build 21332.

Below 100 Mbit/s none of this is needed. **A QUIC stack has the same floor**: its stream and connection flow-control
windows must reach the BDP too (msquic's 64 KiB stream default caps one stream near 5 Mbit/s at 100 ms; Jaeger et al.
found the default 208 KiB UDP receive buffer dropped packets at 10G), so tuning is not a reason to prefer either.

## 5. What QUIC's advantages are worth here

* **Handshake.** TLS 1.3 over TCP takes 2 round trips before the first byte, QUIC 1 (RFC 8446 Fig. 1, RFC 9000). With
  one connection kept open, that is **one RTT per connection, ~150 ms at worst, once**. Only a connection per file
  makes it scale: 20 000 files a day at 20 ms is ~400 s of serial wait a day, which keeping the connection open
  removes on either transport.
* **0-RTT: worth nothing for an upload.** 0-RTT data is "not forward secret" and has "no guarantees of non-replay
  between connections" (RFC 8446 §2.3); clients "MUST NOT send unsafe methods" in early data (RFC 8470 §4), and POST,
  PUT and PATCH are unsafe. "Disabling 0-RTT entirely is the most effective defense against replay attack" (RFC 9001
  §9.2). Google's handshake gains were mostly 0-RTT on search (~88 % of desktop connections, Langley et al.) — that
  does not transfer.
* **Migration: worth nothing on a wired host,** whose address does not change. It cuts the other way: UDP mappings in
  NATs "can expire after just thirty seconds" against at least 124 minutes for TCP (RFC 9308 §3.2, after RFC 5382), so
  an idle QUIC connection needs keep-alives every ~30 s (RFC 9000 §10.1.2) where TCP needs none.
* **Stream independence: worth something only under loss, with streams multiplexed.** A lost packet blocks only the
  streams with data in it (RFC 9000 §13), where HTTP/2 over one TCP connection stalls them all (RFC 9113 §1). A
  sequential upload has nothing to block across, and **several TCP connections** give independence at the price of
  unshared congestion control (RFC 9114 §1.1). A wired WAN's loss is low (not measured here).
* **A controller of our own choosing.** In user space the uploader can run BBRv3 or the server's `bbr-bound` without a
  kernel; on Linux TCP BBR is a sysctl (v1 in mainline), so this is worth something only where v3's loss bound matters
  and the site's kernel cannot be chosen.

## 6. Published bulk-transfer comparisons

**No published comparison measured the upload direction.** All are downloads, server to client; the setups decide.

| source | setup | tuned? | result | the authors' cause |
| --- | --- | --- | --- | --- |
| Kakhki et al., IMC '17 | EC2, gQUIC v34 against Apache HTTP/2 on kernel 4.4; 5–100 Mbit/s, +0–100 ms, 0.1–1 % loss; to 210 MB | QUIC tuned to Google's servers, TCP defaults | QUIC ahead in every desktop case but many small objects; 79 Mbit/s against 46 under 50–150 Mbit/s varying | loss recovery, no HOL blocking; QUIC took ~2× its share against TCP |
| Shreedhar et al., IEEE TNSM 2022 | Raspberry Pi 3, 100 Mbit/s residential, Google Drive downloads 1 KB–2 GB, 2018–21 | production | **TCP's mean higher above 20 MB**, QUIC's at or under 20 MB; QUIC ≈ 90 % CPU against ≈ 50 % "to achieve similar throughput" | handshake on small files; `recvmsg` cost on large ones |
| Wolsing et al., ANRW 2019 | web page loads, DSL 25 Mbit/s 24 ms, LTE 10.5 Mbit/s 74 ms | TCP tuned (IW32, pacing, no slow start after idle) | tuned TCP gains 5–8 % on stock; QUIC 9–14 % more | handshake; "choice of the congestion control algorithm has a much larger impact than the protocol itself" under loss |
| Yu and Benson, WWW '21 | production endpoints, 10 Mbit/s, +50/100 ms, 0–1 % loss, 100 KB–5 MB | production | H3 ahead at 100 KB, "essentially equivalent" from 1 MB | "largely determined by the server's choice of congestion-control algorithm" |
| Kempf et al., CoNEXT 2025 | 40 Mbit/s, 40 ms, kernel 6.1, 100 MiB | OS defaults | TCP 37.37 Mbit/s (16.5 drops); picoquic 37.09 (861); quiche 34.67 (687); ngtcp2 15.93 (503) | user-space pacing and GSO bursts |
| Jaeger et al., IFIP Networking 2023 | 10G LAN, 8 GB | defaults, then tuned | TCP 8 010 Mbit/s; QUIC 52–3 004, ≤ 4 900 tuned | user-space packet I/O; small UDP buffers |
| Zhang et al., WWW '24 | 1G LAN, 50 MB–1 GB | buffers > 10 × BDP | equal below ~500–600 Mbit/s; QUIC up to 45.2 % slower at 1 Gbit/s | receiver: no GRO, ACKs in user space |
| König et al., IFIP Networking 2025 | 10G, +0–300 ms, 0–2.5 % loss | raised buffers | best QUIC pair 4 172 Mbit/s; quiche 4.16 → 0.15 Gbit/s at +5 ms | one sender core; packet processing |

**Read together.** At the link's rates (≤ 1 Gbit/s), with low loss and a long connection, the comparisons that match
it best — Kempf at 40 Mbit/s and 40 ms, Shreedhar's large cloud-storage files, Yu and Benson from 1 MB — show **TCP
equal or ahead**, and QUIC's wins elsewhere come from handshakes, lossy access links and congestion controllers. ESnet,
whose job is bulk transfer on long paths, calls HTTP/3 "Not a good match for high performance data transfers" (2025).
Microsoft says SMB over QUIC "is slower than" encrypted SMB over TCP, citing encryption (SNIA SDC 2021).

## 7. Resumable upload over HTTPS

Who holds the offset, what proves the bytes, and what a retry does. The package's XXH3 (this said the bundle's SHA-256) and the per-frame
digests inside the bundle remain the end-to-end proof in every case; what follows is what the transfer itself adds.

| option | resume: who holds what | integrity | a retried request | an abandoned upload | Rust |
| --- | --- | --- | --- | --- | --- |
| **S3-style multipart** (also GCS, Azure blocks) | the client holds the upload id and its parts (ListParts recovers them); parts 5 MiB–5 GiB, ≤ 10 000 | per part: Content-MD5 or a declared checksum (CRC32C, CRC64NVME, SHA-256, …), `BadDigest` on mismatch; whole object: full-object CRC or a checksum of checksums | re-sending a part number overwrites it: idempotent; a lost Complete is ambiguous (`NoSuchUpload` means aborted *or* completed) | parts billed until aborted; a lifecycle rule cleans them | aws-sdk-s3 1.152.0, object_store 0.14.2 |
| **tus 1.0** | the server holds the offset; HEAD returns it, PATCH must match it or gets 409 with nothing changed | per chunk: `Upload-Checksum` (sha1 required), 460 on mismatch, the chunk discarded; **no whole-file checksum** | a repeated PATCH gets 409; a repeated POST creates a second upload | kept until `Upload-Expires` or DELETE | thin: tus_async_client 0.2.1 (2022), others 0.x |
| **IETF resumable upload**, draft-ietf-httpbis-resumable-upload-13 (2026-10-06, a working-group draft, not an RFC) | the server holds the offset; it "MUST NOT decrease"; a lost state deactivates the upload | **none**: -13 removed its integrity section; RFC 9530 digests can be added by hand, and a recipient "MAY ignore" them | 409 with the correct offset; a completed upload may replay its final response | `max-age` in `Upload-Limit` | none; by hand on reqwest |
| **Plain range PUT** (RFC 9110 §14.5) | nobody: no way to ask the offset | none of its own (RFC 9530 optional) | PUT is idempotent | unspecified | by hand |
| **rsync over SSH**, 3.5.1 | the receiver holds a partial file (`--partial-dir`) | a whole-file checksum always (xxh128 between peers ≥ 3.2), written to a temp file and renamed | a re-run skips files already whole | partial files left in the partial directory | none (spawn the binary) |

**For this link:** files are 0.1–50 MB, so a multipart part (≥ 5 MiB) splits a file into at most ~10 pieces and
most files go in one request; resume matters less than **an idempotent publish per file** — write, verify the
hash (XXH3 since 2026-10-24/25), then rename — which the server already does for a bundle in the plan ([`../FIXTURES.md`](../FIXTURES.md)
§A compiled ingest at the site). A designed upload endpoint is row 153's subject (INGESTDESIGN).

## 8. What would have to be true for QUIC to win

QUIC returns to this link only if **all** of the first two hold and at least one of the rest:

1. **It is reachable at the sites.** UDP/443 outbound open at the hospitals the product serves — a share nobody has
   published (§3). Otherwise TCP must be built anyway, and QUIC is a second path on top of it.
2. **Its receive cost on the server does not cap the link.** quinn with GRO receiving within ~2× of kernel TCP per
   byte, at the server's real site count — unmeasured; quinn's receive cost was never published (row 124, N1).
3. **The path is lossy enough that loss recovery decides,** and the site's kernel cannot run BBR — a controller in
   user space (BBRv3, `bbr-bound`) is QUIC's one lever TCP lacks without a kernel change.
4. **Many independent uploads share one connection under loss,** so stream independence beats several TCP
   connections.
5. **Connections are short and frequent,** so a round trip per connection adds up — which a kept connection already
   removes on TCP.

*Gaps theory cannot close, each a one-line description for the owner, no protocol:* the UDP/443 reachability of real
hospital networks; quinn's receive CPU per byte against kernel TCP on the server; the loss and RTT of real site
uplinks; and the upload-direction bulk comparison no paper has run.

## 9. The owner's decisions

Listed, not taken.

1. **The resumable upload's shape** (compared in §11): S3-style multipart against an object store, tus, the IETF
   draft, a plain per-file PUT with publish-by-rename, or rsync — with row 153's design.
2. **The site host's tuning:** whether the ingest's installer sets the §4 sysctls, documents them, or leaves them.
3. **The server's kernel:** ≥ 6.16 for the 32 MiB receive default, or `tcp_rmem` set by deployment.
4. **The controller on the site host:** Cubic (default), BBRv1 (mainline), or v3 (out of tree).
5. **Whether to measure any §8 gap**, and which first.

## 10. Sources

Fetched 2026-10-11, pinned by version, tag or date and the first 12 hex of the fetched file's sha256. Raw copies are not
committed.

* **Papers:** Langley et al., "The QUIC Transport Protocol", SIGCOMM '17, Google's copy (`e0e622044a20`); Zhang et al.,
  arXiv 2310.09423v2 (`c000afca3e29`); Jaeger et al., arXiv 2309.16395v1 (`ac596357096a`); Kempf et al., "QUIC Steps",
  arXiv 2505.09222v1 (`a776a96ec961`); Kakhki et al., IMC '17, the authors' copy (`00c5e3116b3e`); Shreedhar et al.,
  IEEE TNSM 2022, accepted manuscript (`b64754b24c67`); Wolsing et al., arXiv 1906.07415v1 (`92151af50273`); Yu and
  Benson, WWW '21, the authors' PDF (`3123699f19d2`); König et al., IFIP Networking 2025 (`7e30bca7244a`); Mukherjee
  et al., ANRW '25 (`a18deed56ca3`); Ploch, "QUIC Performance on 10G Links", TUM thesis 2022 (`5798f0de7c63`); de Bruijn
  and Dumazet, "Optimizing UDP for content delivery: GSO, pacing and zerocopy", LPC 2018 draft (`46d3c424defa`); Edeline
  et al., arXiv 1612.07816v1 (`6a2929c85b1b`); Rüth et al., arXiv 1801.05168 (`38cd19925a2a`); Zirngibl et al., IMC '21
  (`41584e18684d`).
* **Talks and posts:** Swett, IETF 96 QUIC BoF slides (`d9398083d0b5`); Trammell and Kühlewind, RIPE 72
  (`29bc7d7887b6`); Oku and Iyengar, Fastly, 2020-04-30 (`da15235b5dce`); Ghedini, Cloudflare, 2020-01-08
  (`47f5497601ab`); Cloudflare, HTTP/3 one year on, 2023-06-06 (`fa9275545644`), and Radar 2025 review
  (`7a9b2d34a068`); Meta, 2020-10-21 (`e8905553e30c`); Watson, kTLS, netdev 1.2 (`20a11fb96e59`); Pismenny et al.,
  netdev 1.2 (`e0a55e6c53b9`); Tuaf et al., netdev 0x14 (`d098c715569c`); Gallatin, EuroBSDCon 2021 (`29af1bf3cda3`);
  Google, IETF 97 ICCRG BBR slides (`e14a7c45700c`); Microsoft, IETF 100 TCPM "Updates on Windows TCP"
  (`174d2aae812f`); Dropbox, 2021-05-03 (`defd6db63887`); SNIA SDC 2021, SMB over QUIC (`853a9a566d88`).
* **ESnet fasterdata:** Linux host tuning, 2025-03-06 (`ce58bd64b73a`); pacing (`132f3f19f1ed`); recent TCP
  (`2c1d8e76c759`); QUIC (`a759cd98ca53`); Windows (`d5b3cabf37dd`).
* **Linux** (torvalds/linux): `Documentation/networking/ip-sysctl.rst` at v6.12 (`7417433f163b`) and v7.2
  (`9b1d4cb5ed29`); `net/ipv4/tcp.c` at v6.12 (`a323a8aa41a1`), v6.15 (`318d47982057`), v6.16 (`5d61c7d972e5`), v7.2
  (`03b5d3d2f6ee`); `include/net/tcp.h` v6.12 (`cdf696125e94`); `net/ipv4/tcp_input.c` v6.12 (`8007c66e4cf2`);
  `net/ipv4/tcp_output.c` v6.12 (`81a3e778a6b6`); `include/net/sock.h` v6.12 (`5b0422aad3a0`); `net/ipv4/tcp_bbr.c`
  v7.2 (`a67fb17544c4`); commits dfa2f0483360 (`89e5498a341f`) and 572be9bf9d0d (`4ca8f7b8468f`); google/bbr v3
  README (`95330bb2ca66`).
* **Vendors:** Palo Alto Networks, PAN-OS 10.0 "Define Traffic to Decrypt" (`7bc67808f0fe`) and KB 464330
  (`ee865a61ee1f`); Zscaler, 2024-10-08 (`01160183f508`); Cisco cdFMC "How to Block QUIC Traffic" (`f01157c10fec`);
  Fortinet tips (`f884d8c3341e`, `14e04cbb568a`); SonicWall KB (`6c4c79c91bf7`); Microsoft Defender network protection
  (`b5be0b4e679c`) and Microsoft 365 connectivity principles (`6876512d5aea`); Microsoft Set-NetTCPSetting
  (`fa5dc31e10fd`); Philips DICOM gateway datasheet (`bd6c7c6fef18`); AWS HealthImaging endpoints (`ec3239e5262e`);
  Google Cloud Healthcare DICOMweb (`75e4673e4507`).
* **Healthcare:** HHS 405(d) HICP Technical Volume 2, 2022 (`66aa23164fc5`); NHS HSCN perimeter guidance
  (`cc067fe67c77`) and internet access guidance (`80b8c414d01a`), through a public mirror.
* **IETF:** RFC 9000 (`f88aae47f8b1`), 9001 (`3bbaecdf5afd`), 8446 (`47871bc8820a`), 8470 (`483c316c2b5d`), 9110
  (`21c1cdce6ab0`), 9113 (`a00ef91b64e1`), 9114 (`6b84555c88ee`), 9308 (`ebe07ab0c29b`), 9312 (`032e6c950933`), 9530
  (`544dbb7d9afc`), 7413 (`ea094553d58f`); draft-ietf-httpbis-resumable-upload-13 (`3053c6e3fbdc`);
  draft-ietf-happy-happyeyeballs-v3-04 (`722b0e1cb262`); draft-ietf-ccwg-bbr-06 (`ba4f90e93d83`). Chromium `main` at
  56787e5f: `broken_alternative_services.cc` (`3fb64b279d91`), `quic_session_pool.cc` (`9cbc7a3330c1`).
* **Uploads:** tus protocol 1.0.0 (`dfc82027d295`, the repository's `main`, commit not pinned: the API refused); AWS
  S3 multipart (`69c3cbba7a97`), limits (`387c24248a3e`), upload integrity (`120bba4c5fff`), conditional writes
  (`8333d943dbbd`), ListParts (`0487b570d09f`), CompleteMultipartUpload (`1f308a018c06`); GCS resumable uploads
  (`cc6517cae191`) and hashes (`471e3158de58`); Azure Put Block (`7eb86bf50fbf`) and Put Block List (`1bad78937574`);
  rsync 3.5.1 man page (`9160de49f8f5`); crates.io records for aws-sdk-s3, object_store, tus_async_client and reqwest.

**Not read**, so not cited as read: Yang et al., EPIQ '20 (ACM 403, no open copy); Cardwell et al., "BBR", ACM Queue
2016 (403) — its 2–25× B4 figure is not verified here; Kempf et al., Computer Communications 2024; CHEP 2018 "QUIC and
TCP-BBR in long-haul science data transfers" (403); "Beyond the Handshake: Eliminating Fallback Latency from
QUIC-to-TCP Transitions", ACM 2025 (403); Cisco Umbrella's and Check Point's QUIC articles (403, title only); Sophos'
first-party text.

## 11. The carrier for the PCS's packages

*How each option works, step by step and sourced, for learning rather than choosing: [`carriers-explained.md`](carriers-explained.md).*

*2026-10-25. Proposed, not accepted; theory only: read from sources and from the crates' code, nothing built, nothing timed. It stacks on
[`../adr/pcs-transfer.md`](../adr/pcs-transfer.md) (the ADR below), which fixed the unit (one package per series, or a
small update package), the reply (received, committed, refused: its §7) and recommended a resumable HTTPS upload (its
§3); this section compares the carriers for that package and says what the comparison changes there (§11.4). Labels as
in the ADR: **source** (read, pinned in §11.8), **estimated** (arithmetic from stated assumptions), **inference**. No
proof of concept: every doubt below is settled by reading a crate or a draft, or is a measurement on real links (§11.5)
that loopback cannot stand in for ([`../rig-limits.md`](../rig-limits.md) §3).*

**What the carrier must do.** Move one file of a few KB (an update) to ~1 GB (a long series); ~107 MB for the ADR's
CT. Carry the PACS's three replies back to the PCS on connections the PCS opens. Survive a drop, a stall, and a site
whose address changes. Reach every site over 443/TCP (§3) and some over QUIC, with as few mechanisms to build as
possible, since the owner weighs development and maintenance heavily. The PCS side is C and shell today
(DECK_WebTransport (the PCS repository, public) at `a65abe282b6d`: a parser in C, vendored
openjpeg and sqlite, no network code yet).

### 11.1 On one screen

| | option | the reply | after a drop | TCP and QUIC | the PCS builds | we build and maintain | fits |
| --- | --- | --- | --- | --- | --- | --- | --- |
| a | **IETF resumable upload**, draft-14, the "careful" mode (§11.3a), HTTP/1.1 | the final response is *received*; `GET` on the package is *committed* or *refused* | `HEAD` gives the offset, `PATCH` sends the rest: ~3 RTT plus the stall timeout | **one handler**; QUIC is a second listener (h3 0.0.8) | a script around stock curl, ~60–100 lines (*estimated*) | ~300–450 lines on hyper 1.12 (*estimated*), 3 crates | **yes: recommended** |
| b | tus 1.0 | the last `PATCH`'s 204, then the same `GET` | the same as (a) | the same as (a) | the same | the same, by hand; the crates are 0.x and months old | yes, equal to (a); a header rename apart |
| c | plain `POST`, whole package retried | the response, then the same `GET` | from byte 0 | the same as (a) | ~20 lines | (a) without `HEAD`/`PATCH`, ~100 lines fewer (*estimated*) | where a package's send time is under a tenth of the time between drops (§11.2): fiber yes, a CT on a dropping 1–2 Mbit/s link no |
| d | rsync over ssh, status files pulled back over ssh | a status file per package | `--partial-dir`: ssh handshake, then checksums of the partial | TCP only: no QUIC path | ~30 lines | sshd with a restricted key per PCS, a watcher, a status writer, ~150 lines (*estimated*) | fiber sites with 22/TCP out; not proxy-only sites, never QUIC |
| e | an upload protocol on our WebTransport server | a bidirectional stream | ours to design | QUIC, plus the WebSocket mapping for TCP: one protocol of ours on two transports | a WebTransport client in C (none known mature, *inference*) and a WebSocket one | the protocol, its fallback, on the viewer's patched crates | no |
| f | S3-compatible multipart, an event hook | none: a status object the PCS polls | `ListParts`, re-send parts ≥ 5 MiB | TCP; QUIC only if the store speaks HTTP/3 | SigV4 and multipart XML in shell, ~100–150 lines (*estimated*), or a CLI | a store to run (or s3s 0.17, an S3 subset of ours) and an event consumer | only if the PACS keeps packages in an object store anyway |
| g | anything simpler | — | — | — | — | — | none found that covers the dropping links; (c) *is* (a)'s endpoint used without resume (§11.3c) |

**Recommendation: (a), as the ADR says, made smaller.** One HTTPS endpoint on 443/TCP, HTTP/1.1 only, on hyper; the
draft's careful creation (§17.2): an empty `POST` creates the upload, `HEAD` returns the offset, `PATCH` appends,
`DELETE` cancels; the final `PATCH` answers *received* and `GET` on the package answers *committed* or *refused*. The
same endpoint takes a one-shot upload (`Upload-Complete: ?1` on the `POST`), so a fiber site's script may skip resume.
Pinned to interop version 10, since we own both ends. **HTTP/3 is not built**; when §11.5 and the ADR's M5 call for it,
it is the same handler behind a second listener on its own UDP port. (*2026-10-26:* built, following the owner's
direction of one handler with its listeners chosen by configuration at start; the cargo feature and the experimental
label are this build's choices, §12.4. *2026-12-01:* removed, §12.4. *2026-12-22:* `DELETE` and the one-shot `POST`
removed, no client sending either, §12.1.)

**The deciding reason.** In HTTP the reply and the resume are the application's, not the transport's: written once,
they work the same over TCP and QUIC (RFC 9110 defines the semantics "shared by all versions"; tus 1.0 "does not depend
on specific versions of HTTP"). So TCP-or-QUIC stops being a design and becomes a listener chosen per site, and the PCS
needs nothing beyond curl.

**What would change it.** (1) The PACS keeps packages in an object store: then (f) costs us no endpoint. (2) Every site
opens 22/TCP and QUIC is dropped for good: then (d) is the least code on both sides. (3) §11.5 shows HTTP/3 ahead by
more than 20 % on a link class a real site has, with UDP open there: build the second listener, on a crate that is
still 0.0.x today. (4) The draft breaks compatibility before it is an RFC and a third-party client must interoperate:
follow it, or switch to tus 1.0, frozen since 2016 (a header rename on both ends).

### 11.2 When retrying the whole package is enough

Drops arrive at random, on average one every M; a package takes T to send. Restarting from byte 0 costs an
expected M (e^(T/M) − 1); resuming costs T plus, per drop, the stall timeout and a reconnect (*estimated*: the
standard result for restart under Poisson failures, applied here). The ratio of the first to T, with the ADR's §5 packages and link rates:

| package, link | T | M = 5 min | M = 15 min | M = 60 min |
| --- | --- | --- | --- | --- |
| CT 500 (107 MB), 10 Mbit/s | 86 s | 1.16× | 1.05× | 1.01× |
| CT 500, 2 Mbit/s | 428 s | 2.22× | 1.28× | 1.06× |
| CT 500, 1 Mbit/s | 855 s | 5.72× | 1.67× | 1.13× |
| MR 200 (11.7 MB), 1 Mbit/s | 94 s | 1.17× | 1.05× | 1.01× |
| DX 1 (9 MB), 1 Mbit/s | 72 s | 1.13× | 1.04× | 1.01× |
| the ADR's packages, 100 Mbit/s | ≤ 9 s | ≤ 1.02× | ≤ 1.01× | 1.00× |

(*Estimated*; nobody has measured M at a site.) **Whole retry costs ≤ 5 % while T ≤ M / 10.** Fiber sites and small
packages stay under it; a large series on a slow link that drops, the very site QUIC is meant for, does not, and a
1 GB series fails it at 10 Mbit/s with M = 15 min (1.6×). Resume is ~100 lines on top of (c) (*estimated*), so the
endpoint has it and each site's script chooses.

**A drop is mostly detection.** A TCP connection whose path changes or dies does not fail at once: the PCS notices
only through a stall timeout (curl's `--speed-limit`/`--speed-time`), tens of seconds, against a reconnect of ~3 RTT
(TCP, TLS 1.3, `HEAD`) (*inference*). QUIC's migration would save the reconnect, not the detection, and only if the
client's QUIC stack migrates (not read for curl's).

### 11.3 Each option

**(a) The IETF resumable upload, draft-ietf-httpbis-resumable-upload-14.** A working-group document
(datatracker: "WG Document", IESG state "I-D Exists"; expires 2027-04-21), interop version **10**, "bumped for
breaking changes" (App. B).

* *Reply.* The final response to the completing request "comes from the target resource" (§6.1), so it carries
  *received* (202 and the status address, ADR §7); *committed* and *refused* are a `GET` on the package's resource. A
  refusal is a 4xx with `Upload-Complete: ?1`, which "resuming the upload would not resolve" (§6.1): the draft's own
  split between resend and resume matches the ADR's.
* *Resume.* The server holds the offset (§4.1); 409 carries the right one (§11). The **careful** creation (§17.2): an
  empty `POST` first, then `PATCH`es — chosen because the optimistic mode needs a 104 interim response to learn the
  upload's address, and **hyper's HTTP/1 server cannot send one** (`role.rs`: "response with 1xx status code not
  supported"), nor can a shell script read one easily. The draft allows it: 104 is sent "unless the server is not
  capable of sending interim responses" (§6.2).
* *Concurrency.* A resumed `PATCH` may meet a stale one still open from the server's side; the server "MUST take
  measures" and should end the earlier request (§10): a lock per upload, the newer request winning (*inference*:
  ~20 lines).
* *Both transports, one handler.* The handler is written against `http::Request` parts and a stream of body chunks.
  hyper 1.12.0 (2026-10-06; a release every one to two months) hands it an `Incoming` body over TCP; HTTP/2 adds
  nothing to one sequential upload, so HTTP/1.1 alone (no h2 crate). Over QUIC, h3 0.0.8 and h3-quinn 0.0.10 (both
  2025-05-06, the latest; h3-quinn needs quinn ^0.11.7, which our patched 0.11.11 meets) hand it `recv_data()` chunks;
  each front end is ~30 lines of adapter, the h3 listener ~100–150 with its accept loop (*estimated*). h3's README:
  "still very experimental … the API could change"; the lab already builds its client against our server
  (`lab/other-clients/h3/`). **The viewer's QUIC endpoint cannot carry it:** wtransport 0.7.2
  stops any request stream whose method is not CONNECT (`driver/mod.rs`, `MethodNotConnect` → `RequestRejected`),
  so HTTP/3 needs its own endpoint, or a fifth patch.
* *Lossy and high-RTT links.* On TCP, the kernel's controller (BBR by sysctl, §4) and any satellite TCP-splitting
  proxy act on it; on HTTP/3 neither the proxy (ADR §3, RFC 3135, RFC 9065) nor the kernel does, and quinn's controller
  decides. So a satellite site that splits TCP stays on TCP even if UDP is open (*inference*, §11.5 tests it).
* *The PCS builds:* with curl, `POST` (`Upload-Draft-Interop-Version: 10`, `Upload-Complete: ?0`, `Upload-Length`), read
  `Location`; on each attempt `HEAD` for `Upload-Offset`, then stream the file's tail from it (`tail -c +N` into
  `curl -X PATCH -T -`, since `curl -C` refuses: "HTTP uploads using POST or PUT cannot be resumed"); `--cert`/`--key`
  for mutual TLS; a stall timeout; then poll `GET` until committed or refused (*estimated* 60–100 lines; libcurl in C
  is the same calls). Ubuntu 24.04's curl 8.5.0 has no HTTP/3 (its Features line, read in this container); HTTP/3 at
  a site needs a curl built on ngtcp2, the one backend curl does not call experimental.
* *We build:* the five verbs, partial files with expiry, the length and package-hash checks, `Upload-Limit`, per-PCS
  limits, the status store, mutual TLS through rustls' client verifier (rustls and tokio-rustls are already in the
  server). New crates: hyper, hyper-util, http-body-util (*inference*: no router, four routes). Security surface:
  hyper's HTTP/1 parser and rustls.
* *Operations.* 443/TCP inbound on its own address: the viewer's WebSocket mapping already listens on TCP at the
  viewer's port number ([`../WIRE.md`](../WIRE.md) §The WebSocket mapping). Hospitals: 443/TCP out and a proxy bypass
  for mutual TLS (ADR §10). Monitoring: response codes, the age of the oldest uncommitted package (ADR §7). HTTP/3,
  later: one UDP port inbound, UDP out per site.

**(b) tus 1.0.** The same model: the server holds the offset, `HEAD` returns it, `PATCH` appends and gets 409 on a
mismatch (Core Protocol). It differs in names (`Tus-Resumable: 1.0.0`, `application/offset+octet-stream`), in a
successful `PATCH` that "MUST" answer 204 No Content (so *received* is the 204 of the last one and every status is a
`GET`), and in a per-chunk checksum extension the package hash makes redundant. Stable since 2016, where the draft
still moves. Rust: fileloft-axum 0.3.0 (2026-04-27), tus-protocol and tus-axum 0.1.0 (2026-07-14), salvo-tus 1.0.1
for another framework — young, and each pulls a framework; by hand it is (a)'s code with other header names. **Equal
to (a) on merits**; (a) keeps the ADR's choice and lets the final response carry the reply. §11.6 asks.

**(c) A plain `POST`, retried whole.** The reply is the response and the `GET`; no resume, so its cost follows
§11.2. It is not a separate mechanism: the draft lets a server answer a `POST` with `Upload-Complete: ?1` as a one-shot
upload (§17.1.1: "falls back to a non-resumable upload without additional cost"), so (a)'s endpoint serves (c) and
a site's script can start there and add resume later. (*2026-12-22:* no longer: the carrier as built takes the careful
creation only, §12.1, so (c) needs the one-shot `POST` restored.)

**(d) rsync over ssh, with the reply over ssh.** The ADR's §3 found no reply channel in rsync; one exists without
HTTPS if the PACS writes a status file per package into the PCS's directory and the PCS fetches it with the same ssh
key (*inference*). Resume: `--partial-dir`, at the cost of an ssh handshake and checksums of the partial (ADR §3).
Received is rsync's exit status after its whole-file checksum. QUIC: none, ever. The PACS runs sshd for every
hospital, each key restricted to one directory (rsync's `rrsync`, not read), plus a watcher that ignores rsync's
temporary names. The least code on both sides (*estimated*), and the wrong reachability: 22/TCP out is opened per
site, if at all, and a proxy-only site cannot use it (ADR §3, *inference*).
*Corrected 2026-10-28:* not ruled out: rsync for PCS → PACS was reopened on 2026-10-28 (the PCS's
tree, a trigger after it, a status file pulled back); it is open (the design state, `pacs-receive-design.md`, #168).

**(e) An upload protocol on our WebTransport server.** QUIC is the viewer's transport, so the server is there; the
upload is not: offsets, completion, the reply and limits are ours to specify. TCP needs the WebSocket mapping, as for
viewers: one protocol, two transports, both ours. The PCS would need a WebTransport client in C (draft-ietf-webtrans-
http3, not an RFC) and a WebSocket one. It inherits the viewer's four patches to three crates (`patches/`). The largest
cost here and the least reachable (§3). Rejected.

**(f) An S3-compatible object store, multipart, with an event hook.** Resume by parts (≥ 5 MiB, `ListParts`), per-part
checksums (§7). No reply: the store says "stored", never "committed"; the PACS's consumer of the store's events would
write a status object the PCS polls (*inference*). The PCS signs every request (curl's `--aws-sigv4`, not read) and
drives initiate, parts and the XML of Complete in shell, or installs a vendor CLI. We would run and patch a store, or
implement an S3 subset on s3s 0.17.0 (2026-09-24; 0.15, 0.16, 0.17 in five weeks), plus the consumer. Per-PCS
identity is an access key, not a certificate. It fits only if the PACS keeps packages in an object store for its own
reasons; then the store's endpoint replaces ours.

**(g) Simpler.** A hand-made chunked `PUT` (fixed chunks, each idempotent, then "complete") resumes without offsets
but is (f)'s multipart without a standard, and no shorter than (a)'s `HEAD` and `PATCH` (*inference*). SFTP is (d)
with less checking. DICOMweb's STOW-RS carries instances, not a package, and resumes nothing
([`design.md`](design.md) §9). Nothing simpler covers a dropping slow link.

### 11.4 What this confirms or changes in the ADR

* **Confirms** §3's recommendation: the draft's offset model on HTTPS over 443/TCP, the commitment polled by `GET`
  (§7), HTTP/3 off until link.md §8's conditions hold (§12 owner question 5), tus as the alternative, rsync without a
  reply channel of its own.
* **Changes** "HTTP/3 on the same endpoint costs no protocol work": true of the protocol, not of the code. The viewer's
  QUIC endpoint rejects non-CONNECT requests, so HTTP/3 is a second QUIC listener on h3/h3-quinn 0.0.x ("very
  experimental", no release since 2025-05-06), on its own UDP port.
* **Narrows** the subset: careful creation only, no 104 interim responses (hyper cannot send them), HTTP/1.1 only,
  interop version 10 pinned. The one-shot `POST` on the same endpoint is plain upload (c), for sites that need no
  resume (*2026-12-22:* removed, no site sending it, §12.1).
* **Adds** what the PCS builds: a curl script, not a Rust or C HTTP stack, and an HTTP/3-capable curl only where QUIC
  is enabled; and a stall timeout, since detection, not reconnection, is most of a drop's cost.
* **Adds** a bound for "resume is needed": T ≤ M / 10 (§11.2), and a fair reading of rsync: a reply over ssh is
  possible; reachability and the absent QUIC path are what rule it out (*corrected 2026-10-28:* reopened,
  §11.3d).
* The ADR's §3 and M3 cite draft -14; this file's §7 read -13. -14's change log removed integrity digests; the
  package hash in the name covers it either way (ADR §6).

### 11.5 Pre-registered: does resume or HTTP/3 pay on a real link class

Extends the ADR's M3 (the carrier on emulated links) and M5 (reachability) rather than repeating them; the same rules
apply: variants interleaved each round, each new test mutated, **seconds from the first byte to "committed" seen by
the PCS** (latency per package, not throughput), the testbed's ceiling reported first.

* **D1 — the drop rate.** At each pilot site, the PCS logs every failed transfer and stall for ≥ 2 weeks: M per
  link class. *Decides:* which rows of §11.2 are real.
* **C1 — drops.** Variants: (c) one-shot, (a) over HTTP/1.1, (a) over HTTP/3. Links: the ADR's §5 classes by `netem`.
  Drops: Poisson at M = 5, 15, 60 min, of two kinds, a 20 s black hole and an address change (the client's namespace
  moved to a new address). A GEO class with an open-source TCP-splitting proxy in the path. Packages: the CT and MR of
  ADR §5 and a 1 GB series; 20 a variant. *Mutation:* a server that always answers offset 0 must turn (a) into (c)'s
  numbers. *Decides:* the HTTP/3 listener is built only if (a) over HTTP/3 beats (a) over HTTP/1.1 by > 20 % in median
  on a class where D1 and M5 place a real site with UDP open; otherwise not, and this section's recommendation stands.

### 11.6 Questions only the owner can answer, each with a default

1. The draft, pinned to interop version 10, or tus 1.0? *Default: the draft* (the ADR's choice; the final response
   carries the reply).
2. Where the endpoint runs: its own process on its own address, or inside `series-server`? *Default: its own
   process* — it unpacks untrusted input, and the viewer's server and its patched QUIC stack stay as they are.
3. The HTTP/3 listener: *default: not built* until C1, D1 and M5 call for it. (*2026-10-26:* built after the
   owner's direction; off unless compiled with its feature and started with `--quic`, this build's choice: §12.4.
   *2026-12-01:* removed from the tree, §12.4.)
4. Will the PACS keep packages in an object store? *Default: no* (local disk, as [`../adr/disk-access.md`](../adr/disk-access.md)
   assumes), so (f) stays out.
5. The largest package a PCS may send (`Upload-Limit` max-size): *default: 8 GiB*, a placeholder until sites report
   their largest series.

### 11.7 What the PCS team builds

The sender of (a): create, then loop {`HEAD`, `PATCH` from the offset, with a stall timeout and backoff} until the final
response, then poll `GET` until committed or refused, acting on refusals as the ADR's §7 says. Stock curl with a
client certificate; libcurl if they prefer C. An HTTP/3 build of curl only at a site where QUIC is enabled. Nothing
else changes in DECK.

### 11.8 Sources

Fetched or read 2026-10-25; the first 12 hex of the fetched file's sha256. Raw copies are not committed.

* **IETF:** draft-ietf-httpbis-resumable-upload-14, 2026-10-18 (`6bfbf01573b9`, the file the ADR read): §4.1, §6.1,
  §6.2, §8.1, §10, §11, §12, §17.1, §17.1.1, §17.2, App. B; its datatracker record ("WG Document", "I-D
  Exists", expires 2027-04-21). RFC 9110 (`21c1cdce6ab0`) abstract; RFC 3135 and RFC 9065 through the ADR §3.
* **tus** 1.0.0 (`dfc82027d295`, the file §7 read): Abstract, Core Protocol (`PATCH`).
* **curl** at `master`: `docs/HTTP3.md` (`8b17925ac5c8`) §Experimental; `docs/cmdline-opts/continue-at.md`
  (`a97239d69b9f`); curl 8.5.0's `--version` in this container (Ubuntu 8.5.0-2ubuntu10.16).
* **Crates**, source read from the crates.io archives: hyper 1.12.0 (`2c3e324da4c9`) `src/proto/h1/role.rs`
  (`ee27600c6d7a`); h3 0.0.8 (`10872b55cfb0`) `README.md` (`ffd5e71698c9`) §Status; wtransport 0.7.2 (`b4273ce3157a`)
  `src/driver/mod.rs` (`8a91e8e1a449`). crates.io records (versions, dates, dependencies): hyper 1.12.0, h3 0.0.8,
  h3-quinn 0.0.10, quinn 0.11.12, axum 0.8.9, tokio-rustls 0.26.6, s3s 0.17.0, fileloft-axum 0.3.0, tus-protocol
  0.1.0, tus-axum 0.1.0, salvo-tus 1.0.1, tus_async_client 0.2.1.
* **The PCS:** DECK_WebTransport at `a65abe282b6d` (2026-10-22), `README.md` (`4fce01b625c8`) and its tree.
* **This repository:** the ADR §3, §5, §6, §7, §10–§12; this file §3, §4, §7, §8; [`../WIRE.md`](../WIRE.md) §The
  WebSocket mapping; `patches/`.

**Not read**, so not cited as read: rsync's `rrsync`; curl's `--aws-sigv4` and `--speed-time` pages; whether curl's
ngtcp2 backend migrates a connection; the tus reference server; draft-ietf-webtrans-http3's current version.

### 11.9 How the PCS learns a package's verdict

*2026-10-26, the owner's question: why poll instead of a reply? Theory only: read from sources and from
`carrier/src/upload.rs` and `carrier/pcs/send-package.sh` as built (§12), nothing built, nothing timed. Labels as in
§11. The ADR's §7 weighed three ways: the reply in the upload's own response (processing can outlast the connection,
and a drop loses it), the PACS calling the PCS (an inbound path into every hospital), and polling, built with a hybrid
proposed (the upload's response says *committed* when it is quick). This adds the three not weighed: a long-poll,
`Prefer: wait` on the completing request, and a stream (Server-Sent Events or WebSocket) on a connection the PCS
opens.*

**The answer.** Keep the poll as the contract, and do not build a push yet. Every option below still needs the
package's status resource, because a held request or a stream can drop and only a `GET` on a state that persists
recovers (*inference*). So the alternatives are not replacements; they are ways to shorten the wait for the first
answer. The one worth its code, if the measurement below asks for any, is **`Prefer: wait=20` on the completing
request**. It is a standard header that a server may ignore, and the script already reads a *committed* final
response. It falls back to the poll by itself.

**What the hospital's path allows.** HHS's HICP, Technical Volume 2 (2023), tells medium and large organizations
that "at the perimeter, inbound and outbound rules must be configured with a default-deny ruleset" (6.M.A, p. 63),
that DMZ servers "should access the internet through outbound proxy services" limited to "only allowlisted sites"
(p. 65), and that "web proxies can inspect TLS traffic" (6.M.D, p. 67). It gives no timeout figures. So the carrier
is one allowlisted destination, reached through a proxy, on the inspection bypass list, since mutual TLS cannot pass
an inspecting proxy (§12.3). Through such a proxy the PCS's connection is a `CONNECT` tunnel. The proxy sees an idle
tunnel, not an HTTP response that is slow to come, so its idle timer is what a held request must beat (*inference*).
The timers documented for common open-source proxies:

| intermediary | timer | default | its documentation |
| --- | --- | --- | --- |
| Squid (forward) | `read_timeout` | 15 min | "If no data is read again after this amount of time, the request is aborted" |
| Squid | `request_timeout` | 5 min | "How long to wait for complete HTTP request headers" |
| Squid | `client_lifetime` | 1 day | "The maximum amount of time a client (browser) is allowed to remain connected" |
| nginx `stream` (a TCP relay) | `proxy_timeout` | 10 min | "If no data is transmitted within this time, the connection is closed" |
| nginx `http` (a reverse proxy, if one is put in front of the carrier) | `proxy_read_timeout` | 60 s | "set only between two successive read operations" |
| a NAT, RFC 5382 REQ-5 | established idle | ≥ 2 h 4 min | "MUST NOT be less than 2 hours 4 minutes" |

Which Squid timer governs a `CONNECT` tunnel was not read in its source. Commercial proxies' and firewalls' defaults
were not read from vendor documentation, so none is cited. RFC 6202 (§5.5), written about long polling: "Several
experiments have shown success with timeouts as high as 120 seconds, but generally 30 seconds is a safer value." The
WHATWG's Server-Sent Events notes say that "legacy proxy servers are known to … drop HTTP connections after a short
timeout" and suggest a comment line "every 15 seconds or so". **A further limit sits in our own client:**
`send-package.sh` runs curl with `--speed-limit 1 --speed-time $STALL_SECS` (30 s). That is the stall detector §11.2
relies on, and a response the server holds silently longer than 30 s would trip it (*inference*: curl's
`--speed-time` page not read, §11.8). **So a held request is bounded at 20 s:** under the script's stall timeout, under
RFC 6202's safer value, and under every documented default above.

**Each option.** P is the poll interval (10 s), W the server's hold bound, RTT 10–150 ms (this file's link). "A
request" is one curl run. The script reuses no connection between runs, so each request costs one TCP and one full
TLS 1.3 handshake with a client certificate, about 3 RTT before the answer (*estimated*).

| | reachable through default-deny and a proxy | commit → the PCS knows (*estimated*) | the server, per pending package | after a drop or a carrier restart | the PCS with sh and curl 8.5.0 | HTTP and the draft | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **poll** `GET /packages/<name>` (built) | yes: short requests, PCS-initiated | uniform over 0–P plus 3 RTT: mean ≈ 5 s, at most ≈ 10.5 s | 1 request and handshake per P (8,640 a day for a package pending 24 h); nothing held | nothing lost: the status lives in `status/<name>` and the upload's files, and the next `GET` reads it | built (§12.5) | RFC 9110 §15.3.3: 202 should "point to (or embed) a status monitor"; the draft's §6.1 target resource | **keep: the contract** |
| reply in the upload's response only | yes | ½ RTT, if the connection lives | the connection held for the whole processing | the reply is lost with the connection; the PCS must poll anyway | yes | the draft's §6.1 allows it | not alone (ADR §7) |
| the PACS calls the PCS | **no**: HICP's default-deny inbound, at every site | ½ RTT | an outbound call per verdict, retries | the PACS must retry into the hospital | a listener at the PCS | outside both | rejected (ADR §7) |
| **`Prefer: wait=W`** on the completing `PATCH` or one-shot `POST`: answer *committed* or *refused* if the verdict lands within W, else `202 received` | yes, with W = 20 s under every timer above | ½ RTT when the verdict lands within W; else the poll's | the upload's connection held ≤ W more; a wake-up when `status/<name>` appears | a drop during the hold: the bytes are already in, `HEAD` says `?1`, the poll follows (the script does this today) | one `-H 'Prefer: wait=20'`: `send()` already ends on a `committed` or `refused` final response | RFC 7240 §4.3 describes this case ("the server … can choose to utilize an asynchronous processing model by returning … a 202"), and a server may ignore it; the draft's §8.2 lets the server "replay the final response"; the draft says nothing of `Prefer` (searched) | **the hybrid, standard and client-bounded: build first, if the measurement asks** |
| **long-poll**: `GET` with `If-None-Match` set to the last state's tag, held ≤ W, `304` at the bound | yes, with W = 20 s | ≈ ½ RTT, plus 3 RTT in each W when the request is renewed | one held connection and 1 request per W (0.05/s at W = 20, half the poll's); a wake-up | level-triggered: a lost answer is re-asked with the old tag and returned at once; a held request cut silently is ended by curl's own bound | a tag kept in a variable, two headers, `--max-time`: about 5 lines (*estimated*) | a conditional `GET` and `304` (RFC 9110 §13.1.2, §15.4.5) are standard; holding one until the state changes is our convention, not HTTP's (*inference*) | worth it only if slow commits must be seen at once |
| Server-Sent Events, per package | yes, with a comment every 15 s | ½ RTT | one held stream; a heartbeat writer | `Last-Event-ID`, or simply a new `GET` | `curl -N` and `while read`: ~15 lines | `text/event-stream`, outside the draft | a long-poll with framing: no gain |
| Server-Sent Events, one stream per PCS | yes | ½ RTT | one stream per PCS, not per package | a durable event sequence for `Last-Event-ID` across restarts: new state at the carrier | a resident process at the PCS; the script runs once per package (§12.5) | as above | no: new state at both ends |
| WebSocket | through the bypass `CONNECT` tunnel, yes (RFC 6455 §4.1) | ½ RTT | one held connection | its own: a WebSocket has no resume; a new `GET` | **no**: curl 8.5.0's Protocols line lists no `ws`/`wss` (read in this container) | leaves HTTP semantics after the upgrade | rejected |

**Why the poll is cheaper than it looks, and where it is not.** A verdict waits on the receiver's processing, not on
the link. The poll adds a mean of P/2 = 5 s to the moment the PCS deletes its copy and to the operator's view (ADR
§7). Against a CT sent in 86 s at 10 Mbit/s (§11.2) that is small. Against a 9 s package at 100 Mbit/s it is
half again the send time (*estimated*). What the PCS does with a verdict sooner is free its disk earlier. The cost
grows only for a package that stays pending: a receiver that is down for a day costs 8,640 handshakes per pending
package. A longer interval once the package has been *received* for a while would bound that with no protocol change
(*inference*). And §11.5 measures "seconds from the first byte to *committed* seen by the PCS", which today includes up
to P of poll delay, so that metric has to log the verdict's own time as well.

**What the push options would need at the carrier.** Today the carrier learns a verdict only when it is asked: it
reads `status/<name>` on each request (§12.2). Holding a request needs a wake-up when the receiver's rename lands.
That is either a filesystem watch on `status/` (a new crate) or a per-held-request check every second (a second of
delay, no crate) (*inference*). That is the structural change, and it is the owner's to approve before any code
(CLAUDE.md).

**Pre-registered: does a faster verdict pay.** The rules of §11.5 hold: variants interleaved each round, each new
test mutated, the testbed's ceiling reported first, latency per package (not throughput).

* **R1 — the receiver's time.** The seconds from `incoming/<name>` to `status/<name>`, per package class (ADR §5's CT,
  MR and DX, and a 1 GB series), from the receiver on the PACS's host, ≥ 200 packages a class. *Decides:* the share
  of verdicts that land within W = 20 s.
* **R2 — a held request through each site's real path.** From each pilot site's PCS host, through its own egress and
  proxy, a `GET` the carrier holds for H ∈ {10, 20, 30, 45, 60, 120} s, the values interleaved in each round, 20
  rounds. Record the outcome: an answer, curl's exit code (28, 52, 56), or a 504. *Mutation:* in the lab, an nginx
  `stream` relay with `proxy_timeout 30s` must fail every H ≥ 30 and pass every H ≤ 20; a carrier that never answers
  must fail every H at curl's `--max-time`. *Decides:* whether W = 20 s survives every site, and the largest that
  does.
* **R3 — delay and cost, in the lab.** Variants: the poll (P = 10 s), `Prefer: wait=20` and then the poll, and a
  long-poll with W = 20 s. The receiver stand-in of `carrier/tests/pcs.rs` delays its verdict by R1's distribution.
  Metric: the seconds from the verdict's rename to the script's exit. Separately, the carrier's CPU and open
  connections at 10, 100 and 1,000 pending packages, with the host's saturation point stated first and nothing
  claimed past it. *Mutation:* a carrier that ignores `Prefer` must reproduce the poll's numbers.
* **Decision rule, fixed now.** Build `Prefer: wait=20` on the completing request only if R2 shows 20 s survives at
  every pilot site and R1 shows at least half of the verdicts within 20 s. Build the long-poll only if, in addition,
  the owner needs slow verdicts seen in under P, or R3 shows the poll costing more than 5 % of a core at the expected
  number of pending packages. Otherwise the poll stays as built.

**Sources** (fetched or read 2026-10-26; the first 12 hex of each file's sha256; raw copies not committed):
RFC 7240 (`2cde510338ba`) §2, §4.3; RFC 6202 (`281ae32d4746`) §5.5; RFC 9110
(`21c1cdce6ab0`) §13.1.2, §15.3.3, §15.4.5; RFC 6455 (`765775326aee`) §4.1; RFC 5382 (`c67083f71f70`) REQ-5;
draft-ietf-httpbis-resumable-upload-14 (`6bfbf01573b9`, §11.8's file) §6.1, §8.2; WHATWG HTML
§9.2 Server-sent events (`8956dcbcf245`), §9.2.4, §9.2.7; HHS 405(d) HICP Technical Volume 2, 2023 edition
(`df694271f6bd`), 6.M.A pp. 63–65 and 6.M.D p. 67; Squid's configuration reference for `read_timeout`,
`request_timeout`, `client_lifetime`; nginx's `ngx_http_proxy_module` (`proxy_read_timeout`) and
`ngx_stream_proxy_module` (`proxy_timeout`); curl 8.5.0's `--version` in this container. **Not read:** Squid's
source for `CONNECT` tunnels, commercial proxies' and firewalls' timeout documentation, curl's `--speed-time` page.

### 11.10 Is a reply needed at all: a second opinion

*2026-10-26. The owner asked for "another point of view" on whether replies and retries "are necessary", or whether
"rsync and similar approaches" could be enough. Theory only: read from sources and from this repository, nothing built,
nothing timed. Labels as in §11. The owner's decisions it must keep: the PCS keeps each package until `stored` and
resends on `refused`; a second failure goes to an operator (quarantine); two checks read back from disk (design state
§3). The words are the receiver's (`stored`, `refused`, `quarantined`; ADR pacs-receiver §10.7, D3); §12.2's
`committed`, `refused retry`, `refused final` are the same three states under the carrier's names.*

**The answer.** One fact must come back from the PACS, and only one: **"this package is on my disk, checked, and I
answer for it"**, because it is what lets the PCS delete, and deleting is the only step that cannot be undone. Nothing
below the receiver can say it. A reconciliation can carry that fact instead of a per-package reply. But a reconciliation
that carries it is the same verdict read in bulk, not a simpler mechanism. Fire-and-forget gives up the fact, and what
it loses is not data, since the hospital keeps the originals (design state §3). What it loses is the automatic
recovery: the owner's resend-once and quarantine rules then become an operator's work at the PACS. So the reply is
necessary *for the owner's decisions as stated*. What is needed is small: one durable, re-askable verdict per package,
which is what §12 built. Nothing more is needed: no push, no acknowledgement of the reply, no retry protocol beyond one
resend.

**The principle, from 1984.** Saltzer, Reed and Clark's "careful file transfer" is this design, step for step. Their
end-to-end check: host B "reads the transferred file copy back from its disk storage system into its own memory,
recalculates the checksum, and sends this value back to host A … Only if the two checksums agree does the file
transfer application declare the transaction committed. If the comparison fails … a retry from the beginning might be
attempted." On delivery acknowledgements: "knowing for sure that the message was delivered to the target host is not
very important. What the application wants to know is whether or not the target host acted on the message … The
acknowledgement that is really desired is an end-to-end one, which can be originated only by the target application
– 'I did it', or 'I didn't.'" Their one way out is to have the receiver accept responsibility on delivery. They close
it for this case: "if the target application may either fail or refuse to do the requested action, and thus a negative
acknowledgement is a possible outcome, an end-to-end acknowledgement may still be a requirement." The receiver
refuses by design (steps 3–8, R), so the way out does not apply (*inference*). The owner's two read-backs from disk
(6b, 8) are worth something to the PCS only if their result reaches it.

**Each failure mode, and the guarantee it needs.** "Reply" is the per-package verdict as built. "Reconciliation" is the
alternative under test: fire-and-forget, then a periodic list from the PACS of what it holds, with the PCS deleting
what is listed and resending what is missing. "rsync" is `--remove-source-files` alone.

| failure | the guarantee it needs | who can detect it | rsync alone | reconciliation | reply (built) |
| --- | --- | --- | --- | --- | --- |
| a drop mid-transfer | the sender learns the copy is incomplete and tries again | the sender's transport | yes: a non-zero exit, the source kept | the same transport | the same: `HEAD` and resume, or a whole resend (§11.2) |
| silent corruption in transit | an end-to-end hash over the bytes as received | the receiver (step 3); TLS's record integrity covers the wire itself | yes: rsync's "whole-file checksum that is generated as the file is transferred" | yes, once the receiver has checked | yes: `refused`, one resend |
| corruption on a disk, either side, or a bad resume splice | a hash over the bytes **as read back** | only the receiver (3, 6b, 8) | **no**: the checksum is computed on the stream, not read back; `--fsync` flushes but does not re-read | yes, if the list holds only packages past step 8 | yes |
| PACS disk full | the PCS keeps its copy and tries later, without an operator | the receiver, at staging | no if the disk fills at staging (an unpack needs room beyond the package), after rsync has deleted the source | partly: "missing" looks the same as "not yet processed" | yes: `refused`, resource limitation, with backoff (ADR §7) |
| a receiver bug (a check fails that should pass, or a write is wrong) | no deletion, no endless resends, an operator alerted | the receiver's checks; a bug that also fools them only the verify tool's scrub (design state §3) | no: the source is gone; the package sits in `incoming/refused/` until someone looks | a loop: the package stays missing, so it is resent forever unless the list also says "quarantined" | `quarantined`, and the PCS stops |
| a duplicate | storing twice does no harm | the receiver | n/a | must be idempotent | the receiver is idempotent (pacs-receiver §3), so at-least-once is safe |
| a PCS crash | the PCS's own state survives, and it can ask again | the PCS | rsync reruns; a file deleted before the crash is gone | the next list | the next `GET` reads the persisted verdict |
| a lost reply | the answer can be asked for again: a state, not an event | the PCS, by a timeout | n/a | the next list | the next `GET`, provided the verdict outlives the PCS's wait (pacs-receiver §10.5) |

(*Inference*, from the sources below and §3 of the receiver's ADR.) Three rows need something only the receiver knows:
corruption at rest, a full disk at staging, and a receiver bug. Those are the rows where rsync alone deletes too early.
Two rows need idempotence and nothing else (a duplicate, a crash), and the receiver already has it. The drop and the
transit corruption are the transport's job.

**What DICOM concluded.** The Storage service alone "does not specify that the SCP explicitly take responsibility for
the safekeeping of data … there is no commitment that the SCP will do more than accept the transmitted SOP Instances"
(PS3.4 J.1.1). So DICOM added a second exchange whose subject is this responsibility, kept "for an implementation
specific period of time". Its first response says only that the provider "has successfully received the request"
(J.3.2.1.3). The verdict comes asynchronously, and what the user does next — "re-send the failed SOP Instances" — is
"beyond the scope of this Standard" (J.3.3.1.3). It is the received / stored split of ADR §7, which reads Annex J in
full. Two features matter here (*inference*). The commitment covers a *set* of instances under one Transaction UID,
so DICOM's unit is a batch, which is what a package is. And a provider may answer it by looking up what it holds:

* **Orthanc's core SCP** "simply checks for the presence of the requested DICOM instances in the Orthanc database, and
  makes sure that their SOP class UIDs do match", and its book frames the purpose as deletion: "'A' could decide to
  remove the images from its local database. If 'B' answers that there was an error, 'A' could decide to send the images
  again." That is a reconciliation answered per request.
* **Orthanc's transfers plugin** (peer to peer over HTTPS) "implements storage commitment, i.e. the peer that initiates
  the transfer is informed whether *all* the DICOM instances have been properly received … individually validated using
  their MD5 checksum … partial transfers are prevented". Its `MaxHttpRetries` defaults to 0, and a commit phase has its
  own timeout (`PeerCommitTimeout`, 600 s). So the reply is per transfer, and retrying is left to the job (*inference*).
* **dcm4chee-arc** names the purpose "a formal release of storage responsibility to the system storing the objects". It
  can "trigger storage commitment of objects once they have been exported", and a failed commitment task is rescheduled
  by an operator in its queue view. The wiki pages read say nothing of automatic retry.
* **A cloud DICOM gateway** (Google's open-source `healthcare-dicom-dicomweb-adapter`) keeps a temporary copy and
  deletes it "after a successful upload"; "error codes >= 500 will be retried", with zero persistent retries by default.
  Its storage commitment is implemented as "Storage commitment service to QIDO-RS": a query of what the store holds.

So the field confirms both sides. A sender deletes only on an end-to-end "I hold it", which is a reply. But the reply is
often produced by a lookup of state, which is what a reconciliation does. And automatic resend is the exception: these
systems retry the transport and leave the rest to an operator. SMTP takes the other path, Saltzer's way out: a "250 OK"
to DATA means the receiver "is accepting responsibility … It MUST NOT lose the message for frivolous reasons, such as
because the host later crashes" (RFC 5321 §6.1). That works because a mail relay does not refuse after accepting, and
this receiver does.

**Arguing for the simpler side, fairly.** Fire-and-forget plus the PACS's own alerting loses less than it seems.
rsync checks the transfer end to end on the stream. The receiver keeps every refused package in `incoming/refused/` or
`incoming/quarantine/`, not deleting it. The hospital keeps the originals. So a package that fails after the PCS
deleted it is not lost: an operator re-exports it from the hospital. What is lost (*inference*): (1) the automatic
resend, so every refusal becomes a ticket; (2) any view of a stuck package at the PCS (the ADR's "age of the oldest
uncommitted package") — the PCS shows an empty queue while the PACS holds a backlog; (3) the read-backs' value to
the sender; (4) the cover the originals give, which lasts only as long as the hospital keeps them. That retention
period is not known here and is the owner's to state. If refusals turn out rare, and an operator at the PACS is the
plan anyway, this trade is defensible. It contradicts the owner's decisions as stated, though, so it is recorded, not
recommended.

**Reconciliation instead of per-package replies.** With rsync `--remove-source-files` the PCS's copy is gone before any
list arrives. So for a reconciliation to keep "keep until stored", rsync must run *without* that option, and deletion
moves to the list. The list must then hold:

1. only names past step 8, with their hash, because the package's name carries it, so a list entry is a verdict on
   exactly those bytes;
2. `refused` and `quarantined` as well as `stored` — without them "missing" covers "slow", "refused" and "a bug", and
   the PCS's only choice is to resend forever or to resend after a timeout and then stop, which turns the owner's
   rule into a guess about the receiver's time (§11.9's R1 measures it);
3. a lifetime that covers the PCS's wait (pacs-receiver §10.5).

That is the status store read in bulk: the same three states, the same writer, the same durability. It is not a
simpler mechanism; it is a cheaper way to read the same one. It is worth having for one reason: §11.9 counts 8,640
handshakes a day per pending package while the receiver is down, and one list per site per interval replaces them
(*estimated*). It needs one more route on the carrier (*inference*), and the per-package `GET` stays as the
contract, as §11.9 concluded for push. rsync as the carrier is ruled out by §11.3d on reachability, not by this
section. *Corrected 2026-10-28:* rsync is open again (§11.3d).

**At-least-once with idempotent storing** is what the built design already is. The PCS sends until it has a verdict;
the receiver runs a repeat as a no-op and answers `stored` (pacs-receiver §3, Idempotent). The reply is what stops the
"at least": without it, at-least-once means sending for ever or sending once and hoping (*inference*).

**Which guarantees need what.**

| guarantee | needs a reply | a reconciliation can give it | the transport gives it |
| --- | --- | --- | --- |
| the copy arrived whole | no | — | yes (offset, exit status, rsync's checksum) |
| the PCS may delete: on disk, read back, checked | **yes, an end-to-end positive** | yes, if it lists only past step 8, by hash | no |
| resend on a fault a resend can fix | a negative with its class | only with `refused` in the list; otherwise a timeout | no |
| stop and alert on the same content failing twice | a terminal state | only with `quarantined` in the list | no |
| a duplicate is harmless | no | — | no: the receiver's idempotence |
| a crash or a lost answer is recovered | a verdict that persists and can be asked again | yes, by construction | no |

**The minimum mechanism that keeps the owner's decisions.** Each item is already built or decided; nothing is added.

1. **One verdict per package**, `stored`, `refused <why>` or `quarantined <why>`. The receiver writes it durably
   after step 8 and never before (step 11). It names the package by its hash.
2. **Read on connections the PCS opens**, as state rather than an event, so a crash or a lost answer is recovered by
   asking again (§11.9's poll). It is kept at least as long as the PCS waits (pacs-receiver §10.5's lifetime).
3. **At-least-once from the PCS, idempotent at the receiver.** The PCS resends on a drop (the transport) and once on
   `refused` (the same name). On `quarantined` it stops and alerts. It deletes only on `stored`.
4. **Nothing else.** No push (§11.9), no acknowledgement of the reply, no ordering protocol beyond the receiver's
   "next revision only". Resume is per site (§11.2). A per-site list is optional, as a cheaper read of item 1, not a
   second source of truth.

One doubt this leaves, for the owner and not a change: an automatic resend of the *same bytes* fixes only a fault in
transit or in a stored copy. TLS already protects the wire, so the one resend mostly covers disk faults and resume
bugs (*inference*). It costs one branch in the script. Its real worth is that the *second* failure is then known to be
content, which is what makes quarantine a safe call.

**Sources** (fetched or read 2026-10-26; the first 12 hex of each file's sha256; raw copies not committed): Saltzer,
Reed, Clark, "End-to-End Arguments in System Design", ACM TOCS 2(4), 1984, pp. 277–288 (MIT copy, `3204a1a562d9`),
§"careful file transfer" and §"Delivery guarantees"; DICOM PS3.4 2026d Annex J: J.1 (`41c056d20052`), J.3.2
(`65ef51ed1196`) J.3.2.1.3, J.3.3 (`ba77f31b83be`) J.3.3.1.3; RFC 5321 (`7d560eddff1b`) §6.1; rsync(1) from
rsync.samba.org (`9160de49f8f5`), `--remove-source-files`, `--checksum` (the after-transfer verification note),
`--fsync`; the Orthanc Book's sources at its Mercurial tip: `users/storage-commitment.rst` (`79cda816ba4c`) and
`plugins/transfers.rst` (`5496fd2d83f4`); dcm4chee-arc-light wiki, *Storage Commitment* and *Export Triggered Storage
Commitment* (read as rendered pages, not hashed); GoogleCloudPlatform/healthcare-dicom-dicomweb-adapter `README.md`
(`740d8a9ed760`) and its wiki page *C-STORE Backup and Retries* (rendered, not hashed). This repository: the ADR
pcs-transfer §7; pacs-receiver §3, §10.5, §10.7; the design state §2–§3; this file §11.2, §11.3d, §11.9, §12.2, §12.5.
**Not read:** dcm4chee-arc's source for how its SCP decides a commitment, and its *Storage Verification* page; Orthanc's
transfers plugin source for what a commit checks beyond MD5; the adapter's behaviour after its last retry (its page does
not say); how long hospitals keep the originals.

## 12. The carrier, built

*2026-10-26. §11's recommendation, built, with the owner's direction (2026-10-25/26): one application handler, its
listeners chosen by configuration at start, preferred over two programs. This build's own choices, not the owner's:
TCP always, and QUIC as an optional second listener behind a cargo feature, labelled experimental (§12.8 question 8). The code is [`../../carrier/`](../../carrier/README.md) (crate `carrier`, its own process, as
§11.6 question 2 defaults); the PCS's side is `carrier/pcs/send-package.sh`. **Tested on loopback only: nothing timed,
no link emulated**; §11.5's D1 and C1 remain what decides anything about a real link. The receiver it hands packages
to is the design-state record's §3 (`docs/ingest/pacs-receive-design.md` on `claude/pacs-design-state`, e699ed3); its
implementation did not exist when this was built, so §12.2 defines the interface between them.*

### 12.1 The protocol, as built

draft-ietf-httpbis-resumable-upload-14 (the file §11.8 pins), interop version 10:

| request | answers |
| --- | --- |
| `POST /packages/<name>`, `Upload-Complete: ?0`, `Upload-Length`, no content: the careful creation (§17.2) | `201`, `Location: /uploads/<name>/<token>`, `Upload-Limit: max-size=…` |
| any other `POST /packages/<name>`: `Upload-Complete: ?1` or none, no `Upload-Length`, or content | `400`, nothing stored |
| `HEAD /uploads/<name>/<token>` (§7) | `204`, `Upload-Offset`, `Upload-Complete`, `Upload-Length`, `Upload-Limit`, `Cache-Control: no-store` |
| `PATCH /uploads/<name>/<token>`, `application/partial-upload`, `Upload-Offset`, `Upload-Complete` (§8) | `204` with `?0`; `202 received` with `?1`; `409` with the right `Upload-Offset` and the mismatching-upload-offset problem (§14.1); `400` inconsistent-upload-length, the upload deactivated (§8.2) |
| `GET /packages/<name>`: the poll | `200` and one line: `uploading <offset>`, `received`, `committed`, `refused retry <reason>` or `refused final <reason>`; `404` for a package this site does not hold |

Every answer about the package rather than its upload carries `Upload-Complete: ?1` (§4.2.1) and that same line as
its body, so the PCS reads one format everywhere. The choices the draft leaves to a server:

* **No 104 interim response, ever.** hyper's HTTP/1 server cannot send one (§11.3a), and the draft excuses a server
  "not capable of sending interim responses" (§6.2); the careful creation needs none.
* **Only the careful creation.** The one-shot upload (§17.1.1, the package in the `POST` with `Upload-Complete: ?1`
  or none) was built and removed 2026-12-22: no client sent it (`send-package.sh` never did), and it was the one
  request whose length the carrier did not know before its content. It is a `400` now, as is a creation with content.
* **The interop version is required** on every request that carries `Upload-Complete`; another or none is a `400`,
  never a guess (App. B).
* **`Upload-Length` is required on the creation**: the PCS always knows its package's size, and `max-size` (default
  8 GiB, §11.6 question 5) is checked against it before a byte is stored.
* **The address carries a random 128-bit token** (§20.1: "hard to guess"), so a resend after a refusal gets a new
  address and the old one answers `404` (§4: reuse of a URI "SHOULD be avoided").
* **Concurrency, the draft's recommended approach (§10):** a newer `HEAD`, `PATCH` or creation on a
  revision ends the request still open on it at once, so a PCS resuming after a stall never waits for the carrier to
  notice the dead connection. A request whose content sends nothing for `--stall-secs` (default 60) is ended as well.
* **The offset is the partial file's length on disk**, so a restarted carrier keeps every upload. Completion fsyncs
  the file, renames `incoming/<name>.partial` to `incoming/<name>` and fsyncs the directory, then answers `received`.
* **Nothing expires, and nothing cancels.** `Upload-Limit` says `max-size` only; an abandoned `.partial` stays until
  an operator's `rm incoming/<name>.partial` or a later creation of the same revision removes it (§12.8 question 2).
  The draft's `DELETE` (§9) was built and removed 2026-12-22, since no client sent it (`send-package.sh` never did);
  a `DELETE` now gets the `405` of any other method the carrier does not take.

### 12.2 The hand-off to the receiver

Defined once, in `carrier/src/handoff.rs` (`Root`, `PackageName`, `Verdict`), which the receiver links. One root,
on the receiver's filesystem (its staging renames need it, design-state §3), and one writer per file:

| path | written by | holds |
| --- | --- | --- |
| `incoming/<name>.partial` | the carrier | an upload in progress |
| `incoming/<name>` | the carrier, by rename | a complete package: the receiver's step 1 |
| `status/<name>` | the receiver, through `Root::write_verdict` (temporary file, fsync, rename, directory fsync) | one line: `committed`, `refused retry <reason>` or `refused final <reason>` |
| `uploads/<unit>/owner` | the carrier | the site that first sent the unit |
| `uploads/<unit>/<revision>` | the carrier | `<hash> <site> <token> <length>`: which package holds the revision, and its upload |

`<name>` is `<unit>.<revision>.<xxh3-64>.tar` (ADR §4), parsed only in its canonical spelling (`PackageName::parse`:
a coded UID of `0-9 A-Z _ a-z ~`, a decimal revision without leading zeros, 16 lowercase hex). The receiver's side:

1. It takes only names `PackageName::parse` accepts; a `.partial` or a dotfile is never its input.
2. It writes the verdict **before** it moves the package out of `incoming/` (deleting it once committed, step 12;
   moving it aside once refused). The carrier reads the verdict, then the partial, then the package, then the verdict
   again, so between the two writes it answers `received`, never "unknown".
3. It picks the class: `retry` for what a resend can fix (a hash mismatch, a first content failure), `final` for what
   goes to an operator (the same content failing again, a conflict, a missing revision; design-state §3 R, ADR §7).
4. It writes no verdict for a package that is not in `incoming/`.

**Replies.** *received* is the carrier's (the bytes are in, fsynced, renamed); *committed* and *refused* are the
receiver's, read back by the poll. A new upload of a revision meets what the carrier holds; ADR §4's table, as
built:

| arrives `(u, n, h)` | the carrier holds for `(u, n)` | answer |
| --- | --- | --- |
| any | the unit owned by another site | `403 refused final not-authorised` |
| any | nothing | the upload starts |
| `h` | `h` received | `200 received`; nothing written |
| `h` | `h` committed | `200 committed`; nothing written |
| `h` | `h` refused retry | the verdict cleared; a new upload at a new address (the PCS's one resend) |
| `h` | `h` refused final | `409 refused final <reason>`, until an operator removes `status/<name>` |
| any | an incomplete upload | replaced: a creation starts at offset 0 |
| `h′` | `h` received or committed | `409 refused final conflict with <name>` |
| `h′` | `h` refused | the rebuilt package: the old verdict cleared, the upload starts |

ADR §4's last row, "revision n+1 missing", needs the committed revisions, which only the receiver knows: it is the
receiver's `refused final`.

### 12.3 Mutual TLS and sites

TLS 1.3 only, on both listeners. Each PCS's certificate is **pinned by its SHA-256** in the allow list, one
`<site> <sha256-hex>` per line (`#` comments). A handshake without an enrolled certificate fails before any request is
read, and the listener takes the site from the certificate, never from the request. No chain and no expiry are
checked: the pin is the trust, revoking a PCS is deleting its line, renewing is adding the new line before removing
the old, and a self-signed certificate made at the PCS will do (§12.8 question 3 weighs a PACS-run CA). A unit belongs
to the first site that sends it; another site gets `404` on its uploads and polls, `403` on a new upload. The list is
read at start. A hospital proxy that inspects TLS cannot present the PCS's certificate, so the endpoint must be on its
bypass list (ADR §10).

### 12.4 The listeners

One handler, `Carrier::handle`, written against `http::request::Parts` and a stream of content chunks; each listener
is an adapter of a few dozen lines.

* **TCP, the one listener:** HTTP/1.1 on hyper 1.12.0 over tokio-rustls, `--tcp` (default `[::]:443`).
* **QUIC, removed 2026-12-01** (the owner's yes to R5 of `simplify-fable.md` §6.2, on `claude/simplify-audit-1130`;
  TCP is the link). Its last commit is `014822c5e` (`014822c5e:carrier/src/quic.rs`); a resume restores it from
  there. As it was: built with `--features quic`, started with `--quic <udp address>`: HTTP/3 on h3 0.0.8 and
  h3-quinn 0.0.10 over the workspace's quinn 0.11.11 (patched, `patches/`), the same TLS configuration with ALPN `h3`,
  so the same pins hold. It is labelled experimental, and logs so at start, because h3's README says "still very
  experimental … the API could change" and no h3 release has followed 2025-05-06; the one HTTP/3 client it has met is
  h3's own, in `014822c5e:carrier/tests/quic.rs`, on loopback; and no PCS can use it with stock curl, which has no HTTP/3 in
  8.5.0 (§11.3a). Nothing says it is worth building: §11.5's C1 decides that, and §11.6 question 3's default (not
  built) now reads "built, off by default".

The viewer's server and its patched QUIC endpoint are untouched.

### 12.5 The PCS's side

`carrier/pcs/send-package.sh PACKAGE`: POSIX `sh` (run under dash) and stock curl (tested with 8.5.0). One run per
package; the PCS's scheduler starts it, or our sender does: `carrier/sender` builds the package from the exam tree,
checks the kept file against its name, and runs this script, embedded in it, unchanged
([`../adr/pcs-transfer.md`](../adr/pcs-transfer.md) §15).

| variable | is | default |
| --- | --- | --- |
| `CARRIER` | the endpoint, `https://host:port` | required |
| `CERT`, `KEY` | this PCS's certificate and key (PEM) | required |
| `CACERT` | the carrier's certificate or its CA | required |
| `STALL_SECS` | curl's `--speed-limit 1 --speed-time` and `--connect-timeout`: the stall timeout | 30 |
| `ATTEMPTS` | requests without progress before giving up; reset whenever the offset advances | 20 |
| `BACKOFF_SECS` | the first wait between attempts, doubled to at most 60 s | 1 |
| `POLL_SECS`, `WAIT_SECS` | the poll interval, and how long to wait for a verdict | 10, 86400 |
| `STATE` | where the upload's address is kept between runs | `PACKAGE.upload` |

It creates the upload (careful creation), then loops: `HEAD` for the offset, `tail -c +N` of the package into
`curl -X PATCH -T -` (curl's `-C` refuses HTTP uploads, §11.3a); a drop or a stall makes curl fail and the next round
starts at `HEAD`. After `received` it polls `GET` until `committed` (exit 0: the PCS may delete the package) or a
refusal; on `refused retry` it sends the package once more, and a second refusal, or any `refused final`, is exit 3
for an operator. 4 is giving up, 2 a usage error. It does not rebuild a refused package (ADR §7's rebuild is the
packer's: the script resends the same bytes) and deletes nothing.

### 12.6 Metadata compression

The owner's 2026-10-26 direction was configurable per site at the sender, the receiver telling the two forms by the
zstd magic number. *2026-12-22:* the sender's `plain` setting is removed, no link having been found where it gains
(ADR §15.9); the sender writes one zstd frame always. **The carrier never opens a package**, so nothing in it depends
on the form: the check — a zstd frame begins with the bytes `28 B5 2F FD` (RFC 8878 §3.1.1) — is the receiver's when
it opens the metadata member (design-state §3 step 4).

### 12.7 Tests, each mutated

`cargo test -p carrier` (and `--features quic` for the last row, removed with the listener 2026-12-01, §12.4); in
`scripts/gate.sh`. Each claim was broken on
purpose and its test failed; the code was then restored.

| test | claim | the mutation it catches |
| --- | --- | --- |
| `upload::a_dropped_upload_resumes_from_the_offset` | a `PATCH` cut mid-content keeps what arrived; `HEAD` says it; the rest completes the package byte for byte | `HEAD` always answers offset 0 (§11.5's own); an interrupted append truncated back |
| `upload::a_wrong_offset_is_told_the_right_one` | `409` and the right offset | the offset not checked |
| `upload::a_newer_request_ends_an_open_one` | a `HEAD` gets through while a stalled `PATCH` is still open | the stalled request not woken |
| `upload::a_duplicate_upload_is_idempotent` | the same package again answers `received`, then `committed`, and writes nothing | duplicates not detected |
| `upload::another_hash_for_a_committed_revision_conflicts` | `refused final conflict` | the conflict let through |
| `upload::only_an_enrolled_certificate_of_the_owning_site_gets_in` | a stranger's certificate and none are refused; site B cannot see, resume or take site A's package | the upload's site not compared |
| `tls::tests::the_verifier_refuses_a_stranger` | the handshake's own check | the verifier accepting any certificate (the integration test above still passes then, since the listener also drops a certificate that maps to no site: two locks, this test is the first's) |
| `upload::a_refused_package_is_resent_unless_final` | after `refused retry` a new upload at a new address, the old one dead; after `refused final`, `409` | a refusal never resent; a final one resent |
| `upload::a_new_units_revisions_sent_at_once_all_start` | 512 first uploads of 16 new units at once, all `202`: a unit's owner is never read half-written | the owner file created, then written (a race: caught in 5 of 6 runs; the fix passed 15 of 15) |
| `upload::only_the_careful_creation_is_taken` | a `POST` with `Upload-Complete: ?1` or none, even empty, or `?0` with content, is `400` and stores nothing | the one-shot `POST` accepted; a creation's content not refused |
| `upload::lengths_are_held_to` | content past `Upload-Length` deactivates the upload; creation past `max-size` is `413` | the declared length not enforced |
| `pcs::the_script_resumes_after_a_drop` | the script, through a proxy that cuts the connection after 600 kB of a 2 MB package, resumes past 0 and the receiver gets the exact bytes | the carrier's offset 0; the truncation; the script resuming from 0 |
| `pcs::the_script_resumes_after_a_stall` | a link that goes silent both ways: curl's own stall timeout ends the request (`curl: (28)`), the resume ends the carrier's still-open one | no `--speed-time`; no supersede |
| `pcs::the_script_resends_once_on_a_refusal` | `refused retry` then `committed` is exit 0 after two arrivals; two refusals are exit 3 and no third send | the script never resending; resending without end; the carrier refusing every resend |
| `pcs::the_script_sends_a_committed_package_once` | a second run answers `committed` with nothing uploaded | duplicates not detected |
| `quic::http3_carries_the_same_upload` (removed 2026-12-01, §12.4) | over HTTP/3: strangers refused, careful creation, a connection closed mid-`PATCH`, the offset on a new connection, completion, the poll | `HEAD` always answers offset 0 |

The stand-in receiver in `carrier/tests/pcs.rs` follows §12.2's contract and refuses as final any package not
byte-equal to what was sent, so a wrong splice cannot pass as `committed`.

### 12.8 Questions, each with a default

1. A unit belongs to the first site that sends it? *Default: yes*, ADR §10's binding at the unit level.
2. Abandoned uploads: *default: kept until an operator removes them*; else a `max-age` in `Upload-Limit` and a sweep.
3. Pinned certificates, or a PACS-run CA with short-lived certificates (ADR §10)? *Default: pins*, no CA to run;
   short lifetimes would need the CA and a chain check (`WebPkiClientVerifier`).
4. Per-PCS limits on concurrent uploads (ADR §10): *default: none* beyond one request per revision at a time.
5. `status/` keeps one line per package for good: *default: yes*, it is what answers a late duplicate; prune after a
   retention period if it grows.
6. The allow list re-read without a restart: *default: no.*
7. The script always creates carefully (one request more than a one-shot): *default: yes*, a fiber site may switch
   to the one-shot `POST` with `Upload-Complete: ?1` and no resume (§11.2). *2026-12-22:* no site did, and the
   carrier now refuses the one-shot `POST` (§12.1); a site that wants it needs it restored first.
8. The QUIC listener: *default: compiled only with `--features quic`, not started without `--quic`*, until C1.
   *2026-12-01:* removed (§12.4); C1 would restore it from `014822c5e`.

## 13. Which QUIC carries the upload

*2026-12-01:* (a), as built, is removed from the tree (§12.4); where this section reads `carrier/src/quic.rs` or
`--features quic`, read them at `014822c5e`.

*2026-10-26. Theory only: read from sources and from the libraries' code, nothing built, nothing timed. The owner's
question: when a site's build includes QUIC, which implementation should carry the PCS→PACS upload, given that h3 0.0.8
and h3-quinn 0.0.10 (§12.4) are "still very experimental" and unreleased since 2025-05-06. Two framings from the
owner: QUIC is chosen at build time and per deployment, and **WebTransport has no place here** (no browser): the
question is HTTP/3 against raw QUIC, and which stack. Labels as in §11: **source** (pinned in §13.7), **estimated**
(D: arithmetic from stated inputs), **inference**. The native survey ([`../native/quic.md`](../native/quic.md),
[`../native/quic-compared.md`](../native/quic-compared.md)) read 14 stacks for a client that *receives*; only
quic.md §4 covers an upload, and its facts are reused here at their point of use.*

### 13.1 What the receiver can choose, and what it cannot

* **The controller is the sender's, and the PCS sends.** RFC 9002 §7: "This document specifies a sender-side
  congestion controller … A sender can unilaterally choose a different algorithm". Our server chooses nothing about
  how fast the PCS's stack sends into loss; the PCS's stack does.
* **Flow control is the receiver's, and the server receives.** RFC 9000 §4: "A QUIC receiver controls the maximum
  amount of data the sender can send on a stream as well as across all streams". Our server chooses the stream and
  connection windows, its ACK policy (unless the sender asks otherwise with ACK_FREQUENCY), its receive path (GRO,
  batched reads) and the mutual-TLS check.
* **So stock curl fixes the controller.** curl's ngtcp2 backend calls `ngtcp2_settings_default` and sets windows, a
  handshake timeout and PMTUD, never `cc_algo` (`lib/vquic/cf-ngtcp2-cmn.c` at curl `1e57baa`, lines 230–262), and
  ngtcp2's default is CUBIC (`lib/ngtcp2_settings.c:46` at v1.25.0). curl's option pages list `--http3`,
  `--http3-only` and `--proxy-http3`, none for a controller (*inference*: no option, from the listing). Over TCP the
  PCS's kernel controller applies to the same curl, BBR by one sysctl (§4). **With stock curl, HTTP/3 gives a site
  less control of the controller than TCP does** (*inference*), and §5's one lever QUIC adds on this link, "a
  controller of our own choosing", exists only with a sender we choose.
* **curl does not ask our server to acknowledge less.** ngtcp2 has no ACK_FREQUENCY
  ([`../native/quic-compared.md`](../native/quic-compared.md) §4.1), so a curl upload makes quinn acknowledge every
  second packet, the receiver's ACK cost that Zhang et al. measured (§2). A quinn sender can ask for fewer (same
  table: quinn sends `0xFF04DE1B` when `AckFrequencyConfig` is set, and quinn obeys it).
* **HTTP/3 or raw QUIC is a question of mapping, not transport.** RFC 9308 §4: "Mapping of application data to
  streams is application specific and described for HTTP/3 in [QUIC-HTTP]"; §8: "Applications using QUIC are required
  to register an ALPN token". Raw QUIC means an ALPN and a stream mapping of ours; the upload's semantics (create,
  offset, append, status) stay what §12.1 defines.
* **The listener as built leaves quinn's receive window at its default.** `014822c5e:carrier/src/quic.rs` builds
  `quinn::ServerConfig::with_crypto` with no `TransportConfig`, so the stream window is quinn's 1.25 MB
  ([`../native/quic-compared.md`](../native/quic-compared.md) §6): an upload is capped at 200 Mbit/s at 50 ms,
  100 at 100 ms and 67 at 150 ms (D: 1.25 × 10⁶ × 8 ÷ RTT), where §4's TCP receiver on kernel ≥ 6.16 reaches ~895
  at 150 ms. One setting (`stream_receive_window`) removes it on any of the stacks below; it is a finding about the
  build, not about h3.
* **What h3 adds on top of quinn.** `cargo tree -p carrier -e normal`: 67 crates without the feature, 96 with it;
  16 of the 29 are quinn's (quinn, quinn-proto, quinn-udp and their dependencies), 13 come only through h3 and
  h3-quinn (those two, `futures` and its 7 sub-crates, `fastrand`, `memchr`, `tokio-util`). h3's `master` carries
  27 commits since 0.0.8, two of them on our path: "apply backpressure before reading more frames" (#344, "This bounds
  FrameStream buffering to the current transport chunk under a slow consumer") and "flush data buffered by send_data
  … before finish" (#360: "h3-quinn's `poll_finish` sent FIN without flushing that buffer, so the peer saw a truncated
  frame"). *Inference:* in 0.0.8 a slow disk can let h3 read ahead of the carrier and release QUIC credit early, and a
  reply's last frame can reach the client cut; the loopback test (§12.7) met neither, and no curl client has run
  against it.

### 13.2 On one screen

Each cell's source is in §13.3 or the line above; **unknown** means searched and not found.

| | candidate | maturity · cadence | security record | licence | the PCS installs | resume and reply written once | receive windows · ACKs (ours) | the sender's controller | receive CPU per byte | in our carrier | a QUIC build adds | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a | **h3 0.0.8 + h3-quinn 0.0.10**, as built | "still very experimental"; last release 2025-05-06, fixes on `master` unreleased | no RustSec entry for h3 or h3-quinn; quinn-proto below | MIT | a curl built on ngtcp2 + nghttp3 | **yes**: the same `Carrier::handle` | quinn's, settable; ACKs every 2 | **CUBIC, fixed by curl** | quinn: GRO, `recvmmsg` on Linux; not published | built: ~90 lines (`quic.rs`) | 29 crates (16 quinn, 13 h3) | works; keep only behind the feature, never the default |
| b1 | **raw QUIC on quinn, our framing, QUIC only** | quinn 0.11.12 (2026-09-14), quinn-proto monthly (0.11.19, 2026-09-30) | quinn-proto: 8 RustSec advisories dated 2026, all patched at ≤ 0.11.18, our pin | MIT OR Apache-2.0 | **our client** (a binary we ship) at QUIC sites; curl elsewhere | yes, if the framing maps one to one onto §12.1's requests (*inference*) | quinn's; our client can send ACK_FREQUENCY | **ours**: quinn's public `Controller` (CUBIC, NewReno, BBR "experimental", or the server's `bbr-bound`) | as (a) | a framing and a client: a proposal (§13.5) | 16 crates, all already in the workspace | **recommended** if QUIC is built for its controller (§13.5) |
| b2 | the same framing **also on TCP**, curl dropped | as b1, plus TLS over TCP of ours | as b1 | as b1 | our client at **every** site | yes, one framing | — | TCP: the PCS's kernel, as now | TCP: as now | replaces hyper and the script | — | no: costs every site its stock tool and buys nothing on TCP |
| c | **quiche 0.30.0 + its h3 module** (tokio-quiche 0.20.1) | releases every 1–2 months; behind Cloudflare's edge | 5 CVEs, one 2026 use-after-free in the C API ([`../native/quic.md`](../native/quic.md) §2) | BSD-2-Clause | a curl built on ngtcp2 (curl calls its own quiche backend "EXPERIMENTAL") | yes, through an adapter like (a)'s (*inference*) | settable, auto-tuned to 16/24 MiB; **ACKs every packet**, no timer | CUBIC, fixed by curl | GRO in tokio-quiche, Linux; not published | a second QUIC stack, BoringSSL built by cmake, mutual TLS rewritten off rustls | quiche, tokio-quiche (28 direct dependencies), BoringSSL | no: replaces one young layer with a second stack and a second TLS |
| d1 | **ngtcp2 1.25.0 + nghttp3 1.18.0**, by FFI | monthly to 2026-07-26, `main` active (2026-10-26); curl's one non-experimental backend | 2 CVEs, both in qlog ([`../native/quic.md`](../native/quic.md) §2) | MIT | curl on the same libraries | yes, through an adapter (*inference*) | settable, auto-tune caps settable; no ACK_FREQUENCY | CUBIC, fixed by curl | the application's I/O; not published | `unsafe` FFI and our own UDP loop; the one crate named `ngtcp2` is 0.2.0, "non-standard" licence | the C libraries, a QUIC TLS (OpenSSL ≥ 3.5, aws-lc, BoringSSL …) | no: the most code of ours for the same CUBIC sender |
| d2 | **nghttpx** (nghttp2 1.70.0) in front, HTTP/3 in, HTTP/1.1 to the carrier | its HTTP/3 is "experimental" (nghttp2 README); its mruby API "experimental and not frozen" | the ngtcp2/nghttp3 record | MIT | curl on ngtcp2 | **yes, untouched**: the carrier sees HTTP/1.1 | `--frontend-http3-window-size` 256K → `--frontend-http3-max-window-size` 6M by default, settable | CUBIC, fixed by curl (nghttpx's `--frontend-quic-congestion-controller` is its own sending side) | unknown | none in the binary; a trusted-front mode for the site's identity (§13.3) | **nothing**: the carrier stays TCP-only | the fallback if stock curl must carry QUIC (§13.5) |
| d3 | **msquic 2.6.3** (2026-10-13) | "supported for a minimum of 18 months"; crates.io lags at 2.5.1-beta | CVE in its OpenSSL client hostname check before 2.6.1 and two more 2026 ([`../native/quic.md`](../native/quic.md) §2); a use-after-free fix on `main` 2026-10-22 | MIT | our client (no HTTP/3 of its own; HTTP/3 only through a third party's h3 adapter) | as b1 | 64 KiB stream window doubling to 16 MiB; sends and obeys ACK_FREQUENCY | ours to set, but no hook: CUBIC, BBR in preview | GRO on Linux; not published | FFI, its own worker threads | a C library and its TLS | no: b1 with FFI, and no gain the survey found |
| d4 | **lsquic 4.11.0** (2026-10-25) | four releases since 2026-09-19 | 3 CVEs ([`../native/quic.md`](../native/quic.md) §2) | MIT | curl cannot use it; our client | as b1 | settable, auto-tune off by default | BBRv1 by default (`LSQUIC_DF_CC_ALGO 2`), CUBIC; no hook | the application's I/O | FFI, BoringSSL "not packaged; you have to build it yourself" | a C library and BoringSSL | no for the server; it is Thruflux's stack (§13.4) |
| e | s2n-quic 1.91.0 + s2n-quic-h3 | s2n-quic every 2–4 weeks; s2n-quic-h3 is **0.0.0** on crates.io and runs on h3 | 4 GHSA ([`../native/quic.md`](../native/quic.md) §2) | Apache-2.0 | curl on ngtcp2 | yes, through h3 | ACKs every 10th, a constant | CUBIC, fixed by curl | GRO on Linux only | a second QUIC stack | — | no: still h3 |
| f | Thruflux 0.4.2-beta | an idea only (§13.4) | — | MIT | — | — | — | — | — | — | — | not a carrier |

**Read across.** Every HTTP/3 row (a, c, d1, d2, e) leaves the sender's controller at curl's CUBIC; their
differences are on our side only (maturity, a second stack, code). The two rows that give the PCS a controller we
choose (b1, d3) need a client of ours, and b1 does it with the stack the workspace already carries.

### 13.3 Each candidate, in a few lines

* **(a) h3 + h3-quinn, as built.** Works on loopback (§12.7). Its README: "The `h3` crate is still very experimental.
  While the client and servers do work, there may still be bugs. And the API could change". No release in 17 months;
  `master` moves (the last commit 2026-09-20) with the two fixes of §13.1 unreleased. It is the only HTTP/3 server
  layer on quinn, so keeping HTTP/3 on quinn means keeping it.
* **(b1) Raw QUIC on quinn.** One ALPN of ours; one bidirectional stream per request, each a header frame of our own
  (the verb, the name, the offset, `Upload-Complete`, the length) then the content, and one reply frame carrying
  §12.1's status code and line (*inference*: the smallest mapping that keeps §12.1's requests). Written once holds if
  the QUIC front turns each frame into the same `http::request::Parts` the TCP front builds, so `Carrier::handle` does
  not change (*inference*). The client is ours: quinn with its windows unused (it receives a few bytes) and its
  controller chosen per site, so §8's condition 3 becomes testable. The cost is a binary we build and ship for each
  PCS OS, and an ALPN and framing to version (pinned like the interop version, §12.1).
* **(b2) The same framing on TCP too.** One framing, but every site loses curl, the IETF draft's interoperability and
  the debugging an HTTP endpoint gives, and TCP gains nothing: its controller is the PCS's kernel either way (§4). A
  web proxy's CONNECT still carries it (*inference*). Rejected.
* **(c) quiche with its HTTP/3 module.** Mature in production ("quiche powers Cloudflare edge network's HTTP/3
  support"), sans-I/O ("The application is responsible for providing I/O … as well as an event loop"), so tokio-quiche
  or a loop of ours. It brings BoringSSL ("needs to be built and linked to quiche … requires the `cmake` command"),
  so the site pins of §12.3 move from rustls to BoringSSL, and the workspace carries two QUIC stacks. As a receiver it
  acknowledges every ack-eliciting packet ([`../native/quic-compared.md`](../native/quic-compared.md) §4.1), the
  receiver's costliest ACK policy of the stacks read.
* **(d1) ngtcp2 + nghttp3 by FFI.** The stack curl trusts: "Only the *ngtcp2* backend is not experimental" (curl's
  `HTTP3.md`). "The libngtcp2 C library itself does not depend on any external libraries"; nghttp3 "does not
  depend on any particular QUIC transport implementation". For us: bindings, our own UDP loop, timers and GSO/GRO,
  all `unsafe`, for the same CUBIC sender as (a).
* **(d2) nghttpx in front.** The same libraries as (d1) without FFI: nghttpx terminates HTTP/3 and mutual TLS
  (`--verify-client`, `--verify-client-cacert`), and its mruby hook exposes `tls_client_fingerprint_sha256`, which
  can be set as a request header for the carrier to read instead of its own handshake (*inference*: a trusted-front
  mode, on loopback only, ~30 lines). Costs: a second daemon to patch, a custom build (`--enable-http3`, mruby), two
  experimental labels, and the site's identity crossing a process boundary. Whether distribution packages ship
  nghttpx with HTTP/3 and mruby was not read.
* **(d3) msquic.** "MsQuic is a Microsoft implementation of the IETF QUIC protocol", transport only; Linux and Windows
  are its supported platforms. As our client's and server's stack it is b1 behind FFI with no controller hook.
* **(d4) lsquic.** "an open-source implementation of QUIC and HTTP/3 functionality for servers and clients", used in
  LiteSpeed's servers; HTTP/3 server included. curl does not use it, so as an HTTP/3 server it meets the same CUBIC
  sender; as raw QUIC it is d3 with BoringSSL to build.
* **(e) s2n-quic-h3** is h3 on another stack: it removes nothing the owner worries about.
* **Not candidates:** WebTransport (owner); quic-go and Google QUICHE (no Rust path; quic.md §2); picoquic (date
  tags, no releases, quic.md §2).

### 13.4 Thruflux: what it is, what it teaches

**What it is.** "a cross-platform, **highly speed-focused, peer-to-peer** file transfer toolkit" in C++ on lsquic
(`liblsquic` ≥ 4.6.0 in its `vcpkg.json`), MIT, "Open Beta", last tag 0.4.2-beta (2026-05-22), last commit
2026-06-12. Peers meet through a signalling server with ICE, STUN and TURN; the receiver runs lsquic as the server.
It is **raw QUIC with its own framing**: ALPN `thruflux`, and on resume the receiver writes a manifest
acknowledgement carrying a file id and an offset (`receiver/ReceiverStream.hpp:415–419` at `a9f51b1`), the same
receiver-held offset as the IETF draft. Not a carrier: no reply after storage, no per-site identity, a P2P session
model.

**Its lsquic settings for bulk** (`receiver/ReceiverStream.hpp:475–492`, the sender's `:431–448`, defaults in
`ReceiverConfig.hpp:19–24`):

| setting | Thruflux | lsquic 4.11.0 default | what it says |
| --- | --- | --- | --- |
| stream window, initial → cap | 32 MiB → 64 MiB (`es_max_sfcw` = 2 ×) | server 1 MiB; auto-tune off ("By default, this value is zero, meaning that auto-tuning is turned off") | windows far above the BDP: 32 MiB ÷ 150 ms ≈ 1.79 Gbit/s (D) |
| connection window, initial → cap | 256 MiB → 512 MiB | server 1.5 MiB, auto-tune off | the same, for several streams |
| controller | `es_cc_algo = 2`, BBRv1 | BBRv1 (`LSQUIC_DF_CC_ALGO 2`) | a model-based controller for a long, lossy path |
| pacing · delayed-ACK extension | on · on (`es_delayed_acks = 1`) | — | paced sends; fewer ACKs from the receiver |
| UDP socket buffer | 8 MiB; "Must be raised on your OS as well. Default installer raises max to 16 MiB" | the OS's | the receive buffer Jaeger et al. found dropping at 208 KiB (§4) |
| migration · versions | off · QUIC v1 only | — | a fixed path, nothing negotiated |

**What it teaches** (*inference* throughout). (1) Its levers are §4's for TCP, in user space: windows above the BDP,
a BBR, pacing, large socket buffers; nothing in it is QUIC-only but the controller being the application's. (2) Its
own benchmark ("not meant to be a hard proof"; Chicago → Seoul, two vCPU, median of 3) moves 10 GiB in 2 min 20 s
against rsync's 15 min 18 s: 614 against 94 Mbit/s (D: 10 × 2³⁰ × 8 ÷ 140 s; ÷ 918 s). The README states no TCP
tuning, so it compares tuned QUIC with stock TCP; 94 Mbit/s is within §4's untuned ceilings on a long path. (3) The
controller and the windows are set on both ends because both ends are its own: the shape of b1, not of an HTTP/3
endpoint behind stock curl.

### 13.5 Recommendation, and what would change it

**Keep TCP as it is: HTTP/1.1 on hyper, stock curl at every site.** For a site whose build includes QUIC:

1. **Not h3 as the default.** (a) stays behind its feature and off unless started, as §12.4 has it; nothing more is
   invested in it. (*2026-12-01:* (a) removed from the tree, §12.4.)
2. **If QUIC is built for its controller** (§8 condition 3: a lossy path where the site's kernel cannot run BBR),
   **b1: raw QUIC on quinn with our minimal framing, and our client at that site only.** It is the one option that
   removes h3, gives the site a controller we choose (curl's CUBIC cannot be changed, §13.1), lets the sender ask for
   fewer ACKs, adds no crate the workspace does not already build for the viewer, and keeps one QUIC stack and one
   TLS in the repository. TCP keeps HTTP and curl (b2 rejected). The framing and the client are structural, so this
   is a proposal for review, not a build.
3. **If QUIC must be carried by stock curl** (the PCS team ships no binary of ours), the sender is CUBIC whatever we
   run, and **d2 (nghttpx in front of the TCP carrier)** is the leanest: no QUIC code in our binary, the same
   libraries as curl's backend. (a) remains the in-process choice there, once h3 releases #344 and #360.
4. In every case, the QUIC receiver sets its stream and connection windows to the site's BDP (§13.1).

**What would change it.**
* §13.6 shows HTTP/3 with stock curl within 10 % of b1 on every class a real site has: the controller is not worth a
  client; take 3.
* The PCS team will not install a client of ours: 3.
* h3 releases (0.1 or later, with #344 and #360) or becomes hyper's own, as its README intends ("The eventual goal is
  to use `h3` as an internal dependency of hyper"): (a) becomes acceptable in-process for 3.
* A third party's sender must interoperate: HTTP/3 (a or d2), since raw QUIC is ours alone.
* quinn's advisory rate (8 dated 2026) becomes unacceptable for a medical receiver: the viewer's stack is quinn
  anyway, so this is a workspace decision, not the carrier's.

**Seen while reading, not this section's question.** The workspace's `Cargo.lock` pins rustls 0.23.44; RustSec lists
RUSTSEC-2026-0285 ("TLS 1.3 handshake messages incorrectly accepted across encryption level boundaries", patched
≥ 0.23.45) and RUSTSEC-2026-0346 to -0349 (2026-10-14, patched ≥ 0.23.46) against it. Both carrier listeners and the
viewer's server use it; an update is a lockfile change, left to its own change.

### 13.6 Pre-registered: which QUIC, on emulated links

Extends §11.5's C1; the same rules: variants interleaved each round, each new test mutated, **seconds from the first
byte to "committed" seen by the PCS** (latency per package), the testbed's ceiling reported first and nothing claimed
past it.

* **Variants.** T: HTTP/1.1, stock curl, the PCS's kernel CUBIC. T-bbr: the same with BBR by sysctl at the PCS. H:
  HTTP/3, curl on ngtcp2 → the carrier's h3 listener with windows at the BDP; H-def: the same at quinn's defaults
  (the build as it stands). N: curl on ngtcp2 → nghttpx → the carrier over HTTP/1.1. R: b1, our client, CUBIC. R-bbr:
  b1 with quinn's BBR; R-bb: b1 with `bbr-bound`. R exists only after the proposal is accepted and built.
* **Links,** by `netem` at the PCS's side: 10, 100 and 1 000 Mbit/s × 20, 80, 150 and 600 ms RTT × random loss 0,
  0.1 % and 1 %; §11.5's drops (a 20 s black hole, an address change, Poisson at M = 5, 15, 60 min); the GEO class
  with an open-source TCP-splitting proxy for T and T-bbr.
* **Packages:** ADR §5's CT and MR and a 1 GB series; 20 per variant per class, the variants in a fresh random order
  each round.
* **Also recorded, not mixed with the latency:** the carrier's CPU seconds per GB received (its process's `getrusage`
  before and after); for each build (TCP-only, `--features quic`, b1) the stripped release binary's size.
* **Testbed ceiling first:** each variant at 0 ms and no loss, and the host's CPU at that rate; a class whose rate the
  host cannot reach is reported as not run.
* **Mutations.** The carrier answering offset 0 must turn every variant into §11.5's one-shot numbers. A stream
  window set to half the BDP must cap H and R near window ÷ RTT, or the window lever is not live. R-bbr with its
  controller swapped back to CUBIC must reproduce R, or the controller lever is not live. N with its fingerprint
  header removed must be refused, or the trusted front trusts nothing.
* **Decides,** by median against T and T-bbr on classes where §11.5's D1 and the ADR's M5 place a real site with UDP
  open:
  * QUIC is built for a site class only if its best QUIC variant beats the better of T and T-bbr by > 20 % (§11.5's
    rule).
  * Among QUIC variants: R (any controller) is chosen only if it beats the better of H and N by > 20 % and the gain
    vanishes in the CUBIC mutation (the controller is the cause); otherwise N or H, N while h3 has no release with
    #344 and #360.
  * H-def against H says whether the build's default window is a defect to fix before anything else (expected: it
    binds above ~100 Mbit/s at 100 ms, §13.1).
  * A variant whose CPU per GB caps the class's rate on one server core is excluded at that class, whatever its
    latency.

### 13.7 Sources

Fetched or read 2026-10-26; repositories at the commit or tag named, read from git. Raw copies are not committed.

* **IETF:** RFC 9000 §4; RFC 9002 §7; RFC 9308 §4, §8; RFC 9114 (rfc-editor.org text).
* **h3** (hyperium/h3 at `43745ad`, 2026-09-20): `README.md` §Status, §QUIC Generic; tags `h3-v0.0.8` and
  `h3-quinn-v0.0.10` (2025-05-06); commits #344 (`c916ed5`) and #360. crates.io records of h3, h3-quinn, quinn
  (0.11.12, 2026-09-14), quinn-proto (0.11.19, 2026-09-30), quiche (0.30.0), tokio-quiche (0.20.1, its dependency
  list), s2n-quic (1.91.0), s2n-quic-h3 (0.0.0), msquic (2.5.1-beta), tquic, and the crate named `ngtcp2` (0.2.0).
* **RustSec** advisory-db at `a78282a` (2026-10-26): `crates/quinn-proto/` (RUSTSEC-2023-0063, 2024-0373, 2026-0037,
  -0185, -0338 to -0343), `crates/rustls/` (RUSTSEC-2026-0285, -0346 to -0349); no directory for h3, h3-quinn or quiche.
* **curl** at `1e57baa` (2026-10-26): `HTTP3.md` (in its `docs/`) §QUIC libraries, §Experimental, §HTTPS eyeballing;
  `lib/vquic/cf-ngtcp2-cmn.c` lines 230–262 and `cf-ngtcp2-cmn.h` lines 71–80; the option pages under its
  `cmdline-opts/`.
* **ngtcp2** at v1.25.0 (2026-07-26; `main` `c106202f`, 2026-10-26): `README.rst`, `lib/ngtcp2_settings.c:46`,
  `lib/includes/ngtcp2/ngtcp2.h:1749–1757`, `COPYING`. **nghttp3** at v1.18.0 (2026-07-26): `README.rst`, `COPYING`.
* **nghttp2** at `3baf956` (2026-10-23; latest tag v1.70.0): `README.rst` (HTTP/3 "experimental"),
  `doc/nghttpx.1.rst` (`--verify-client`, `--frontend-quic-congestion-controller`, `--frontend-http3-*window-size`,
  the mruby `tls_client_fingerprint_sha256` and its "experimental and not frozen" warning), `COPYING`.
* **quiche** at `ae612cf` (2026-10-26; tag 0.30.0, 2026-09-17): `README.md`, `quiche/Cargo.toml` features,
  `tokio-quiche/README.md`.
* **msquic** at `d87b6de0` (2026-10-22; tags v2.6.3 and v2.5.12, 2026-10-13): `README.md`, `docs/Release.md`.
* **lsquic** at v4.11.0 (2026-10-25): `README.md`, `include/lsquic.h` (`LSQUIC_DF_CC_ALGO`, `LSQUIC_DF_*FCW_SERVER`,
  `es_cc_algo`, `es_max_sfcw`, `es_max_cfcw`, `es_delayed_acks`), `LICENSE`.
* **Thruflux** (samsungplay/Thruflux) at `a9f51b1` (2026-06-12; tag 0.4.2-beta, 2026-05-22): `README.md`,
  `vcpkg.json`, `LICENSE`, `receiver/ReceiverStream.hpp`, `receiver/ReceiverConfig.hpp`, `sender/SenderStream.hpp`,
  `sender/SenderConfig.hpp`.
* **This repository:** `carrier/Cargo.toml`, `014822c5e:carrier/src/quic.rs`, `carrier/src/upload.rs`; `Cargo.lock`;
  `cargo tree -p carrier -e normal` with and without `--features quic`; [`../native/quic.md`](../native/quic.md) §2,
  §4 and [`../native/quic-compared.md`](../native/quic-compared.md) §3.2, §4.1, §6 (read on `claude/arm64-server-build`,
  identical here); [`../adr/pcs-transfer.md`](../adr/pcs-transfer.md) §3; this file §2, §4, §5, §8, §11, §12.

**Not read**, so not cited as read: whether curl's ngtcp2 backend uploads a `PATCH` from standard input over HTTP/3
as it does over HTTP/1.1; distribution builds of nghttpx; any published receive-side CPU per byte for an upload, for
any stack; msquic's and lsquic's advisory texts beyond quic.md §2.

## 14. The transport seam, now that the sender is ours

*2026-10-26. Theory only: read from sources and from the crates' code, nothing built, nothing timed, no product code
changed. The owner's decisions of 2026-10-26: **the sender at the PCS is ours** (it builds and sends the package,
[`../adr/pcs-transfer.md`](../adr/pcs-transfer.md) §15 on #177); **a deployment profile picks the transport at build
time**, TCP or QUIC for limited or lossy links, because a site's link is known when it is deployed; **the PACS accepts
either**. The owner's question: is a "generic interface" between the two transports needed, which TCP and which QUIC
implementations are the best candidates, and do they have to be paired, or does every good sender work with every
good listener. Labels as in §11: **source** (pinned in §14.7), **estimated** (D: arithmetic from stated inputs),
**inference**. It stacks on §11–§13 and on `carriers-explained.md` (#181, `ef48067`); where it changes
§13.5, §14.6 says so.*

### 14.1 What both transports already give the application

* **The same abstraction.** RFC 9000 §2: QUIC "Streams are an ordered byte-stream abstraction with no other structure
  visible to QUIC"; TCP with TLS is the same thing, one per connection. Our upload needs nothing more: draft-14's
  create, offset, append and status are requests and replies in order on one stream (§12.1).
* **The same Rust type, already.** quinn 0.11.11 implements `tokio::io::AsyncWrite for SendStream` and
  `tokio::io::AsyncRead for RecvStream` (`send_stream.rs:326`, `recv_stream.rs:498`); tokio 1.53.1's `io::join`
  "Join[s] two values implementing `AsyncRead` and `AsyncWrite` into a single handle" (`io/join.rs:11`); tokio-rustls'
  stream over a `TcpStream` is one such handle already. hyper 1.12.0 asks nothing more of a connection:
  `serve_connection` and the client's `handshake` take any `I: Read + Write + Unpin` (the server's `http1.rs:470–476`,
  the client's `http1.rs:150–152`), which `hyper_util`'s `TokioIo` makes of either.
* **The handler is already transport-free.** `Carrier::handle(site, http::request::Parts, impl Content)`
  (`carrier/src/upload.rs` on #164) is called by both listeners; each listener is an adapter of ~90 lines
  (`tcp.rs` 90, `quic.rs` 88, counted with `wc -l`; *2026-12-01:* `quic.rs` removed, §12.4).
* **What differs is under the stream, not in it:** who picks the congestion controller (the sender, RFC 9002 §7,
  §13.1), the windows (the receiver's, RFC 9000 §4), whether the connection survives an address change (QUIC: "The use
  of a connection ID allows connections to survive changes to endpoint addresses", RFC 9000 §9), and reachability
  (§3). None of it is visible to the upload protocol.

### 14.2 Is a seam needed, and the smallest one

| | seam | on TCP · on QUIC | the carrier (PACS) | our sender | tests | pairing |
| --- | --- | --- | --- | --- | --- | --- |
| S0 | **none: TCP only** | HTTP/1.1 · — | as built minus `quic.rs` and the `quic` feature: 29 crates fewer (§13.1) | one hyper client over tokio-rustls | as now | none |
| S1 | **the stream type, chosen at build** | HTTP/1.1 · **the same HTTP/1.1 on one bidirectional QUIC stream**, an ALPN of ours | `tcp.rs`'s per-connection half shared; `quic.rs` becomes accept, `accept_bi`, `io::join`, the same `serve_connection`: ~40 lines (*estimated*); h3 and h3-quinn dropped, 13 crates (§13.1) | one hyper client; a `connect()` per transport, ~20–30 lines each (*estimated*), chosen by `cfg` | the existing suite, its harness's `connect` made generic over the stream (*inference*: `tests/common` already writes raw HTTP/1.1 onto a `TlsStream<TcpStream>`) | **by transport only**: the profile's address names it |
| S2 | our own small framing (create · offset · append · status) on both | ours · ours | a codec, ~200–300 lines (*estimated*), in place of hyper's parser | the codec's other half | the codec's own, mutated; the 15 tests of §12.7 re-pointed | by transport only |
| S3 | HTTP/1.1 on TCP, HTTP/3 on QUIC (as built, §12.4) | HTTP/1.1 · HTTP/3 | as built: two adapters, h3 0.0.8 "still very experimental" (§13.3) | two clients: hyper and an h3 client | two suites | protocol and transport |
| S4 | HTTP/1.1 on TCP, our framing on QUIC (§13's b1 as written) | HTTP/1.1 · ours | an adapter and a codec | two clients | two suites | protocol and transport |

**Answer: a seam is needed only if QUIC is built at all, and its smallest form is S1** (*inference*, from the rows):

* **S1 is not an interface of ours.** It is the type parameter hyper already has; the sender's build chooses which
  stream fills it (`#[cfg(feature = "quic")]`, as the carrier's own feature is chosen now). There is no trait to design,
  no framing to version, and **the protocol is draft-14 as built**, so §12.7's tests stand. The owner's "generic
  interface that uses at compile time either a TCP based approach or a quic based approach" is, in Rust, a
  `connect()` that returns one of two stream types.
* **S2 buys nothing S1 lacks.** HTTP/1.1 *is* a small framing over a byte stream, with a parser both ends already ship
  (hyper's) and a client every site already has for debugging (curl, on TCP). Our own costs a codec and its tests to
  save a few hundred header bytes per request (*inference*). §13.3 rejected b2 for costing every site curl; S1 keeps
  curl on TCP and needs no new framing on QUIC.
* **S3 and S4 pair protocol with transport**: two clients, two suites, and a protocol choice made twice. S3 also keeps
  h3, the young layer §13.5 wanted out.
* **S0 is the simplest of all** and is what §14.5's measurement falls back to: if QUIC wins on no real site's link,
  the `quic` feature is deleted and the seam with it.
* **What S1 gives up.** HTTP/1.1 on one QUIC stream uses none of QUIC's stream multiplexing; a sequential upload has
  nothing to multiplex (§5). It needs a client of ours at QUIC sites, which the owner's decision now provides. The ALPN
  is ours: RFC 9308 §8, "Applications using QUIC are required to register an ALPN token"; between our own two ends an
  unregistered token works, and registering one is the owner's call (§14.6, *inference*). No standard maps HTTP/1.1 onto
  a QUIC stream, so a third-party sender could not speak it (*inference*: none found).

**Does pairing disappear?** Above the stream, yes: both ends speak one protocol, so any sender build talks to the
listener of its transport. Below it, the only pairing left is the transport, and that is the profile's one setting.
Within TCP there is nothing to pair: kernel to kernel, the sender's controller acts alone (RFC 9002 §7's rule holds for
TCP too, §4). Within QUIC, any two RFC 9000 stacks interoperate by the standard; keeping **quinn at both ends** is a
simplicity choice, one stack and one TLS (rustls, with §12.3's pins), not an interoperability need (*inference*).

### 14.3 Candidates on each side, best only

**TCP: the kernel's, tuned by the sender per socket and by the host.** Nothing in user space is worth naming for a WAN
bulk upload (*inference*: user-space TCP stacks serve embedded or kernel-bypass uses, not this one; none read).

| lever | where it is set | source | for this link |
| --- | --- | --- | --- |
| the controller, per socket | `setsockopt(TCP_CONGESTION)`; socket2 0.6.5 `set_tcp_congestion` (Linux, FreeBSD) | tcp(7): "allows the caller to set the TCP congestion control algorithm to be used, on a per-socket basis. Unprivileged processes are restricted to choosing one of the algorithms in tcp_allowed_congestion_control"; ip-sysctl.rst: that list's "Default is "reno" and the default setting" | **BBR (v1 in mainline, §4) needs one install step**: `bbr` loaded and added to `tcp_allowed_congestion_control`, or the sender run with `CAP_NET_ADMIN`; then the profile picks it per socket |
| buffers | `tcp_wmem` at the PCS, `tcp_rmem` at the PACS (sysctls) | §4 | host-wide, at install; **never `SO_SNDBUF`** (§4: it turns autotuning off) |
| pacing | `net.core.default_qdisc = fq` | §4, ESnet | host-wide, at install |
| unsent data in the socket | `TCP_NOTSENT_LOWAT`; socket2 `set_tcp_notsent_lowat` (Linux) | ip-sysctl.rst: "sendmsg() will also not add new buffers if the limit is hit" | bounds memory and latency of what is queued; one bulk stream gains nothing from it (*inference*): leave it |
| detecting a dead path | `TCP_USER_TIMEOUT` | tcp(7): "the maximum amount of time in milliseconds that transmitted data may remain unacknowledged … before TCP will forcibly close the connection" | the stall detection §11.2 says is most of a drop's cost, set by the profile instead of curl's `--speed-time` |
| surviving an address change | Multipath TCP: a socket of protocol `IPPROTO_MPTCP` (socket2 `Protocol::MPTCP`), at both ends | the kernel's `mptcp.rst`: "a fail-over if one path is down"; a middlebox that strips its options makes it "downgraded" to plain TCP | the one TCP answer to QUIC's migration; named, not recommended: unmeasured here and silently TCP behind such middleboxes |

**QUIC: five stacks, from §13's table.** The sender's column decides throughput (the controller is the sender's); the
receiver's decides only windows, ACK cost and receive CPU.

| | controller (the sender's) | windows, pacing, ACKs | receive path | migration | in our Rust | maturity |
| --- | --- | --- | --- | --- | --- | --- |
| **quinn** 0.11 | CUBIC default; NewReno; BBR: "Experimental! Use at your own risk", after Google's BBR (`congestion/bbr/mod.rs:19`); a public `Controller` trait for our own | `stream_receive_window`, `receive_window`, `send_window`, `ack_frequency_config`, `keep_alive_interval`, all per `TransportConfig`; a built-in pacer (`connection/pacing.rs`) | quinn-udp: `UDP_GRO`, `recvmmsg`, `UDP_SEGMENT` on Linux | server: "Whether to allow clients to migrate … NAT rebinding. Enabled by default"; client: `Endpoint::rebind` | **already in the workspace** (the viewer's, patched); rustls, so §12.3's pins as they are | releases monthly; 8 RustSec advisories in 2026, all patched at our pin (§13.2) |
| quiche | `CongestionControlAlgorithm`: Reno, **CUBIC (default)**, `Bbr2Gcongestion` (BBRv2) | `set_max_stream_window`, `set_max_connection_window`, `enable_pacing` | sans-I/O: the application's, or tokio-quiche's GRO | `Connection::migrate` | a second stack, BoringSSL by cmake (§13.3) | Cloudflare's edge |
| msquic | `QUIC_CONGESTION_CONTROL_ALGORITHM_CUBIC`; `…_BBR` only `#ifdef QUIC_API_ENABLE_PREVIEW_FEATURES` (`msquic.h`) | settable; sends and obeys ACK_FREQUENCY (§13.2) | GRO on Linux (§13.2) | not read here | FFI, its own threads | 18-month support |
| lsquic | BBRv1 default, CUBIC (§13.2) | settable, auto-tune off by default | the application's | not read here | FFI and BoringSSL built by hand | LiteSpeed's servers |
| s2n-quic | `Cubic` default; `Bbr` exported (`provider/congestion_controller.rs`); custom ones behind `unstable-congestion-controller` | settable | GRO on Linux only (§13.2) | not read here | Rust; a second stack | releases every 2–4 weeks |

**Read against the owner's criteria** (*inference* throughout):

* **Throughput tunability.** Kernel TCP's controller is per socket, its buffers and pacing host-wide sysctls: the
  profile sets the first, the installer the rest, with root. Every QUIC lever is in the process, set by the profile
  with no root, except the UDP socket buffer maximum (`net.core.rmem_max` at the receiver, §4's Jaeger finding). The
  controllers differ in what BBR is on offer: kernel BBRv1, quinn's experimental BBR, quiche's BBRv2, lsquic's BBRv1,
  msquic's preview.
* **Resilience.** Resume and the reply are the application's on every row (draft-14, §12.1), so a drop costs both
  transports a stall timeout plus a reconnect (§11.2). QUIC adds migration: an address change (NAT rebinding, a
  failover uplink) continues the same connection instead of reconnecting, which saves ~3 RTT and, more, the stall
  before it is noticed. MPTCP is TCP's equivalent, fragile through middleboxes.
* **Simplicity.** For the sender and the listener both: kernel TCP (nothing new) and quinn (in the workspace, one
  TLS) cost least; every other QUIC row is a second stack, a second TLS or FFI.
* **Maturity.** Kernel TCP above all; quinn's advisories are already the viewer's to track.

**Best only: kernel TCP for the TCP profile, quinn at both ends for the QUIC profile.**

### 14.4 Combinations, and the recommendation

| sender transport | PACS listener | the protocol | works | worth it |
| --- | --- | --- | --- | --- |
| kernel TCP + rustls, CUBIC | hyper over tokio-rustls (as built) | draft-14, HTTP/1.1 | yes, and curl too | **the default profile** |
| kernel TCP + rustls, BBR per socket | the same | the same | yes | **the first candidate for a lossy link**: no QUIC at all |
| quinn, one stream, HTTP/1.1 (S1) | quinn, `accept_bi` → the same hyper service | the same | yes (*inference*: the types fit, §14.1; not built) | **the second candidate for a lossy link** |
| quinn, HTTP/3 (an h3 client) | h3 over quinn (as built) | draft-14, HTTP/3 | yes (built, tested on loopback with h3's client, §12.7) | no: h3 at both ends for nothing S1 lacks |
| quiche, msquic, lsquic or s2n-quic, HTTP/1.1 on a stream | quinn | the same | by RFC 9000, untested | only if §14.5 shows quinn's controllers are the limit and another stack's BBR is not |
| QUIC, any | the TCP listener | — | no: the profile must name the transport | — |

**Recommended.** One protocol (draft-14 over HTTP/1.1, as built) on a stream chosen at build (S1). The default profile:
kernel TCP, CUBIC, to the TCP listener. The limited-link profile: **kernel TCP with BBR per socket** until §14.5 shows
quinn ahead; quinn at both ends if it does, with the controller and windows in the profile and the PACS's
`stream_receive_window` and `receive_window` at the site's BDP (§13.1: the build's 1.25 MB default caps an upload at
~67 Mbit/s at 150 ms and ~17 at 600 ms, D: 1.25 × 10⁶ × 8 ÷ RTT). The quinn sender's `send_window` default (8 × 1.25
MB, `config/transport.rs:378`) caps it at ~533 Mbit/s at 150 ms and ~133 at 600 ms (D), above any limited link. The
h3 listener goes when the S1 listener lands; the carrier keeps one QUIC stack, the viewer's.

**What would change it.**

* T-bbr within 20 % of the best quinn variant on every real limited class (§14.5): S0, the `quic` feature and the
  seam deleted.
* UDP closed at the sites with the limited links (the ADR's M5): S0, whatever §14.5 says.
* A site whose kernel cannot load BBR (a PCS host we do not administer, or not Linux): QUIC's in-process controller is
  then the only BBR there, and quinn moves ahead without a measurement on that site's class.
* quinn's BBR losing to its CUBIC on lossy classes while another stack's BBR wins: that stack as the **sender** only,
  quinn left as the listener, since pairing is by standard (§14.2).
* A third-party sender that must interoperate over QUIC: HTTP/3 (§13's a or d2), since S1's mapping is ours alone.

### 14.5 Pre-registered: TCP with BBR against quinn, on emulated limited links

Narrows §13.6 to the two candidates left; its rules hold: variants interleaved in a fresh random order each round,
each new test mutated, **seconds from the first byte to "committed" seen by the PCS** (latency per package; no
throughput quoted beside it), the testbed's ceiling first and nothing claimed past it.

* **Variants,** all through our sender and the carrier, the protocol unchanged: T (kernel TCP, CUBIC), **T-bbr** (BBR
  by `TCP_CONGESTION`, fq at the PCS), Q (quinn, S1, CUBIC, windows at the BDP at both ends, the sender's ACK frequency
  off), **Q-bbr** (Q with quinn's BBR), Q-ack (Q-bbr with `ack_frequency_config` set). The top two are T-bbr and the
  best Q. S1 is built first, as a proposal accepted.
* **Links,** by `netem` at the PCS: the limited classes, 1, 2, 10 and 50 Mbit/s × 80, 150 and 600 ms RTT × random
  loss 0, 0.5, 1 and 3 %; drops of three kinds, a 20 s black hole, an address change (the PCS's namespace moved to a
  new address mid-package), Poisson at M = 5, 15 and 60 min (§11.5); the GEO class also with an open-source
  TCP-splitting proxy for T and T-bbr.
* **Packages:** ADR §5's CT and MR, and a 1 GB series; 20 per variant per class.
* **Recorded apart, never mixed with the latency:** the carrier's CPU seconds per GB received (`getrusage`), and the
  sender's.
* **Ceiling first:** each variant at 0 ms and no loss on the testbed; a class the host cannot reach is reported as not
  run.
* **Mutations, each must move the numbers or the lever is dead:** T-bbr with `cubic` set must reproduce T; Q-bbr with
  CUBIC must reproduce Q; the receiver's stream window at half the BDP must cap Q near window ÷ RTT; Q with
  `ServerConfig::migration(false)` must turn the address-change drop into T's reconnect numbers; the carrier answering
  offset 0 must turn every variant into §11.5's one-shot numbers.
* **Decides,** by median, only on classes where §11.5's D1 and the ADR's M5 place a real site with UDP open:
  * the QUIC profile is kept only if the best Q beats T-bbr by > 20 % on at least one such class and loses by no
    more than 10 % on none; otherwise S0;
  * Q-bbr is the QUIC profile's controller only if it beats Q and its gain vanishes in the CUBIC mutation;
  * a variant whose CPU per GB caps the class's rate on one PACS core is excluded at that class.

### 14.6 What this changes in §13, and the owner's questions

* **§13.5 point 2** (b1, "raw QUIC on quinn with our minimal framing") stands, with the framing named: **HTTP/1.1
  itself**, so no codec is written and `Carrier::handle` is not touched. **§13.5 point 3** (stock curl over HTTP/3,
  nghttpx in front) falls away: the sender is ours at every site. §13.6 is narrowed by §14.5.
* **Not built here.** The S1 listener and the sender's `connect()` are structural: a proposal for review.

Questions, each with a default:

1. S1, HTTP/1.1 on one QUIC stream with our ALPN? *Default: yes*, when §14.5 keeps a QUIC profile; until then the h3
   listener stays as built, off by default (§12.8 question 8).
2. Register the ALPN token (RFC 9308 §8)? *Default: no* while only our two ends speak it; a versioned token
   (`<name>/1`), pinned like the interop version.
3. BBR at TCP sites: the installer adds `bbr` to `tcp_allowed_congestion_control`, or the sender runs with
   `CAP_NET_ADMIN`? *Default: the installer*, the narrower privilege.
4. MPTCP at the TCP listener (it accepts plain TCP too)? *Default: no*, until a site has two uplinks.

### 14.7 Sources

Fetched or read 2026-10-26; the first 12 hex of the fetched file's sha256. Raw copies are not committed.

* **IETF:** RFC 9000 (`f88aae47f8b1`) §2, §4, §9; RFC 9002 §7 and RFC 9308 (`ebe07ab0c29b`) §4, §8, as §13.7.
* **Linux** at `master`, 2026-10-26: `Documentation/networking/ip-sysctl.rst` (`b4bc2c766168`;
  `tcp_allowed_congestion_control`, `tcp_notsent_lowat`), `Documentation/networking/mptcp.rst` (`da803bd4ea02`);
  tcp(7) at man7.org (`074bc1016ad0`; `TCP_CONGESTION`, `TCP_USER_TIMEOUT`).
* **Crates,** source read from the crates.io archives at the workspace's locked versions: quinn 0.11.11
  (`send_stream.rs`, `recv_stream.rs`, `endpoint.rs`), quinn-proto 0.11.18 (`config/transport.rs`, `config/mod.rs`,
  `congestion/`, `connection/pacing.rs`), quinn-udp 0.5.15 (`unix.rs`), tokio 1.53.1 (`io/join.rs`, `io/mod.rs`),
  hyper 1.12.0 (`server/conn/http1.rs`, `client/conn/http1.rs`), socket2 0.6.5 (`sys/unix.rs`, `lib.rs`).
* **Other stacks** at their default branch, 2026-10-26: quiche `quiche/src/lib.rs` (`1933094c1213`) and
  `quiche/src/recovery/mod.rs` (`becb5524aa20`); msquic `src/inc/msquic.h` (`3ebde22085df`) and `docs/Settings.md`
  (`88c26f413f94`); s2n-quic `quic/s2n-quic/src/provider/congestion_controller.rs` (`898f69495cac`); lsquic as §13.7.
* **This repository:** `carrier/` on #164 (`9bb1c53`): `src/tcp.rs`, `src/quic.rs`, `src/upload.rs`, `src/main.rs`,
  `Cargo.toml`, `tests/common/mod.rs`; [`../adr/pcs-transfer.md`](../adr/pcs-transfer.md) §15 on #177 (`a2f8fc1`);
  `docs/ingest/carriers-explained.md` on #181 (`ef48067`); this file §3–§5, §11–§13.

**Not read**, so not cited as read: migration in msquic, lsquic and s2n-quic; whether Windows' TCP offers a BBR to a
per-socket call; any user-space TCP stack; any published comparison of quinn's BBR against kernel BBR.
