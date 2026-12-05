state: done
started: 2026-12-05 23:46 UTC
heartbeat: 2026-12-05 23:52 UTC
by: Fd2ftN3C
outputs: findings in this file, from claude/native-off 3919e7d04 (draft PR 496 into claude/release-2026-12-04); no blocker; not merged
## Resume
Done 2026-12-05 23:52 UTC. Nothing left to resume.

## Findings

Read blind from `claude/native-off` 3919e7d04 against its base abc59e2c7: the three commits, 10 files, +65 -32. Every check below ran
in one cloud container (4 vCPUs, the branch's toolchain), on loopback, with the server's 1-frame test fixture and the native crate's
committed bundle. Nothing on the frame path changed, so nothing was timed.

* **The default server's ALPN list: `h3` alone** (*read and measured*). `build_endpoint` pushes `NATIVE_ALPN` only under
  `config.raw_quic`, which clap defaults to false; `series-server --help` lists `--raw-quic` with that default, in the debug build and
  in the image. `the_default_server_refuses_the_native_alpn` passes: a client offering only `wt-pacs/1` is closed in the handshake
  with 0x178. Nothing under `deploy/` passes the flag (`server-start.sh`, `compose.yml`, `compose.host.yml`: 0 matches).
* **The native suite with the flag**: `cargo test -p native-client` 16 passed, 1 ignored (its existing ignore). `cargo test -p
  series-server` 154 + 7 + 1 passed. Both crates' tests compile with `--features lab-levers` too.
* **A plain `cargo build` without the crate**: exit 0, and no `native_client` artifact in `target/debug/deps`. `cargo metadata`'s
  `workspace_default_members` holds 12 crates, `native-client` not among them; the gate's native steps all name `-p native-client`.
* **The image's build**: `deploy/Containerfile --target server` built to its end (image 132 MB), `--locked`, with `client/native` still
  copied for the workspace to resolve. Here it needed `REGISTRY=mirror.gcr.io/library` (Docker Hub answered 429) and the container's
  proxy CA as the `build_ca` secret the file already reads; neither is a change to the branch.
* **Mutants re-run, each killed**:
  1. the ALPN always offered (the parent's line): `the_default_server_refuses_the_native_alpn` fails; the five raw tests still pass.
  2. the ALPN never offered: 2 server tests fail (`a_raw_session_closed_before_its_control_stream_ends_cleanly`,
     `under_root_a_raw_session_is_refused_as_a_bad_series_name`) and 2 native tests (`the_native_client_gets_webtransports_bytes`,
     `an_unknown_alpn_is_refused_in_the_handshake`), as the author reported.
  3. (added here) `--raw-quic` dropped from the native crate's test server: the same 2 native tests fail, so the flag in that file is
     load-bearing, not decoration.
* **Docs**: WIRE.md, glossary, ARCHITECTURE.md's diagram, deploy/README.md, native/README.md and lines/native.md say the same thing in
  place; comment budget ok on the tip.

**No blocker.** Minor, for whoever next touches the native path (none needs a row now):

* m1: `lab/window-harness`'s `cold_fill --arm raw` dials `wt-pacs/1`; its usage line and the harness README do not say the server it
  dials needs `--raw-quic` now. One clause in the usage line would save the next reader a 0x178.
* m2: `lab/native-window/run.py` loads `lab/native-fill/run.py`, absent on this branch (the author noted it; it predates the branch).
  Whoever restores it adds `--raw-quic` to the server that script starts.
* Not run: `scripts/gate.sh` whole (the author's `--quick` on 57641a9e0 stands; the tip adds a doc line only), the native window check
  (lavapipe, Xvfb), any phone or real link.

**For the owner, in plain words.** I checked the change that stops your server from answering in the paused native client's private
protocol unless you ask it to. A normal server now speaks only the browser's protocol: I confirmed it by test and by breaking the code
three ways on purpose (each break was caught by a test). A plain build no longer compiles the native client, and the deployment image
still builds. Nothing a browser or phone does changes. Two small lab notes for later, nothing blocking: the bench tool that times the
native client should say it needs the new flag.
