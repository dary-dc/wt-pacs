# V0-README-RUN

state: done
by: promo-V0-README-RUN
target: `origin/claude/release-v0` `77ee2a51e`, `README.md` followed from a fresh clone
(`git clone --branch claude/release-v0`) in a scratch directory under `wt-pacs-promo/`

## Host and its limits

Fedora, Rust 1.97, Python 3.15, docker and podman present; **no `openssl`, no `node`, no `nginx`, no `go`** on PATH.
So §Quick start steps 1 (the client builds need node), 2 (`gen_dev_cert.sh` needs openssl: exit 127) and 5 (the gate)
could not run here; those are missing prerequisites the README lists, not README faults. No browser step run.

## Steps run

* Step 2 with the `rust` image's openssl (`OPENSSL="podman run ... rust openssl"`, as §Demo's no-install block does):
  a P-256 pair and `client/dev-transport.json` naming `https://127.0.0.1:4433/`.
* Step 3: `cargo run -p pack-series ...` wrote `us_cine_smoke.sbnd` (3 frames, 151 bytes) and `git status --short`
  was empty after it: "packing it again writes the same bytes" holds.

* Step 4: `cargo build -j 2 --release -p series-server` finished (1 min 17 s, one warning: F4); the server started on
  the smoke bundle (`frames=3`, `read_ring=available`, `bind=[::] dual-stack`); the static host answered 200 on `/`,
  `/harness/`, `/harness/cell.html`, `/harness/shell.js`, `/series/metadata`, `/wt/dev-transport.json`, the last with
  the server's hash. No browser here, so no `run_end` line read.
* Every relative link in `README.md` resolves; of the code paths it names in backticks, only generated ones
  (`client/dev-transport.json`, `ingest/.build`) and the archived `lab/transport/` are absent, as the text says.

## Findings

### F1 (minor) — the order of the two terminals breaks the page once the dev certificate is in its last day

`README.md` §Quick start step 4 and §The viewer on a DICOM series start `series-server` in Terminal 1, then
`server/dev-server.py` in Terminal 2. `server/dev-server.py:157-159` runs `gen_dev_cert.sh --if-needed` at start
when `--transport` is not given, which re-mints `server/dev-cert/{cert,key}.pem` and rewrites
`client/dev-transport.json` when the certificate ends within a day (`server/scripts/gen_dev_cert.sh:10-12`). The
server already loaded the old pair (`server/src/transport/server.rs:91-94`) and never reloads it.

Trace: step 2 on day 0 (valid 10 days); on day 9+, follow step 4 as written: the server serves the old leaf, the
static host renews, the page reads `/wt/dev-transport.json` with the new `cert_sha256`, pins it, and the
WebTransport handshake fails against the old leaf. The README's §The viewer on a DICOM series even says the static
host "makes the dev certificate when it is missing or ends within a day" without saying to start it first. Same
trace with the certificate missing in that section: the server exits on "load TLS identity", the static host then
makes it. `scripts/demo-pair.sh:21` does it right (renews before any server starts) and the README says so for §Demo.
Verified by a run of the binaries built from the clone, through the `--if-needed` branch's other input (a missing
`cert.pem` takes the same path as one ending within a day; the 10-day certificate cannot be aged here): the server
started on certificate A and printed `cert_sha256=c45afa15...08ef`; `cert.pem` removed; the static host started as
step 4 has it; `/wt/dev-transport.json` then served `cert_sha256: 70d9fbf5...72e6`, so the page pins a hash the
running server does not present. No browser here to show the failed handshake itself. Fix direction for the coordinator: start the static host first, or run
`./server/scripts/gen_dev_cert.sh --if-needed` before Terminal 1.

### F2 (minor, front door) — §The viewer on an Android phone, steps 3 and 3b: every session refused 403 by the origin check

`README.md` §The viewer on an Android phone, step 3 (and 3b) has the phone load the page through `adb reverse` at
`http://127.0.0.1:8765` (step 4) while `target/phone-transport.json` makes it dial `https://$LAPTOP_IP:4433/`, and
starts `target/release/series-server` with no `--allow-origin`. With an empty list the server admits a page only when
its `Origin` host is the host dialled (`server/src/transport/origin.rs`, `Origins::new(&[])`; the test
`by_default_a_page_on_the_dialled_host_is_admitted` refuses `http://localhost:8765` dialling `127.0.0.1:4433`, the same
shape). Inputs: `Origin: http://127.0.0.1:8765`, authority `192.168.42.x:4433` -> refused, 403; the status line stays
at `received 0`, and the step-4 troubleshooting (tcpdump: "packets but no session, the firewall or the server")
points away from the cause. ENDPOINT-ORIGIN-FIX fixed this for `scripts/demo-pair.sh:35-36` (lists the page's
origins whenever `DIAL` differs from `BIND`) and §Demo's phone block, which goes through it; the hand-run steps 3/3b,
which do not go through it, were left as before. The refusal reaches the browser at `server/src/transport/server.rs:340`
(WebTransport) and `websocket.rs:142-146` (403). Verified by a failing test on the scratch clone: one row,
`(Some("http://127.0.0.1:8765"), "192.168.42.10:4433", true)`, added to `by_default_a_page_on_the_dialled_host_is_admitted`
(`server/src/transport/origin.rs`), `cargo test -p series-server --lib origin`: "assertion failed:
Some("http://127.0.0.1:8765") dialling 192.168.42.10:4433", 3 passed 1 failed, so `admit` returns false for the phone's
page. Not run on a phone. Fix direction: `--allow-origin http://127.0.0.1:8765 --allow-origin http://localhost:8765`
on each server line of steps 3 and 3b, or point the section at `DIAL=$LAPTOP_IP scripts/demo-pair.sh`.

Step 7's lab server lines (`target/levers/release/series-server --port 4433 ...`) carry the same omission.

### F3 (nit) — "the URL the static host prints" is not the cell's URL

§Quick start: "A cell over the downloader: `http://127.0.0.1:8765/harness/cell.html?autorun=1`, the URL the static
host prints". Run: the static host printed `port=8765 http://127.0.0.1:8765/ series=us_cine_smoke`
(`server/dev-server.py:183`), the viewer's root. Verified by running step 4.

### F4 (nit) — step 4's build warns that an API it uses is unsound

`cargo build --release -p series-server` prints: "use of deprecated associated function
`tokio::io::unix::AsyncFd::<T>::with_interest`: unsound due to lack of I/O safety; use
`AsyncFd::register_with_interest` instead" at `server/src/media/uring_reader.rs:41`. Checked for a real bug: the
`AsyncFd<RawFd>` field is declared before `ring` (`uring_reader.rs:24-26`, with a comment saying why), so it leaves the
reactor before the ring's fd closes; no use-after-close traced. What remains is the first thing a reader of the
README sees from the build, and a deprecated call a later tokio may remove. Verified by the build log.

### F5 (nit) — two counts of `--quick`'s absence checks

`CLAUDE.md` §Before pushing: "`--quick` skip the two absence checks"; `README.md` step 5 and `scripts/gate.sh:357`:
"the three absence checks". Docs only.

## Not run

Every step needing node or a browser (§Quick start 1 and 5, the cell's `run_end`, `cellcheck.sh`, `demo-check.mjs`),
the decoders' docker rebuild, `ingest/tools.sh` and §The viewer on a DICOM series (no DICOM fixture used),
`demo-series.sh`, everything on a phone, nginx and Go. The whole of `README.md` was read; findings past §Quick
start come from reading against the code (F2 by a failing test). No blocker: F1 and F2 break hand-run paths that
§Demo's `scripts/demo-pair.sh` already does right.

heartbeat: 2026-12-07 23:46 UTC, done; scratch clone removed
