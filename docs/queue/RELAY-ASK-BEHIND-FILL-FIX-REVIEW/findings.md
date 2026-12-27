# RELAY-ASK-BEHIND-FILL-FIX-REVIEW: findings (2026-12-27, blind: this session wrote none of the work)

Reviewed: `claude/relay-forward-as-read` at `6d57653c3` (PR 1017, draft, into `claude/relay-first-picture`), against the fix
row's brief and plan (option (1)) and `RELAY-FORWARD-AS-READ-REVIEW/findings.md` B1, m1.

**Verdict: no blocker. Ready to merge: `claude/relay-forward-as-read`, `6d57653c3`.** Two minors, neither needs a fix row
(this file's rule: one row gathers minors).

## What was checked

*Fixtures:* this cloud container, loopback only, the crate's own QUIC server and page in `tests` (`through_the_relay`);
behaviour and order only, no time quoted. Every variant ran in 3 rounds in a seeded shuffled order on the same machine
(`mutants.txt`, one line per test per variant per round).

1. **Scope.** Outside `docs/`, the change from `1f27e25e1` touches only `lab/loopback-relay/src/lib.rs`. `forward_whole`
   and `read_envelope` hold the parent's whole read (`43775fe409`): the envelope is read whole, then sent in 64 KiB messages
   while holding the page's socket. The parent sent through a single writer task; here a lock does that job. Clippy shows
   the same two warnings as on `1f27e25e1` (lines 132 and 149, older code), and `cargo fmt --check` is clean. The comment
   budget is over only in `lab/viewer-shell/serve.sh`, which this change does not touch. Merged `--no-ff` in a scratch tree
   onto `origin/claude/relay-first-picture`: no conflict, and every line doc is within 12 288 bytes (`app.md` 10 671).
   Run 52038967489 is at `758d420109`, success. No CI gate runs on a PR into this base, and `scripts/gate.sh` was not run
   here (the fix row's log shows the container has no wasm-pack).
2. **The ask-first test** (`an_ask_landing_whole_during_a_fill_reaches_the_page_first`): passes on the tip 3/3. It fails
   3/3 on `1f27e25e1`'s code with the tip's tests, and 3/3 on each of two mutants: `as_it_lands = opening` (every stream
   as it lands) and `!take(...)` (inverted). The mutant "the opening is also read whole" fails the two earlier tests 3/3,
   which confirms what the fix row reported.
3. **Order under several streams and FoD** (`probe.rs`, added to the tests module for this review only; all pass 3/3 on the tip):
   * a FoD message landing while a later fill is mid-envelope reaches the page before that fill. It fails on `1f27e25e1`.
     This is m1 answered.
   * Two fills mid-envelope, then an ask whole, then a FoD message, then the second fill ends, then the first. The page
     gets the opening, the ask, the FoD message, the second fill, the first fill, each whole. It fails on `1f27e25e1`.
   * An ask and a FoD message landing while the *opening* is mid-envelope wait for its last byte and do not cut into it.
     This is the once-per-session cost the evidence's corrected *Limit* names, now *measured* as behaviour.
   * A second envelope on the opening's own stream is read whole, so an ask on another stream passes it. It fails on
     `1f27e25e1`.
   * Two later envelopes that land whole at the same moment each reach the page whole (see m1).
4. **Rerun 3's rows recomputed** from `docs/app/evidence/relay-first-picture/run-52038967489/`. Every number in §Rerun 3's
   table matches:
   * the tail: 8, 12, 36, 10 (`first-picture.jsonl` last byte less relay frame read);
   * the relay's last read to its send: 0 ×4;
   * frame 1 whole after frame 0's send: 86, 130, 80, 85 (`relay.log`);
   * dial to the last byte, (a) − (b): +202, −182, +161, +160, mean +85;
   * the first picture, (a) − (b): −117, −320, −76, +143;
   * the fill: `visit.json` `fillMs` 4.22/4.63, 4.43/5.03, 4.10/4.55, 4.53/4.52 s.

   All 8 visits were counted, each received 56 frames and all 56 were exact. The arms ran in the seeded order (own first
   in rounds 1, 3 and 4, relay first in round 2). In all four relay logs the order of "to the page" equals the order of
   "from the server", ascending. In round 3 nothing went to the page between frame 0's send (.874) and frame 1's whole
   read (.954), so the *derived* placement of the 36 ms outside the relay holds. The check "under 25 ms in every visit"
   is refuted in round 3, and the evidence says so plainly.
5. **The simpler form looked for.** The alternative is to accept the first stream before the loop and spawn it with its
   own path. That form has the same behaviour, more lines and no simpler reading. Option (2) would make the relay read
   the asks it passes on, and nothing measured needs it. The form taken is the simplest that gives the behaviour.

## m1 (minor, a test gap): nothing guards `forward_whole` holding the socket for the whole envelope

A mutant that takes the lock once per 64 KiB message (and yields between messages) passes all four crate tests 3/3. The
probe `probe_two_whole_fills_at_once_never_interleave` fails on it 2/2 and passes on the tip 2/2: two later envelopes
land whole at once and must reach the page whole, one after the other. The code is right today. Without that test, a
later edit could interleave two frames on the page, and no test would catch it.

## m2 (minor, wording): `docs/app/evidence/relay-first-picture.md` §The change names `forward_envelope`

That function is now `forward_as_it_lands`. The paragraph is dated as describing reruns 1 and 2, so it reads as history,
but a reader looking for the name in the code will not find it.

## Not a finding

Rerun 3 refutes the fix row's own check: the page's tail was 36 ms in one visit. The *derived* cause is the web view,
not the relay, and the evidence states its action: the relay's share is 0 ms, and `ws-session.js` is named as the next
segment to trace if it matters.
