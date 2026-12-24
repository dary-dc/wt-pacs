# RELEASE-GATHER-4-REVIEW: findings (2026-12-24, blind)

Reviewed: `claude/release-gather-4` at `407396ba9` (draft PR 782 into `claude/release-v0`). This session wrote none of it.

## Each parent's diff against the merge

| Merge | Parents (named in the brief: yes) | `git show --remerge-diff` (answer vs. the automatic merge) |
|---|---|---|
| `b7ac7fcf7` | `30c3a4c3f`, `0017a976d` (772) | `docs/lines/release.md` only: gather-3's emulator bullet and 772's shorter demo-deploy line kept, 772's stale #679 bullet dropped as gather-3 had dropped it |
| `f28f488eb` | `b7ac7fcf7`, `a67b04bda` (774) | `downloader.test.mjs`'s summary line: the union of both sides' clauses (3 + 3 added, none lost, recomputed by set difference); `docs/client/design.md`: both Decided rows kept |
| `df8b681a9` | `f28f488eb`, `8f83250c5` (779) | empty: no conflict, nothing added |
| `5217a5f40` | `df8b681a9`, `a17b37ca1` (781) | `docs/WIRE.md`: 779's paragraph with its last sentence replaced by 781's measured nginx sentence (781 only added that sentence against its base `f893d7743`); `docs/lines/transport.md`: date line and PR rows joined |
| `ecb34a5f1` | `5217a5f40`, `b60715f14` (773) | `docs/lines/client.md`; then reverted whole by `48a0da6f0` |

Per file, outside the conflicted files: the fix side's diff from the merge base equals `git diff <first parent> <merge>` (patch-id), and the base side's equals `git diff <second parent> <merge>`. Nothing lost, nothing added.
773's revert is complete: `git diff 5217a5f40 48a0da6f0` holds only `b0faea90a`'s and `f220283cf`'s docs edits. The commits after the merges touch `docs/` only, as claimed (line-doc trims, two citations at their commits, both verified on their branches).

## Claims rerun (this container)

* Server: `cargo test` at `407396ba9`, all green (164 + 13). 779's mutant redone (listener's `TCP_USER_TIMEOUT` not set): `an_accepted_websocket_socket_carries_the_user_timeout` red.
* Client: `downloader.test.mjs` green. 774's three mutants redone (the old `frameIndex === to` trigger; `owes` dropped; `owed` dropped): each red.
* 774 with the switch fix (theory, read): `fillHandlers` drops a frame of a retired `epoch`, `retire` bumps it; holds as PR 782 says.
* CI read: gate (product) and deploy green at `407396ba9`; gate (lab) at `fceb14a2f`; gate (native) green at `df8b681a9`, and no native-part path changes after it.
* The vanished-reader rows (`docs/queue/RELEASE-GATHER-4/rows/`) recomputed: the shipped `keepalive` arm 11.5–13.1 s idle, 29.8–30.5 s mid-fill; `before` 16 of 16 held; direct 29.4–31.0 s (both orders). As the result says.
* A scratch `--no-ff` merge onto `claude/release-v0` `f893d7743` is clean (that tip is already an ancestor); every line doc within 12 288 bytes.
* Not rerun: 772's receiver and its `unread` mutant (`lab/visit-report/receiver.sh` needs nginx; none here, none installed). The deploy job's kept / not-kept checks are green.

## Findings (no blocker)

* **m1** (wording, PR 782's Checked and the row's result): gate (native) is cited as green on `1f0408822`, "the same server code". It is not the same: the run branch carries the measurement branch's server code (`--ack-every` lab lever, `set_congestion` on the WebSocket listener), native-client changes and `send_timeout 30s` in `deploy/nginx/websocket.conf`. The numbers stand, because the shipped `keepalive` arm strips `send_timeout` and the timeouts under test are the gather's. The right citation is gate (native) green at `df8b681a9` on the gather branch itself.
* **m2** (test gap, pre-existing in 781): nothing in the gathered tree reads `so_keepalive=20s:5s:2` back. The check that does (`readings.test.mjs`) lives only on the run branch. Not this gather's to add.

Verdict: ready to merge: `claude/release-gather-4`, `407396ba9` (not merged: the owner's word).
