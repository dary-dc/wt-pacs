# DATA-CHANNEL-SWITCH-REVIEW: findings (2026-12-23)

Blind review of draft PR 713, `claude/data-channel-switch` at `92de2c1c5` (into `claude/release-v0`), the page
`docs/transport/evidence/data-channel-switch.md`, by §Reviews of `docs/queue-measure-2026-12-22.md`, with an advocate for
the WebTransport re-dial. The reviewer wrote none of the work. Nothing on the branch was changed.

**Verdict: no blocker. Ready to merge: `claude/data-channel-switch`, `92de2c1c5`.**

## Checks

| check | result |
| --- | --- |
| page before the first counted run | holds. Page at `a6ba864bc` (05:08:50Z); run 51254030398 created 05:12:48Z at `486fd6cf3`, the workflow's only run (`total_count` 1). The page's diff `a6ba864bc..486fd6cf3`: a link made a path, `signal.py` renamed `signalling.py`, one clause on the rig's provenance; no decision, arm, count or prediction moved |
| rows are the run's | holds. Artifact 17632010641 downloaded: 21 of 22 committed files byte-equal; `server.log` equal once its colour codes are stripped; `peer-browser.log` differs in one line, the runner's address masked (`10.1.0.x`), as the page says; `run.txt` is the session's note |
| numbers recomputed (*derived*, from `handover.jsonl`, `summary.txt`, `peer.jsonl`) | `kept` 20 of 20, `died` 20 of 20, one re-dial each, 0 failures, 60 of 60 frames `i` = 0..59 in every channel round, 6 144 000 bytes; channel `open` once and `closing`/`close` once (the page's own close) a round; ICE `connected` once, never `disconnected` on the page; offers 4 to 7 a round (55); restarts a drop 6 to 10, a return 2 or 3; first new pair 0.41 to 0.95 s after the drop; round 0's order (`none` 0.2 s, `cellular` 0.5 s, pair 0.63 s, frame 1.03 s) as written. Least/most of every wait column hold. The middles do not: M1 |
| claim inside the fixtures | holds: behaviour only, one `android-36` image, Chromium 162 against a Chrome 158 peer, signalling over `adb reverse` (labelled as favouring the channel), the emulator's NAT (sourced to `emulator-network-switch.md`:50, :110), Safari, iOS and a server's ICE agent out. The quotes at `candidate-discovery.md`:165, :192 found |
| nothing outside the brief | holds: `lab/`, `docs/` and one new workflow only; no product file. The workflow: `push` to its own branch, `permissions: contents: read`, no secret, actions pinned by commit |
| lab code | `handover_test.py` 49, `emulator_networks_test.py` 14, `signalling_test.py` 3 pass. Mutants of `handover.py` redone: `closed` never reported, `closing` dropped, the seed ignored, events after `done` kept: each killed. One survives: M2 |
| merged tree | `claude/release-v0` `d38be878b` (the PR's merge base) + the branch, `--no-ff`: clean; every line doc within 12 288 bytes; comment budget ok; links: the same 3 unresolved as `claude/release-v0` alone, none from the branch |
| gate | not run: `scripts/gate.sh --quick --no-browser` stops at its prerequisites in this container as in the author's (`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing; `gate.log` beside this file). No CI run exists at `92de2c1c5` (the emulator workflow ignores `docs/**`). The branch touches no file the gate's build or server steps read: m1 |

## The advocate for the WebTransport re-dial

* **The `built` arm is at its best** on this rig: one dial a switch, no frame failed, its longest wait 13 to 74 ms. Nothing
  in the page holds it back; it is the same client and rig as the no-cellular run (prediction 1 held as there).
* **The comparison of waits flatters the re-dial here and will not on a phone** (*theory*): the server's path RTT on this
  rig is 1.5 to 1.7 ms (`path.jsonl` `min_rtt_us`, least and middle), so a dial costs almost nothing, while the channel's
  drop wait looks timer-bound (the page's own *theory*: SCTP's resend). On cellular a dial grows with `R`; a timer does not
  shrink. Neither direction is measured. The page already sends H to a phone cell, and claims no reader's wait: holds.
  For the cell's plan (the coordinator's): read both arms' longest wait at each switch, not only `kept`.
* **What `kept` bought here**: nothing a reader saw. The re-dial lost no frame either. The page says so in its verdict
  and its plain-prose paragraph: holds.

## Findings

* **M1 (minor, a doc's numbers; to the minors' gathering row).** "Middle of 10" is the sixth sorted value, not the median.
  The channel's drop column reads 1 313 ms; the ten are 44, 57, 69, 318, 463 | 1 313, 2 840, 2 858, 3 260, 3 261, a median
  of 888 ms, split into two groups of five. Also the channel's return (93; median 91) and WebTransport's return (26; 25.5).
  The result's "middle of 10, 1 313 ms" and the owner's "typically waited about a second longer" should read: at half the
  drops the channel's frame waited under 0.5 s, at the other half 1.3 to 3.3 s; the re-dial's 13 to 31 ms.
* **M2 (major for the phone cell, no effect on this run).** `channel_verdict` counts a switch's lost bytes by a failure's
  `at`, not its `askedAt`, though the page defines them as "frames asked in the span that never arrived whole". The page
  fails an unanswered frame only after its last ask (`not answered`), so a frame asked just after the drop and never
  answered is counted at the return. Shown on a synthetic row: a frame asked at 1.5 s (drop at 1.0 s, return at 13 s),
  failed at 61 s, gives `mobile 0`, `wifi 102400`. The mutant `f["at"]` -> `f["askedAt"]` survives the tests. This run had
  0 failures in 600 frames, so no figure moves. *Action:* the one-line change (the span by `askedAt`, with the in-flight
  window the waits use) and a test that fails on `92de2c1c5` are owed before the phone cell's rows are read with this
  verdict; the coordinator places it with the cell.
* **m1.** The gate owed on a machine that has the WASM build (CI's on the merge, or the release's).
* **n1.** The line doc drops the sentence on the emulator pilot (#617, still open); #617 stays in the line doc's PR list
  (`docs/lines/transport.md`:101), so nothing in flight is lost.
