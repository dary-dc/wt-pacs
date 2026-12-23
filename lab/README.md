# lab

Measurement only, and the downloader's self-check (`harness/index.html`): no product crate depends on anything
here, but behind a server feature that a default build leaves out (`cc-classify/` by `lab-classify`; the frame cache's `disk-access-bench/src/frame_cache.rs`). Each directory's README names what it needs past
`README.md` §Prerequisites: most AV1 cells the venv of `av1/requirements.txt` and the AV1 build, the shaped-link
cells `sudo` for netem or a TUN device. Each directory reproduces a claim a doc
cites; the doc holds the number, the directory holds how to get it. Variants are interleaved with
`order.mjs` (`scripts/order.py` for shell), which the gate tests.

The Rust crates no product feature names (`disk-access-bench/`, `container-bench/`, `window-harness/`,
`telemetry-bench/`, `metadata-store/`) are this directory's own workspace, `Cargo.toml` with its own lock: build them
from here (`cd lab && cargo build -p window-harness`), and the binaries land in the root's `target/` as before. Those a
server feature names stay in the root's.

| where | what |
| --- | --- |
| `harness/` | the downloader's pages, served by the dev host at `/lab/harness/`: `index.html` its self-check, `cell.html` a cell over any series, `cellcheck.sh` both headless — `README.md` §Quick start |
| `window-harness/` | headless Rust client: saturate, depth and stall modes; `first_ask`, `cold_open`, `fill_order`, `idle_sessions`, `rebind_probe`, `ask_during_fill` |
| `switch-client/` | a raw-QUIC client that reconnects or migrates across a network change, one row per event, and `emulate.sh`, a switch between two veth links — its `README.md` |
| `scripts/` | the impaired link (`link_impair.py`, checked by `link_impair_check.sh`, `tun_check.sh`) and the cell drivers (`*_cells.sh`) — `docs/rig-limits.md` §3 |
| `page-open/`, `other-clients/` | the session open — `docs/ARCHITECTURE.md` §The session open |
| `downloader-cost/`, `session-survival/` | the downloader — `docs/ARCHITECTURE.md` |
| `decode-bench/`, `paint-floor/` | the decoder and the paint — `docs/decode/README.md` |
| `stream-shape/` | the stream shape under loss — `docs/adr/stream-shape.md`, `docs/transport/transport-conclusions.md` |
| `disk-access-bench/` | the server's read path — `docs/adr/disk-access.md` |
| `cc-classify/` | `--congestion cubic-classify`'s controller (series-server `--features lab-classify`) and its rig — `docs/transport/transport-conclusions.md` §1, *Measured: CLASSIFY* |
| `telemetry-bench/` | what telemetry costs — `docs/adr/telemetry-*.md` |
| `av1/` | AV1, the second codec: tools, exactness, bytes, decode and delivery — `av1/README.md` §The folders, by what they measure, `docs/av1/README.md` |
| `network-mode/` | host networking against rootless publish through pasta, on a CI runner — `docs/transport/evidence/rootless-publish.md` |
| `opfs-cache/` | the Firefox driver the paint's settle check uses; the client cache's cells ran on its harness at `0920153d` |
| `viewer/` | the viewer's lab parameters, honoured only where `lab/` is served — `client/README.md` §The viewer |
| `loopback-relay/` | the page relayed through a native part, timed against its own session — `docs/native/evidence/relayed-page-cost.md` |
| `fixtures/`, `traces/` | series and link traces the cells use |

Older campaign drivers are on tag `archive/transport-lab-2026-09`. The 36 directories no owed run or kept code read were
removed from the tree and are in no tag: `e0dd6d4fb` holds each (`git show e0dd6d4fb:lab/<dir>/README.md`); the list
is `docs/decisions/lab-list.md` §Re-read on `claude/reviews-2026-11-28`.
