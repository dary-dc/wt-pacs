state: done
started: 2026-12-26 13:19 UTC
heartbeat: 2026-12-26 13:20 UTC
by: wRe5d9AY
outputs: no branch, no PR; fix is PR 921 (claude/page-dials-at-change 8698bdb58)

## Resume

2026-12-26 13:19 UTC: claimed. Next: the brief.

## Result

Done, nothing built, no branch, no PR: the fix is already PR 921 (`claude/page-dials-at-change` at `8698bdb58`, PAGE-DIALS-AT-CHANGE, its FIX and FIX-REVIEW done, "ready to merge"), not yet in `claude/release-v0` (`2c2fc1849`).
PR 921's `networkChanged()` calls `lost(true, { idle: true })` on every move to a new type that is not `none`, for every page: this brief's option (2), break before make. It removes `cfg.networkChange` and, by its FIX, `recycle()`/`startRecycle()`, which this brief's option (1) would start.
Its test `aChangeToANetworkDialsWhileTheSessionIsOpen` is this brief's check: the first session neither closes nor delivers, a `change` to `cellular` with frame 0 owed dials within 50 ms and the frame lands on the new session, long before `stallMs`; mutants named in it and in the next test (the dial dropped, a dial only at close, `none` counted). Ran it here on the PR's tip: `node client/transport/downloader.test.mjs` passes (*measured*: this container, Node, the fake transport; behaviour only, no time a phone's).
Building (1) on the release would conflict with PR 921 and bring back the recycle path its review removed (CLAUDE.md §Code). Which of (1) and (2) wins at a move is what `docs/transport/evidence/network-change.md` §7's reading cell decides: arms `R` (`change=redial`) and `C` (`change=recycle`), measurement 3 (Wi-Fi back, make before break), not yet run; the brief's stop rule holds. PR 921 removed both arms' keys, so that cell cannot run as written on its tree: the protocol needs re-reading by whoever runs it next.
Fixtures and limits: the silent case is 1 phone, n = 1 of 24 opens (SITTING-B1-READING page §3); nothing run on a phone or the lab host here; the gate was not run (no code changed); CI did not run.

For the owner, in plain words: on one of your phone's 24 tries, Chrome kept a dead connection open after Wi-Fi went, and the viewer waited three seconds before giving up on it. A change already reviewed and waiting for you (PR 921) fixes that: as soon as the phone says it is on mobile data, the viewer opens a new connection and asks again. So nothing new was built here. Whether it would be better to open the new connection before dropping the old one is a measurement on the phone that has not been made yet, and PR 921 removes the switch that measurement needed.
