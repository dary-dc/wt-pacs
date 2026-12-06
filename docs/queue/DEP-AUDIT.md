state: started
started: 2026-12-06 02:37 UTC
heartbeat: 2026-12-06 03:01 UTC
by: 6f5c79cc
outputs: claude/dep-audit, from claude/release-2026-12-07 (972b5fe3b); not merged
## Resume
Pushed to claude/dep-audit: 7b00e5595 (the step), 9cb3f4920 (the bumps), d10a2730f (docs/lines/release.md). The first --quick run stopped at the ingest's split test on a missing `xxhash` (this container's Python, not the change); running again from the time above with `PYTHON=.venv/bin/python` (ingest/requirements.txt). Next: the gate's verdict into §Result, state done, DEP-AUDIT-REVIEW is next.

## Result

Read and run at `claude/release-2026-12-07` `972b5fe3b`; advisory database fetched 2026-12-06 (RustSec, `cargo-audit` 0.23.0), npm 10 against the public registry.

**The step** (`scripts/dep_audit.py`, in `scripts/gate.sh` after the notices step; skipped by name without `cargo-audit`; CI installs 0.23.0, so CI cannot skip it):
`cargo audit` on `Cargo.lock`, `lab/Cargo.lock`, `lab/metadata-store/update-link/Cargo.lock`, `lab/other-clients/h3/Cargo.lock`. A root-lock advisory **fails** when its package version is reached by a root-workspace crate outside `lab/`, every feature on except those that pull a lab crate, through a normal or build edge, on any target (`cargo tree --workspace --exclude <lab crates> --target all -e normal,build`); otherwise it is reported as *lab or dev only*. The three lab locks are reported only. `npm audit --omit=dev` on `client/transport/ts/package-lock.json` fails on anything; the full audit's rest is reported as *build tool*. RustSec *unsound*/*unmaintained*/*yanked* warnings are reported, never fail. Drift (PR 424 m1): every `lab/Cargo.lock` package the root lock also names must be at a version and source the root lock holds; fails otherwise. Needs the network (GitHub for the database, the npm registry); offline it fails by name, not skips. A newly published advisory turns the gate red on unchanged code: intended.

**Findings at `972b5fe3b`, root lock, all five failed the step** (reach: *derived* from the source at the versions named, nothing run against them):

| package | advisory | who pulls it | reached? | fix |
|---|---|---|---|---|
| quinn-udp 0.5.15 | RUSTSEC-2026-0538, receive loop spins after a truncated datagram (DoS) | quinn (patched) -> wtransport -> series-server, native-client | **No on the Linux server**: "Linux, Android, FreeBSD and Windows use other receive paths and are not affected" (advisory); 0.5.15 -> 0.5.16 changes only the `recv` compiled for OpenBSD, NetBSD, Solaris and Apple without `fast-apple-datapath`, plus a test. **Possibly** in a native client built for macOS (whether quinn's Apple fast path is on: not checked) | 0.5.16 |
| url 2.5.8 | RUSTSEC-2026-0592, stack overflow in `Url::origin()` on nested `blob:` URLs | wtransport, wtransport-proto | **No**: no call to `Url::origin` or `quirks::origin` in `server/`, `client/native/`, `patched/wtransport/`, wtransport-proto 0.7.2, nor on `claude/endpoint-origin` (it reads the `Origin` header as a string) | 2.5.9 (form_urlencoded 1.2.3 with it) |
| zstd 0.13.3 | RUSTSEC-2026-0391, an abandoned stream leaks into the next on a reused context | carrier/sender, pacs-receiver | **No**: affected `Encoder/Decoder::with_context`; the sender uses `bulk::Compressor`, the receiver `stream::read::Decoder::new` | 0.13.4 |
| zstd-safe 7.3.0 | RUSTSEC-2026-0398, `Seekable::decompress` length past capacity | the same | **No**: the `seekable` API is not called | 7.4.0 |
| zstd-safe 7.3.0 | RUSTSEC-2026-0403, uninitialized memory after a failed legacy frame in `DCtx::decompress_stream` | the same | **No**: the advisory: "`zstd::stream::read::Decoder`, `zstd::decode_all` and the bulk API are not affected", and those are the only ones called | 7.4.0 |

Ten RustSec *unsound* warnings on zstd-safe 7.3.0 (RUSTSEC-2026-0395 to -0406, less the two above) close with the same bump; none of their named functions is called (`set_parameter` with `ChecksumFlag` and `ContentSizeFlag` only).
**Applied** (9cb3f4920), in both `Cargo.lock` and `lab/Cargo.lock` (the drift check asks both): quinn-udp 0.5.16, url 2.5.9, zstd 0.13.4, zstd-safe 7.4.0, which needs zstd-sys 2.2.0 (the bundled C zstd 1.5.7 -> 1.6.0: the sender's compressed metadata bytes may differ; its tests and the receiver's pass in the gate); `deploy/THIRD_PARTY_NOTICES` rewritten. **Not timed**: the server's hot path compiles to the same code on Linux for quinn-udp (*derived*, the diff above); url's change is in a parse made once a session. Owner's call if a timed cell is wanted.

**Lab only, reported, not bumped** (each lab rig's numbers are its own; a bump is a separate call): `lab/metadata-store/update-link/Cargo.lock` and `lab/other-clients/h3/Cargo.lock` each hold quinn-proto 0.11.18 (RUSTSEC-2026-0523, -0524), quinn-udp 0.5.15 (-0538), rustls 0.23.45 (-0346 to -0349), rustls-webpki 0.103.15 (-0382), tokio 1.53.1 (-0386). `lab/Cargo.lock` had the root's five, now closed.

**npm**: the product ships no npm runtime dependency (`dist/session.js` is bundled by esbuild); `--omit=dev` and the full audit both report 0 at `972b5fe3b`.

**Not audited by any tool here** (a gap, named): the C and C++ decoders built from pins. The page's OpenJPH is 0.33.0 (`client/decode/wasm/build/pins.sh`): PR 425's CVE fix is in, merged through `claude/unified` (`d45800d51`). The ingest's coders (`ingest/tools.sh`) are still OpenJPH 0.31.0; their decoder runs only on the bytes the ingest has just coded (`ingest/coded-frames/decode.cpp`, the check in `ingest.py`), never on received bytes, and PR 425 left the encoder bump as a separate call because it moves the stored codestreams' identity. dav1d 1.5.4, libaom 3.15.1 and xxHash have no advisory feed here; the deploy images' Debian and nginx packages are not scanned.

**Mutants** (each run of `scripts/dep_audit.py`, exit status as expected): M1 the tip's locks: exit 1, 5 SHIPPED. M2 `anyhow` moved to 1.0.0 in `lab/Cargo.lock`: exit 1, DRIFT. M3 a local advisory database (`~/.cargo/audit.toml`, `fetch = false`) with fake advisories on tokio 1.53.3 (shipped), sha2 (0.11.0 shipped, 0.10.9 not) and rcgen (dev only): exit 1, tokio and sha2 0.11.0 SHIPPED, sha2 0.10.9 and rcgen *lab or dev only*. M5 rcgen's alone: exit 0. M6 `shipped()` made to return nothing, with M3's database: exit 0, so M3 kills it. M7 lodash 4.17.20 as a runtime dependency of the transport client: exit 1, SHIPPED. M8 the same as a dev dependency: exit 0, *build tool*.

**Fixtures and limits**: no fixture; one container, Linux x86-64; the RustSec database and npm registry as of 2026-12-06; reach judged by reading the call sites at `972b5fe3b`, not by a dynamic test; Apple, BSD and Windows builds not built.
