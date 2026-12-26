# RAW-QUIC-NAMES-SERIES-FIX-REVIEW: findings

*Blind review, 2026-12-26, of `claude/raw-quic-series` at `a2919e4d5` (PR 969, draft, into `claude/release-v0` at
`2c2fc1849`, which the branch contains, so the merged tree is the branch's tip), against
`docs/queue/RAW-QUIC-NAMES-SERIES-REVIEW/findings.md` and the fix's plan. Read only; nothing pushed to the branch.*

## Checked, and holds

* **Nothing else changed.** `git diff --stat 424445bfd a2919e4d5`: `docs/design/raw-quic-series.md` (11+, 7−) and one
  line of `docs/lines/app.md`; one commit; no code. The recommendation, (a) with no server change, is unchanged.
* **B1 closed, on CI's run.** Run 51919153279 on `a2919e4d5`, read here: `gate (product)` success, its log
  "checked 578 files, 5642 links, 7107 backticked paths (464 named beside their commit or removal); 0 unresolved" and
  "GATE OK in 1076 s"; `gate-passed`, `parts`, `deploy` success. Locally, in a shallow clone, the same 3 unresolved
  the author names (`docs/cloud-queue.md` and older records), none from this PR. `e97022228` exists and its
  `docs/app/evidence/page-kept-whole.md` has §6 "The work, in order".
* **m1 closed.** §3's time bullet is retitled "a tie, measured on one shared stream; per frame, theory"; the fixtures
  name `stream_mode=shared`; per-frame is said not measured and its tie labelled *theory*. `docs/WIRE.md:11` does say
  `stream_mode=` went with the shared stream on 2026-12-11.
* **m2 closed.** The table's server-lines cells add the relay's change for (a) and (b), as the finding asked.
* **m3 closed.** `wtransport-proto` 0.7.2 `src/session.rs` read from the crates.io tarball: lines 131–158 are
  `SessionRequest::new`, whose headers are exactly `:method :scheme :protocol :authority :path`.
* **Line doc** 6 173 B on the merged tree (limit 12 288).

## Minor (wording, no fix row by this file's rule)

* **n1.** §3 names "test 4 below" as what measures the per-frame tie; test 4 as written checks every frame exact and the
  relay's size, not time, and a runner's time is quoted only between interleaved arms. The per-frame rerun of the
  parity rig is the one that measures it; test 4 would need its WebTransport and raw arms interleaved to count.
* **n2.** `docs/lines/app.md` says "the fix's review queued": true until this row, stale after it.

## Verdict

No blocker. ready to merge: claude/raw-quic-series, a2919e4d5. Not merged (the brief).
