state: done
started: 2026-12-05 22:47 UTC
heartbeat: 2026-12-05 23:09 UTC
by: PcMG48hy
outputs: claude/native-off at 3919e7d04 (gate on 57641a9e0; the last commit is the line doc alone) (from claude/release-2026-12-04 at abc59e2c7); draft PR 496 into claude/release-2026-12-04; not merged
## Resume
Done 2026-12-05 23:09 UTC. Nothing left to resume; NATIVE-OFF-REVIEW is due.

## Result

1. **The server offers `wt-pacs/1` only under `--raw-quic`** (off by default). Without the flag, a client offering only that ALPN is
   refused in the handshake with `no_application_protocol`, 0x178. The routing is unchanged: if the ALPN is not offered, TLS never picks it.
2. **`client/native` is out of `default-members`**: a bare `cargo build` or `cargo test` leaves it out, and `-p native-client` builds it
   (the gate's four native steps already use it). The image still copies the crate, which the workspace needs to resolve.
3. **Callers that start a server for a native client pass the flag**: the crate's test server and `client/paint/window.mjs`.
4. **Tests**: a new one, `the_default_server_refuses_the_native_alpn`. The two raw-session server tests set the flag and share a
   `dial_raw` helper. **Mutants**, each killed: with the ALPN always offered (the parent), the new test fails; with it never offered,
   2 server tests and 2 native tests fail.
5. **Gate**: `scripts/gate.sh --quick` OK, 539 s, on `57641a9e0`. Skipped by name: everything that needs the ingest build, lavapipe, Xvfb or
   nginx, so the native window check, and with it `window.mjs`'s flag, was read and not run. The image build was not run either (no container runtime).
6. **Docs updated in place**: WIRE.md §The raw QUIC mapping, native/README.md (status and §8.1), glossary, ARCHITECTURE.md's diagram,
   deploy/README.md, lines/native.md.
7. **Fixtures and limits**: the server's 1-frame test fixture and the native crate's committed bundle, on loopback in one cloud container.
   Nothing on the frame path changed, so no timing was run. Seen in passing: `lab/native-window/run.py` loads `lab/native-fill/run.py`,
   which is not on this branch. Left as it is.

**For the owner, in plain words.** Your server answered on its one port in two protocols: the browser's (WebTransport over HTTP/3)
and the native client's simpler one (`wt-pacs/1`). The native client is paused and nothing shipped uses it. Even so, every deployed
server still answered in it, which left one more way in from the internet open. Now the server answers only in the browser's protocol
unless it is started with `--raw-quic`. The native client's tests start it that way. Phones and desktop browsers see no change.
Separately, a plain `cargo build` no longer compiles the native client, so builds no longer spend time on code nobody runs.
`cargo build -p native-client` still builds it. You can overrule the default: turning the native protocol back on is one flag in the deploy's start command.
