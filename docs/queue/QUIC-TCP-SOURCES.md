state: done
started: 2026-12-02 01:27 UTC
heartbeat: 2026-12-02 01:32 UTC
by: 3MQidnz9
outputs: docs/queue/QUIC-TCP-SOURCES/notes.md on claude/work-ledger (this commit and its parent 36ad6ef64); docs/lines/client.md §Open item 6
## Result

1. Six parts answered from primary sources (RFCs 9000, 9002, 9293, 8446, 6455, 9308, 9312; kernel docs; the W3C draft,
   the IETF WebTransport draft; Chromium's and Firefox's source; Langley et al. 2017; Zhang et al. 2024; LWN's copies
   of the in-kernel QUIC series), 61 quote blocks, each checked word for word against the fetched text.
2. Verdicts: CPU and throughput **partly** (QUIC ~2x TCP's CPU per byte; throughput ties below ~500-600 Mbit/s, up to
   45 % slower at 1 Gbit/s); head-of-line **supported** (our one shared stream blocks on QUIC as on TCP; measured here
   as a tie at 1 % loss); setup **not supported** (WebTransport ~2.1 round trips measured, WebSocket 3 derived);
   browsers **partly** (all three ship real QUIC; no 0-RTT, migration or pooling for a page); migration **supported**
   (none in Chrome's WebTransport, from source); WebSocket costs and UDP **partly** (negligible; UDP blocked on 3-5 %).
3. Overall: plausible only on fast links, unmeasured; a ws-against-WebTransport fill with one controller is proposed
   with its predictions (notes §The answer on one screen), not queued.
4. Fixtures and limits: sources, not a measurement; repository numbers from the cloud rig (desktop CPU, headless
   Chromium 141), one phone fill of dbts_b1 (107 MB), one loss campaign at 80 ms; no phone CPU, no real link.

For the owner: QUIC costs about twice TCP's processor per byte, and the browser's network thread is where it lands;
that slows a download only on links faster than ~500 Mbit/s. Browsers run real QUIC, but a page cannot use what
would give it the edge for us (resumption, migration), and our frames share one ordered stream, so a loss holds them
as on TCP. QUIC keeps one round trip at session start. So the WebSocket switch is a fair candidate to measure on fast
stable links; a tie is expected at ordinary rates. Nothing changes the release's default.

## Resume

Done. No review row: the brief asks for research for the owner's learning, and names none.
