# V0-README-FIX

state: done
started: 2026-12-08 16:36 UTC
heartbeat: 2026-12-08 17:01 UTC (done)
by: HKJPLJZn
outputs: claude/v0-readme-fix 5b5ced4d6 (README.md at 1dc51f2fa, docs/lines/release.md), from claude/release-v0 77ee2a51e
## Resume
Done. Nothing left; V0-README-FIX-REVIEW is due. No PR: the row names none; RELEASE-V0-GATHER-3 merges the branch after its review.
## Result
Branch `claude/v0-readme-fix` from `claude/release-v0` `77ee2a51e`: `README.md` at `1dc51f2fa`, `docs/lines/release.md` at `5b5ced4d6`. Not merged.

* **F1**, the certificate's last day: §Quick start step 4 and §The viewer on a DICOM series now run
  `./server/scripts/gen_dev_cert.sh --if-needed` before Terminal 1; the DICOM section's line saying the static host makes the
  certificate is dropped. *Measured*: certificate removed, the steps as now written, the server's `cert_sha256` equals the one
  `/wt/dev-transport.json` serves (`44a22c49...`).
* **F2**, the phone's 403: every hand-run server in §The viewer on an Android phone, steps 3, 3b and 7 (and the pair's
  sentence), carries `--allow-origin http://127.0.0.1:8765`, with one sentence and a link to `docs/WIRE.md` §Which pages may dial;
  step 4's troubleshooting names the refusal. *Measured* through the WebSocket carrier, which runs the same origin check
  (`--websocket`, an upgrade with `Origin: http://127.0.0.1:8765` to the container's non-loopback address): 403 without the
  flag, 101 with it, the refusal logged as `session refused: origin not allowed`. Not run on a phone, nor over WebTransport.
* **F3**: the cell's URL is "on the port the static host prints".
* **F4** (the deprecated `AsyncFd::with_interest` in `server/src/media/uring_reader.rs`) left: a code change, not a one-line
  README fix; it stays a finding. **F5** already true: `CLAUDE.md` says "three absence checks" on `claude/release-v0`.
* Gate: `scripts/gate.sh --quick` **OK in 716 s** on `5b5ced4d6` (one cloud container, 4 cores), after fetching this
  container's missing prerequisites (decoder vendor, xxh3 reference, ingest's Python requirements); skips: the ingest builds,
  cargo-audit, nginx's web-host check, lavapipe/GL, the fetched stacks, and `--quick`'s rebuild and absence checks.

**For the owner, in plain words.** Two of the README's hand-run recipes did not work as written. First, the static host renews
the 10-day development certificate when it is in its last day, but the WebTransport server had already been started on the old
one and never reloads it, so the page pinned a hash the server did not present and the connection failed; the README now renews
the certificate before starting the server. Second, the phone steps load the page from `http://127.0.0.1:8765` (through the
USB cable) but dial the laptop's network address, and the server's new origin check refuses a page from a different host unless
it is listed; every server line in those steps now lists it. Nothing in the product changed; no decision is asked.
