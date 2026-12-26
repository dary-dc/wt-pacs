# MOVE-AFTER-BOTH-DOWN-CAUSE-FIX-REVIEW: findings (2026-12-26, blind)

Reviewed: `claude/reconnect-move-by-case` `ee26d475a..1cbe85068` (PR 968, draft, base `claude/reconnect-keeps-dead-wifi`),
against `docs/queue/MOVE-AFTER-BOTH-DOWN-CAUSE-REVIEW/findings.md` and the fix's brief. The reviewer wrote none of it.

## What holds

* **B1 closed.** `reconnect-after-a-loss.md` §6's move result ("That rests on one address at the server, the kept branch"),
  §9's table (one rule above it, "Every cell rests on one address at the server ... a phone's change brings a new address"),
  the "What moving would save" 0.20 s and the recommendation's gain, each scoped to one address with the new-address gain
  labelled *theory*; the plain-prose paragraph says the same. `design.md`'s evidence line: "with one address at the server (a new
  address theory puts lower)". Nothing rerun, as the brief asks. No other doc restates §9's 0.20 s or its quarter second an hour
  (`git grep` over `docs/` at `1cbe85068`).
* **M1 closed as asked.** The new test passes; with the cap removed (`rtt.update(delay, sample)`) it fails, rerun here:
  `0.655 != 0.651875`. Both other test files of `lab/reconnect-by-case/` pass.
* **m1–m6 as worded**: 6–43 % (73–534 kB of 1.25 MB); 19–76; 15 `migration initiated` with their sources; no queue row named in
  the changed lines (the two names at §8 line 179 predate this change); RFC 9002 §5.3's two sentences verbatim (read at
  rfc-editor.org, §5.3 lines 429–432 of the text); +0.50 as the lower median, the midpoint +0.54.
* **Nothing else changed**: 5 files, the line doc only trimmed and its one entry reworded to the same facts.
* **Size and gate.** `claude/reconnect-keeps-dead-wifi` is already in the branch (merge a no-op); every line doc within 12 288 bytes
  (`native.md` 12 281). Gate stops at its prerequisites (no WASM build in this container, `gate.log`); comment budget ok;
  **CI did not run** a gate (PR 968's base is not a release branch).

## Minor (none blocks; for the gathering row)

* m1. The new test's docstring says "uncapped, the sample would lose the outage and smoothed would stay near 30 ms". On its own
  input it does not: 5.03 s is below min 0.03 + 5.004 s, so `update` takes the sample unadjusted and smoothed is 0.655 against
  0.652 capped; the mutant dies by 3 ms, not for the reason stated, and the name's "the outage lifts smoothed rtt" holds either
  way. Checked fix: the last ACK at 5.30 instead of 5.23 gives 0.661 capped against 0.038 uncapped, the docstring then true.
* m2. §6's plain-prose paragraph ("only 0.06 s behind our connection-moving variant") and its *Scope* ("Not covered") do not
  name the one address; the result line above it does.
