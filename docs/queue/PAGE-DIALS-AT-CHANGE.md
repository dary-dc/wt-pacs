state: done
started: 2026-12-25 20:46 UTC
heartbeat: 2026-12-25 21:49 UTC
by: dsaZwaYN
outputs: claude/page-dials-at-change, a115ef76b, PR 921

## Resume

2026-12-25 21:30 UTC: Counted run read and pushed at a115ef76b (§6 results, verdict, plain words). Next: CI gate on PR 921 at a115ef76b, then ledger done.
2026-12-25 21:10 UTC: CI gate red on a runner path in the dry run's emulator.log: removed at 5e9890e96. Counted run 51847474797 in its cell step. Next: on its end, artifact, on_dial.py, rows into redial-after-a-drop/2026-12-25-page-dials-counted-51847474797/ (no logcat, no emulator.log), §6 results; CI gate on PR 921 green.
2026-12-25 21:02 UTC: Counted run 51847474797 at 5815f9051 running; line doc updated. Next: on its end, fetch the artifact, on_dial.py, rows into redial-after-a-drop/2026-12-25-page-dials-counted-51847474797/, §6 results; CI gate 51847476760 on PR 921.
2026-12-25 21:02 UTC: Dry run 51846442734 read (2 tries on the dial), rows pushed at 8bcb99db4; ROUNDS 8 pushed at 5815f9051, the counted run started. Next: wait for it, fetch its artifact, python3 -I docs/transport/evidence/redial-after-a-drop/on_dial.py tries.jsonl, rows into redial-after-a-drop/2026-12-25-page-dials-counted-<run>/, results and verdict into §6; CI gate on PR 921.
2026-12-25 20:56 UTC: PR 921 (draft into claude/release-v0) at 7b70c66d6. Local gate stopped at its prerequisite (WASM not built); unit tests pass. Dry run 51846442734 (ROUNDS 1) running. Next: read it; set ROUNDS 8 in page-dials-at-change.yml, push; read counted rows (P1: first dial after the drop vs the first change not none + 100 ms) into §6; CI gate on PR 921.
2026-12-25 20:52 UTC: 969e91bcf on claude/page-dials-at-change: the fix, tests (3 mutants fail), docs, §6 pre-registered, workflow page-dials-at-change.yml ROUNDS 1 (dry). Next: read the dry run (gh api actions/runs?branch=claude/page-dials-at-change), set ROUNDS 8, push, read counted rows into §6; gate; draft PR into claude/release-v0.
2026-12-25 20:46 UTC: claimed. Next: the brief.

## Result

Done: draft PR 921 into `claude/release-v0`, `claude/page-dials-at-change` `a115ef76b`, CI gate green on it (run 51850832637). Locally the gate stopped at its first check, because the WASM client is not built in this container; the unit tests, the comment budget and the link check passed.
Change: `networkChanged()` now dials for every page when the connection's type moves to a new type that is not `none`, even while the session is still open. An unknown type (desktop Chromium) dials nothing, as shipped. Removed: the `networkChange` option, its `recycle` arm, the lab page's `change=` and its owners line. Test: a session that stays open and silent, a `change` to cellular, and the dial within 50 ms (*measured*, fake transport). It fails on three mutants.
Rerun: `redial-after-a-drop.md` §6, pre-registered at `969e91bcf`. Counted run 51847474797, the page arm alone, 8 rounds, none void (emulator, behaviour only): 16 of 16 losses re-dialled at once, and none was over 1 s (fill 219–403 ms, read 1–371).
But not because of the change: in all 16 the web view closed the session before the page saw cellular (3 of 16 kept it before; why is *not explained*). So on the emulator the fix's own path rests on the unit test alone.
Its cost: the page now also dials when Wi-Fi comes back. On this emulator, whose cellular never goes, that left a gap of 18–229 ms, over 100 ms in 5 of 8 reads (the old run: −6–27, another runner).
Plain words: the page no longer waits for a connection the web view should have dropped. It now also switches back to Wi-Fi at once, which costs a tenth or two of a second on an emulator. On a phone, where mobile data goes away after Wi-Fi returns, the old page would have had to reconnect then anyway (theory).
Owner decision: keep the dial at Wi-Fi's return (simplest, one rule), or restrict the dial to a loss. A phone run that times the return decides it (none queued). PAGE-DIALS-AT-CHANGE-REVIEW is next.
