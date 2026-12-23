# RELAY-OPENING-ASK-FILL-ONLY-REVIEW: findings (2026-12-23)

Reviewed: `claude/relay-opening-ask-fill-only` `239200041` (PR 757) against `claude/release-wire-asks-trim` `c359e3427`
(its base and still the target's tip, so the merged tree is the branch). Blind: this session wrote none of it.

## Checked

* Diff: three files. `lab/loopback-relay/src/main.rs` (`opening_ask`'s `frame` arm, doc line, test), `docs/transport/evidence/switch-designs.md` l. 79, `docs/lines/transport.md`. Nothing outside the brief.
* Matches the server: `server/src/transport/server.rs` l. 456 parses only `?ask=fill:A-B`; its table test has `("/?ask=frame:2", None)`. `docs/WIRE.md` l. 247-251 says the same.
* Rerun (measured, this container): `cargo test` in `lab/loopback-relay`: 1 passed.
* Mutant redone: the `frame` arm put back verbatim from `c359e3427`; the test fails at l. 265, `left: Some("{\"op\":\"request_frame\",\"frame\":7}")`, `right: None`. Restored: passes.
* `cargo fmt --check` clean; `scripts/comment_budget.sh` ok; `scripts/check_links.py` 3 unresolved, all in `docs/cloud-queue.md`, as at the base.
* `scripts/gate.sh --quick --brief --parts lab`: GATE OK in 191 s; skipped the fetch's rate test (no pydicom, numpy, FFmpeg) and the netem namespace test (no root). Product parts and browser steps not run here: the change touches no product code. Log: `gate.log` beside this file.
* No lab caller sends `?ask=frame:`: `git grep 'ask=frame'` in `lab/ client/ scripts/` finds only the new assertion. The `request_frame` uses left in `lab/` are in-session messages, not opening asks.
* Line doc `docs/lines/transport.md`: 12 287 bytes, under 12 288.
* Simpler form: none; the change is a deletion.

## Minor (for the end-of-file gathering row; no fix row)

* **m1** `docs/transport/evidence/switch-designs.md` l. 79: the dated note was put between "on since 2026-10-02" and ", but today's re-dial asks again only once the session is ready", so the "but" clause now reads as part of the correction. Suggested: move the note after that clause, or end it with a full stop before "today's re-dial".

## Verdict

No blocker. ready to merge: claude/relay-opening-ask-fill-only, 239200041.
