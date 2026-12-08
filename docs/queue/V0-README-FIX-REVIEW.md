# V0-README-FIX-REVIEW

state: done
started: 2026-12-08 17:17 UTC
heartbeat: 2026-12-08 17:19 UTC (done)
by: zfedbxgh
outputs: findings here. Read `claude/v0-readme-fix` at `5b5ced4d6` (README.md at `1dc51f2fa`) against `claude/release-v0`
`77ee2a51e`, its merge base. Nothing pushed to the branch: no blocker.
## Resume
Done. RELEASE-V0-GATHER-3 may merge `claude/v0-readme-fix` at `5b5ced4d6`.
## Result

**No blocker.** The diff is `README.md` (15 lines) and `docs/lines/release.md` (one dated clause). Each fix checked at its source:

* **F1 closed.** Every hand-run server start that did not already renew first now does: §Quick start step 4 and §The viewer
  on a DICOM series run `./server/scripts/gen_dev_cert.sh --if-needed` before Terminal 1 (the Android steps 3 and 3b already
  did). The later server lines (§Quick start's c512 line, the DICOM pair's 4434 server) follow a renewal in the same section.
  *Measured* here (`openssl` of this container, a scratch worktree of `5b5ced4d6`): `--if-needed` on a valid pair exits 0 and
  changes nothing; with `cert.pem` removed it makes a new pair and `client/dev-transport.json` names the new hash. The
  dropped DICOM line ("it makes the dev certificate when it is missing or ends within a day") is still true of
  `server/dev-server.py:157-159` but no longer needed; dropping it is right.
* **F2 closed.** All five hand-run server lines toward the phone (steps 3, 3b twice, 7, and the pair sentence of 7) carry
  `--allow-origin http://127.0.0.1:8765`, the origin step 4 opens. Source: `server/src/transport/origin.rs` `Origins::Listed`
  compares the whole origin ignoring case, whatever the dialled host; the flag is not behind `lab-levers`
  (`server/src/transport/server.rs:70-72`), so step 7's lab build takes it; `parse_origin` accepts it (no path, not a
  default port). `cargo test -p series-server --lib origin`: 4 passed, *measured*, on this container. Step 4's
  troubleshooting names the 403; the link `docs/WIRE.md` §Which pages may dial resolves.
* **F3 closed**; **F4** rightly left (a code change); **F5** already true.

Nits, none blocking: (n1) a phone page opened as `http://localhost:8765` would still be refused; the README only ever says
`127.0.0.1`, so listing one origin is consistent (V0-README-RUN offered both). (n2) F2's fix is checked through the WebSocket
carrier and the unit test, not over WebTransport on a phone (the author says so). (n3) F4 (the deprecated
`AsyncFd::with_interest`) has no row; the coordinator's to queue or drop.

Fixtures and limits: a README review; no browser, no phone, no server run against a page here; the gate not rerun (README
only; the author's `--quick` was green at `5b5ced4d6`, and RELEASE-V0-GATHER-3 runs the whole gate on the merged tree).

**For the owner, in plain words.** The README fix does what it says and nothing else. Two recipes failed as written: the
server could start on a certificate the page no longer trusted, and the phone's page was refused by the server's new rule
on which pages may connect. Both now work on paper and in the checks run here; nobody has yet tried the phone steps on a
phone since the change. No decision is asked.
