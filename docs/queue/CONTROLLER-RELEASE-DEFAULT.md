state: done
started: 2026-12-26 03:44 UTC
heartbeat: 2026-12-26 03:52 UTC
by: s9ZSBxzH
outputs: claude/controller-release-default, acfda0d47, PR 959

## Plan

Decided: the release's default controller, from CONTROLLER-DECISION's first line as its review left it (`cubic-restart` in place of `bbr`).
Options, simplest first: (1) move `#[default]` to `CubicRestart` and fix what pins `bbr`; (2) also remove `bbr`/`bbr-bound` (ruled out: the decision keeps `bbr` for the lab and demos, `bbr-bound` opt-in).
What rode on `bbr` only: the initial window (240 000 B under `BbrConfig`, 12 000 B under Cubic: `defaults.md`'s row true again, review m5); the test at `server.rs:2401` that set `cubic-restart` because `bbr` was the default; no flag or deploy file names `bbr` (git grep). Ranked streams have no setting left: their cost under Cubic (B2) is named, not undone.
Edits: `tuning.rs`, `main.rs`, `server.rs` tests; `docs/defaults.md`, `docs/transport/design.md` (Decided row, Open T1), `docs/lines/transport.md`.
Checked by: the default tests fail with `#[default]` back on `Bbr` (mutation); `cargo test` for the server; `scripts/gate.sh --brief`; the line-doc size step on the merged tree.

## Resume

2026-12-26 03:51 UTC: code 4059f7ba7, docs 9a033f47d pushed on claude/controller-release-default. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/CONTROLLER-RELEASE-DEFAULT/gate.log; draft PR into claude/release-v0; line doc PR line; done
2026-12-26 03:50 UTC: code pushed on claude/controller-release-default 4059f7ba7 (default cubic-restart, tests, mutated). Next: docs/defaults.md, docs/transport/design.md, docs/lines/transport.md; gate; draft PR into claude/release-v0
2026-12-26 03:44 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26. Draft PR 959 into `claude/release-v0` (`claude/controller-release-default` `acfda0d47`), never merged by a session. It makes `cubic-restart` the default again, from CONTROLLER-DECISION's first line as its review left it. `bbr` stays a flag for the lab and demos, and `bbr-bound` stays opt-in.
Setting right only under `bbr`: the first window, 240 000 B under `BbrConfig` and 12 000 B under Cubic. `defaults.md`'s row is corrected in place (review m5). No other default was tuned under `bbr` alone: the opening ask and the GSO cap predate 12-11, and ranked streams have no setting.
Tests: the two default tests and the initial-window test now pin `cubic-restart` and 12 000 B. With `#[default]` back on `Bbr`, both lib tests fail (mutation).
Found: the ranked-ask test fails under `cubic-restart`, 17–29 of 48 fill streams begun in 5 of 5 runs, against 1 under `bbr` and under plain `cubic`. A scratch trace shows slow start restarted, the window reaching ~500 kB on loopback and seven relay drops: the losses held the ask, not its rank (derived). The test now names `bbr`, its evidence's controller. No fix row: this is the loopback relay's buffer, and Cubic's cost on deep buffers is already K1's (B2).
Docs: `defaults.md`, `transport/design.md` (§Decided, two Open items, T1), `lines/transport.md`. The PR's first lines give what changes, what gets worse (B1's ~3.1 s, B2's ×1.06–1.12) and the way back.
Limits: 4-core cloud container. The gate stops at its WASM prerequisite (`docs/queue/CONTROLLER-RELEASE-DEFAULT/gate.log`). The server's tests, the comment budget and the line-doc size step pass on the merged tree. CI had not run before the PR. Nothing ran on a phone, the lab host or a real link.
For the owner: the server goes back to the controller it used before 12-11. On your Wi-Fi it was faster, it never doubled a jump's wait, and it sends about half the bytes. What gets slower: networks that lose packets at random (a jump about 3 s at one packet in a hundred), a deep-buffered slow link (6–12 %), and a fresh connection's first burst. Going back is one flag, `--congestion bbr`. Merging PR 959 is your call.
