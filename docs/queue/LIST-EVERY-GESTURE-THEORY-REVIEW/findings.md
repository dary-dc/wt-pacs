# LIST-EVERY-GESTURE-THEORY-REVIEW: findings

Reviewed 2026-12-26 by a session that wrote none of the work (`by:` aBrWSwpr; the study's VNSy3uLu): `claude/list-every-gesture`
`5eb70afcf` (PR 951), `docs/design/evidence/list-every-gesture.md` and `lab/ask-order/gestures.mjs`, against the brief
(`docs/queue-measure-2026-12-22.md` §LIST-EVERY-GESTURE-THEORY) and the row's plan.

## What was rerun

* `node lab/ask-order/gestures.mjs --all` and `--all --mutant finish-begun` on node 22.24.0: both rows files reproduce
  byte for byte (sorted diff empty against the committed `rows-gestures.jsonl` and `rows-gestures-finish-begun.jsonl`).
* `--check`: all hold. `--mutant oldest-first` fails claims 1–3, `no-memory` claim 4, `finish-begun` claim 3: as the page says.
* Two mutants of my own, each a rule of §1 broken (scratch copies, deleted after): **no let-go** (rule 4 removed: the server
  keeps every frame any list named) and **no raise** (rule 3 removed: a frame handed to QUIC keeps the rank it was written
  at). Both pass `--check`. See M1, M2.
* Gate: `scripts/gate.sh` stops at its prerequisites here (`client/transport/wasm/pkg` not built; a worker installs
  nothing), as it did for the study; by hand: `comment_budget.sh` ok, `check_links.py` 3 unresolved (none from this
  branch), `--check` all hold; merged `--no-ff` onto `claude/list-bounded` `378dbe4f4` in a scratch tree: no conflict, every
  line doc within 12 288 bytes (`transport.md` 12 281). Log: `gate.log` beside this file. CI did not run.
* Coverage of the brief's case list: every case has a modelled row or a theory row with its code read. The rule in five
  lines, the table, the losses, the cells with predictions and the plain prose with 10 to 19 per message are all there.

## Blockers

**B1 · The "ships" arm is not what ships.** The model gives ships the bounded trial's server: at most 2 frames written
(`WRITTEN`, applied to every message in `topUp`) and an ask that overtakes a begun frame part by part (`onAsk` ranks it
`-LAST`, `sendPart` sends the best-ranked written frame). The product does neither: its send window is quinn's 10 MB
(`server/src/main.rs:119` `send_window: None`; `lab_levers.rs:39` "quinn's own is 10 MB"; the bound under cwnd is a lab lever,
`server.rs:3619`), and stream priority is set only under lab levers (`lab_levers.rs:215–223`, `:356`). So what is written
ahead of an ask in the product is up to 10 MB (4–5 frames at r150, far more at r40), not 2 frames, and an ask does not
overtake it. **Read**, not run. Every "ships" cell of §3, §5's ask counts aside, is ships' *messages* on a server better than
the one that ships, and §6 loss 1 (burst-back at 4 Tf, 3 against 4) is a loss to that better server. *Fix:* either an arm
"ships as built" (written ahead to a byte bound with no overtaking: the WebSocket ordering already in the model, with a larger
`--written`), or the column renamed "ships' asks on the bounded server" in every table, §2's fixtures and §6, with what the
product's 10 MB adds stated as theory. Then restate §6 loss 1 and §7 cell 2's ships prediction.

**B2 · "Less arriving: rejected" is outside its own scope.** Under `--mutant finish-begun`, the repair §6 recommends, less
arriving equals whole on `wait`, `longest`, `forNothing` and `owedAtEnd` in **every** one of the 46 configurations of
`rows-gestures-finish-begun.jsonl` (recomputed), and sends fewer bytes up (finger-rate 2 968 against 3 256 B; run-to-19
1 018 against 1 114, 0.25 Tf). §4 says as much ("only a server that never pauses a begun frame avoids it"), but §8 and §9 reject less
arriving outright. Its loss is a property of the message *on a server that pauses a begun frame*, which is cell 3's open
question. *Fix:* §8's verdict conditional: rejected if a begun frame may pause; tied with whole on every modelled wait if it
may not, and then the choice between them stated on what the model does not run (a frame lost while arriving: §3's theory
row says whole names it again at once, less arriving only once it is no longer arriving; the page's code that clears
`arriving` on a reset, read and cited) and on bytes. §9's sentence on less arriving the same.

## Majors

**M1 · Rules 3 and 4 are not pinned.** Both own mutants pass `--check`. *No let-go* changes the rows the page quotes:
whole's frames landed for nothing at run-to-19 go 0 → 10 (0.25 Tf) and 3 → 13 (4 Tf), jumps-in-a-row 2 → 27, finger-rate
1 → 13, turn 0 → 13; server memory 24 → 37 and 25 → 63. *Fix:* a claim on frames for nothing (e.g. whole's `forNothing` at
run-to-19 and jumps-in-a-row at most 2) and one on rule 3 (M2), each shown failing under its mutant.

**M2 · A simpler rule 3 removes the one loss to ships, and is not compared.** *No raise* (a frame already handed to QUIC
keeps the rank it was written at; rule 4 unchanged) gives, `--all`, against the rows: whole burst-back 4 → 3 Tf at 4 Tf (ships
3) and 0.25 → 0 at 0.25 (ships 0); steady-fast 1.5 → 1.25 (0.25) and 5.25 → 5 (4 Tf); less arriving the same at 4 Tf; cost:
one frame more landed for nothing in turn (0 → 1; 3 → 4). Nothing else moves; less arriving's 22.25 Tf at burst-back stays.
With it, whole waits no longer than ships in every modelled case. §6's "smallest repair: finish what is begun" is not shown
smallest against it. **Model**, same fixtures. *Fix:* the variant as a `--mutant` (or a rule choice) with its rows, §6 and
§7 cell 3 naming both forms and which removes code; the owner's question in `write-ahead.md` stays theirs.

## Minors

* **m1** §6 and §8 "in every case modelled but one": whole also loses burst-back at 0.25 Tf, 0.25 against ships' 0
  (`rows-gestures.jsonl`). Quarter frame, but the sentence is false as written.
* **m2** §9 "6 to 30 frames in these runs": new only's `behind` at the stop is 7 to 36 (run-to-12 7, run-to-23 36; the
  10-to-19 run 27).
* **m3** §5: the 20 Mbit/s downstream's ACKs alone are about 416 kbit/s up (the page's 50 KB/s), above the 256 kbit/s upstream
  the 30 % is taken on; say what downstream that thin upstream carries, and the ACK share at that rate.
* **m4** The plan's step 3 brought `trace.mjs` onto the branch; the ships server was rewritten in `gestures.mjs` instead.
  Its rules match `trace.mjs` at `805e20c4c` lines 24–28 (read). Name that in §2 or the line doc.

## Verdict

Not ready to merge. Fix rows appended: LIST-EVERY-GESTURE-THEORY-FIX (B1, B2, M1, M2; m1–m4 with it, being on the same
page) and its review. LIST-GESTURES-TRIAL now also needs the fix's review, since B1, B2 and M2 change the cells it runs.
The new-only rejection and the owner's claim stand: no finding touches them.
