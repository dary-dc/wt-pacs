# IDLE-SESSION-REDIAL-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/idle-session-redial` at `04ade207c` (PR 814), against its
brief in `docs/queue-measure-2026-12-22.md` and its Result. 2026-12-24. **No blocker.**

## Code (`3b87bcb95`)

* The three removed loops (`lab/{compose,rn,flutter}-app/core/src/lib.rs`) are the same text but for formatting and a
  doc line (diffed); `native_client::view::sessions` is that loop plus one change: after a session ends, the 500 ms
  pause and then `want.wait_for(|w| !w.is_empty())` (returning when the view drops the want), and the network changes
  that came meanwhile drained. The want is `Store::want`, frames not held, in all three cores. Nothing outside the brief
  changed in `client/` or `server/`; `transport.rs` gains only the test helper `serve_with`.
* Simpler form looked for: the brief's (a) is one awaited line; moving the loop once into `native_client` is what lets
  one test cover the three cores, and it removes 86 lines net. None simpler found.
* *Rerun here* (measured; cloud container, `ingest/tools.sh`'s decoders built into a scratch directory with meson 1.6.0
  run from a downloaded wheel on `PATH`, nothing installed): `cargo test -p native-client --features decode -- decode:: view::`
  40 runs of 40 green, no hang (the Result's one hang at 06:36 not seen); `an_idle_viewer_dials_no_new_session` 20 of 20.
* *Mutants redone:* the `wait_for` removed (the old loop): fails, "dialled while idle"; never dialling again after an
  end: fails, the next frame never arrives. Both killed.
* *Gate* (this container, the branch's tip, which is `claude/release-v0`'s tip plus the row, so the merged tree):
  `scripts/gate.sh --parts native,lab` green ([`gate.log`](gate.log)), four checks skipped for tools absent here (netem,
  pydicom, lavapipe, Xvfb); the product part not run (no wasm-pack, not installed by rule). Line docs within 12 288 bytes.

## Measurement (run 51528024948 at `144119210`)

* Protocol `cb8205506` (06:35:20 UTC) is the run commit's parent; the run started 06:36:06 from the push of
  `144119210`, so the page was on the branch before the first counted visit. Its section above *Counted run* is unchanged
  since. The seeded order recomputed (`random.Random(20261224)`): `a a b b b a a a b b b a`, as run.
* Recomputed from `idle/idle.jsonl`: a 151.3, 151.4, 151.5, 151.7, 151.8, 252.1 (median 151.6); b 151.4, 151.5, 151.6,
  201.8, 201.9, 302.8 (median 176.7); a 2 dials and one end at 30.4–30.7 s in every visit, b 1 and none. As the page.
* Server datagrams a visit: medians 1 849 (a) and 1 844 (b) recomputed, b/a 1.00×, **once each connection is given to
  the visit it belongs to in the server log's order** (a: its first session and its ask's; b: its one). See m1.
* Plain visits on a: one connection each, 47 800 / 47 803 / 47 914 datagrams, 56 frames, no "accept control bidi"
  line in `plain/host/server.out`. Pass, as the page says.
* Arm b at its best: keep-alive 10 s under the 30 s idle timeout, applied by the workflow's `sed` and checked by `grep`;
  its session never ended in a visit.
* Scope kept: one emulator, Compose, loopback, behaviour; no time given as a phone's.

## Minors

* **m1.** `idle/sessions.jsonl` groups connections into visits by the time they end, and a session ends on the server
  30 s after its visit, so its per-visit rows are shifted (1-a shows 3 connections, 2-a 1, 5-b and 11-b 2). The page's
  datagram medians are right but cannot be recomputed from that file without this note; one line on the page should say
  how connections were given to visits.
* **m2.** The visit polls for the frame every 50 ms, so the wait cannot show a loopback handshake (the difference the
  protocol predicted, "a few ms, inside the noise"). The tie was the predicted and pre-registered outcome and the page
  names the limit after the run; the protocol should have named the poll before it. It changes no verdict: on loopback
  no instrument could make the handshake a phone's.

## Outside the brief (pre-existing on `claude/release-v0`; action: a fix row appended)

* The desktop window (`client/native/src/window.rs`, feature `window`) dials one session (`dial_bounded(.., 1)`) and runs
  `download` on it in `on_thread`, which ends the process on an error. After the server's idle timeout `download`
  returns `Err("connection lost: timed out")` (*measured* here, scratch test not committed: server idle 300 ms, want
  emptied, `Ok(Err("connection lost: timed out"))` within 3 s). So the window, by reading (not run: it needs a GPU), exits
  about 30 s after its reader last asked for a frame. Appended: `WINDOW-IDLE-SESSION` and its review.

ready to merge: `claude/idle-session-redial`, `04ade207c`
