# LIST-EVERY-GESTURE-THEORY-FIX-REVIEW: findings

Reviewed 2026-12-26 by a session that wrote none of the work (`by:` v5xmRzhs; the study VNSy3uLu, its review aBrWSwpr, the
fix nAz1L1iY): `claude/list-every-gesture` `f3e08467f` (PR 951, draft into `claude/list-bounded`), the fix `5eb70afcf..f3e08467f`,
against `docs/queue/LIST-EVERY-GESTURE-THEORY-REVIEW/findings.md` and the fix row's plan. Everything here is **model** or
**read**; nothing timed.

## What was rerun

* Scope: the fix touches only `docs/design/evidence/list-every-gesture.md`, `lab/ask-order/gestures.mjs` (+17 −5), its three rows
  files, one line of `docs/transport/design.md` and of `docs/lines/transport.md`. Nothing outside the brief.
* `node lab/ask-order/gestures.mjs --all`, `--all --mutant finish-begun`, `--all --mutant no-raise` on node 22.24.0: all three
  rows files reproduce (sorted diff empty against the committed 230-row files).
* `--check`: all hold. Under each mutant: `oldest-first` fails 1, 2, 3, 5; `no-memory` 5, 6; `finish-begun` 3; `no-raise` 5;
  `no-let-go` 4, 5: exactly §2's list. The two new claims (4: rule 4, 5: rule 3) each fail under the mutant that breaks their rule.
* Two mutants of my own on the new `built` arm (scratch copies, deleted): **built overtaking** (`inOrder` without `built`)
  moves its stop in steady-fast and finger-rate at 0.25 Tf, 4.75 → 4.5; **built bound 2** (quinn's window in frames replaced by
  2) moves no wait in any configuration, only `longest`, `forNothing` and memory in a few. So the arm's order is live code and
  its window does not bite in the modelled cases, as §3 says why: at most 4 owed asks, all inside 10 MB.
* Gate: `scripts/gate.sh --brief` stops at its prerequisites (`client/transport/wasm/pkg` not built; a worker installs nothing).
  By hand on `claude/list-bounded` `6c7b40300` merged `--no-ff` with the branch in a scratch tree: no conflict; comment budget ok;
  `check_links.py` 3 unresolved, all pre-existing and none from this branch; every line doc within 12 288 bytes
  (`transport.md` 12 284). Log: `gate.log` beside this file. CI did not run.

## Each finding of the review

* **B1 · answered.** Arm "ships as built" added (`built`: 5 frames written at 0.25 Tf, 10 MB over 2.15 MB; unbounded at 4 Tf;
  sent in the order written), the old column renamed "ships' asks on the bounded server"; quinn's `send_fairness` stated as
  theory, not modelled. Recomputed: `built` waits as `ships` at the stop in all 46 configurations; it lands one more for nothing
  and one twice in steady-fast and finger-rate at 0.25 Tf (5/4, 7/6; twice 1/0), as §3 says. Cited code read:
  `main.rs:119` `send_window: None`, `lab_levers.rs` `WantRanks` under the lab feature. §6 loss 1 and §7 cell 2 restated.
* **B2 · answered.** §8 and §9 conditional. Recomputed under `finish-begun`: less arriving equals whole on `wait`, `longest`,
  `forNothing`, `owedAtEnd` in 46 of 46; bytes up finger-rate 2 968 against 3 256, run-to-19 1 018 against 1 114 (0.25 Tf).
  The reset path read: `client/transport/ts/frame-session.ts:246–248` deletes `headed` from `arriving`, then `notLanded`; so a
  frame lost while arriving does not separate the two. Whole recommended on code, the 9 % bytes set against the 256 kbit/s
  upstream: stated as a recommendation, within scope.
* **M1 · answered.** Claims 4 and 5 added and pinned (above). `no-let-go`'s quoted numbers are the review's own, which
  reproduced.
* **M2 · answered.** `no-raise` as a mutant with its rows. Recomputed: whole burst-back 0.25 → 0 and 4 → 3 (ships 0 and 3);
  steady-fast 1.5 → 1.25 and 5.25 → 5; no other wait moves; under `no-raise` and under `finish-begun` whole waits no longer
  than ships in all 46. `finish-begun`: run-to-19 1.5 → 1.25, 5.25 → 5; steady-fast and finger-rate 1.5 → 1.75, 5.25 → 5.5.
  "Not raised removes code" read: `Ranks::raise` is called only by `new_want` (`lab_levers.rs:274`) and `step` (`:286`), and
  `step`'s sole product call is `planner.rs:191`; without raise, `step` is empty. §7 cell 3 names both forms and which has less code.
* **m1** fixed (§6, §8: burst-back at both round trips). **m2** fixed (§9: 7 to 36, recomputed). **m3** fixed (§5: ACKs of
  20 Mbit/s ≈ 416 kbit/s; 256 kbit/s carries ≈ 12 Mbit/s down; at 4 Mbit/s ACKs 83 kbit/s, 32 %; recomputed). **m4** fixed (§2).

## New

No blocker, no major.

* **n1 (minor, wording)** §6 item 1, "not raised … lands one frame more for nothing in a turn": it also lands one fewer in
  steady-fast at 4 Tf (6 → 5, `rows-gestures-no-raise.jsonl`). The net is a wash; the sentence names only the cost.
* **n2 (minor)** "Ships as built waits exactly as ships" (§3) rests on the rows, not on a `--check` claim; the overtaking mutant
  above moves `built` and no claim fails. A seventh claim (built's stop equals ships' in run-to-19 and steady-fast, 0.25 Tf)
  would pin it. For the gathering row, not a fix row (§Rules: minors are gathered).

## Verdict

Every finding of the review is answered on the branch, the rows reproduce, the new mutants fail their claims.
ready to merge: claude/list-every-gesture, f3e08467f
