# HTTP3-SWITCH-EMULATED-REVIEW: findings

Reviewed 2026-12-22 by a session that wrote none of the work: PR 628, `claude/http3-switch-emulated` at `d54e77984`, into
`claude/emulator-data-off`, against its brief and the plan in `docs/queue/HTTP3-SWITCH-EMULATED.md`, by §Reviews of
`docs/queue-measure-2026-12-22.md`.

## Checked, and held

* **Pre-registered before the first counted run.** The page's commit `5a014bb48` (15:04:54 UTC) is an ancestor of
  `72d573d11`, whose push started run 51090661680 (created 15:05:12 UTC). The page's pre-registered part is unchanged at
  `d54e77984`: the diff from `5a014bb48` only adds §Results and §Verdict. The branch's only other run (51100456294, at
  `2a1357ceb`) is `cancelled`, as the page says.
* **The rows are the run's.** The run's artifact (`http3-switch`, id 17562758127) downloaded and compared byte for byte:
  all 20 committed files equal; `emulator.log` (18 535 B) and an empty `console.jsonl` were not committed.
* **The numbers recompute.** `handover.py summary` at `d54e77984` reproduces `summary-h3.txt` exactly; the tool at
  `72d573d11` reproduces `summary.txt` exactly. An independent reading (this review's own script, not `h3_verdict`:
  the connection that took the round's one request, host clock moved by `clocks.txt`'s 589 ms, each switch's span to the
  next switch or the round's end) gives 20 of 20 `carried` each way, exactly one server-side move per switch (Wi-Fi lost:
  the move 206 to 433 ms after it; Wi-Fi back: 4 104 to 4 775 ms after it), every body 6 144 000 B with no error, at
  least 721 parts after each switch, no move of the round's connection before its first switch, 40 moves in all.
  `h3-path.jsonl`: 20 requests, 2 connections (round 0's, timed out idle; then rounds 1–19 on one), 42 peer rows.
* **Cellular up throughout, and why.** `watch.jsonl`: cellular present in 792 of 793 readings; the one gap (and the id
  change 102 to 117) falls about 3 s before round 11 began, so every Wi-Fi drop found cellular up. `connectivity-after.txt`
  holds the search app's `REQUEST` for `CELLULAR` and its RELEASE/REGISTER pairs at 15:13, 15:17 and 15:26 UTC, as the
  page says; `always-on.txt` reads 0 before and after.
* **Chromium's source quoted verbatim.** Every quote of §Chromium's source fetched at `c3980b7950b4` from
  chromium.googlesource.com and found (two across a line break): `features.cc`, `quic_context.h`,
  `quic_session_pool.cc`, `quic_chromium_client_session.cc`.
* **Code.** `handover_test.py` 26 tests pass. Mutants redone on `h3_verdict`, each caught by a failing test: the
  round's connection read from any peer row instead of its request; the return's span unbounded; `ended` never
  read; an error counted at any time; `parts_after` counting every part; the start slack dropped; no `void` off Wi-Fi.
  An equal-address peer row filtered out survives, correctly (the server writes a row only on change).
  `scripts/comment_budget.sh` passes on the four changed code files. The workflow is new, on this branch's pushes only,
  `contents: read`, actions pinned by commit, no secret. `lab/http3-get` joins `members`, not `default-members`, as the
  other lab crates do. Nothing outside the brief changed: the design line and `switch-event-order.md` question (3) only
  point to the page, the line doc only records the row.
* **The claim stays inside its fixture.** The verdict, the design line and the line doc each say "cellular up
  throughout" or point to the page that does; no time is quoted.
* **No arm below its best for what is claimed.** One arm, `built`; the stand-in server has quinn's transport defaults,
  not series-server's tuning, which the page names and which bears on time, not on whether a move is accepted.

## M1: the drop the phone meets was not exercised (major, not a blocker)

The brief set `mobile_data_always_on` 0 so that, as on the phone, cellular is not up while Wi-Fi is default. The run did
not get that condition: a background app's request kept cellular up, so every Wi-Fi drop found an alternate network
ready and took `MigrateNetworkImmediately`. The path the phone meets, `OnNoNewNetwork`'s 10 s wait (*theory*, by source)
for a cellular network still coming up, was never run. The page says this and scopes its verdict, so nothing on the
branch is wrong; but the decision it feeds (HTTP/3's phone cell) is about that path, and the emulator can show its
behaviour cheaply. **Action:** HTTP3-SWITCH-EMULATED-FIX and its review, appended to the queue file: the same cell with
the cellular request's holder disabled, cellular read down before each drop, pre-registered as a dated section.

## m1: one inference read as a finding

§Results: "The same app's request explains the one return of 20 that `switch-event-order.md` saw not closed." That run's
`connectivity-after.txt` shows the app registering and releasing `CELLULAR` requests (13:55, 14:00 UTC), but nothing
read ties one to that round's window. Label it *theory*, or read the request log against the round's times. In the fix
row.

## Not a finding

The reading tool was changed after the run (`2a1357ceb`). The page discloses it, keeps both summaries, and both
reproduce; the outcomes, which the decision rests on, are the same under either tool and under this review's own reading.
