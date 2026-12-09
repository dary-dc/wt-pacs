# `View`'s lab calls behind one door

**The question.** Decision D2 of [`../../design/api-v0.md`](../../design/api-v0.md) §4: can the calls only the lab and the
viewer check make on `View` (`ledger`, `check`, `cine`, `repaint`, `close`) go behind one `View.lab(kind, args)`, with
`tick` and `valueAt` deleted, and the gate's behaviour checks still pass? A probe, **not a decision**: nothing here is merged;
the owner reads it.

**Protocol** (written 2026-12-09 by the worker that ran it, before the runs). Branch `claude/api-v0-d2` from `claude/release-v0`
`5ae01d87e`. Three commits, in order: `tick` out (`git cherry-pick -x fa44282b1` from `claude/delete-lab-hooks`); the door (option
V2); `valueAt` out. After each, `scripts/gate.sh` whole (browser steps included), what broke and why. The door's own test is
mutated. The product's surface on `View` counted before and after.

**Fixtures and their limits.** One 4-vCPU cloud container; headless Chromium (SwiftShader); the gate's own fixtures (the
contract's fake sessions, the viewer check's three-frame grey HTJ2K series). Six gate steps skip here, the same on every tree (the
link profile's namespace test, the native painter and window, the stacks end to end, the viewer's cross-codec arm and Firefox,
nginx's web-host check), so Firefox and real series did not run. The lab's `ledger` and `cine` are not reached by any gate step; an
ad-hoc lab run reaches them (below). Nothing was timed: no commit changes what a deployed page does (theory: the product page
calls none of the moved or deleted names).

## Results (measured, 2026-12-09)

| # | commit | what it does | what broke | verdict (the probe's, not a decision) |
| --- | --- | --- | --- | --- |
| 1 | `a3907b5fb` | `View.tick` and the worker's `tick` intent out (`-x fa44282b1`, applied clean) | nothing; its own intent test rewritten (as on `claude/delete-lab-hooks`) | **removable** |
| 2 | `26f976163`, `825e589f9` | one door: `View.lab(kind, args)` carries `ledger`, `check`, `cine`, `repaint`, `close`; the five methods gone; `lab/viewer/hooks.js` (four calls) and `levers.js` (one) moved to it | the comment budget on `view.js` (0.20) at `26f976163`, the door's comment cut to a pointer at `825e589f9`; nothing else | **works**: the viewer check passes through the door on TS and WASM |
| 3 | `281f35ae1` | `View.valueAt` and the worker's `valueAt` call out | nothing; its one caller, `view.test.mjs`'s fatal-error test, now asks `metrics` | **removable** at `View`; `Controller.valueAt` kept (below) |

**The gate** (`scripts/gate.sh` whole, docker rebuild included, `PYTHON` the ingest's venv): **OK** on `a3907b5fb`, on `825e589f9`
and on the tip `a9db55f38`, each with the same six skips; on each, the contract 244/244 across three clients and the race, the viewer
check whole on Chromium over TS and WASM, the perf counts 9 as in their baseline. Recaps: [`raw/view-lab-door/`](raw/view-lab-door/).
The base was not re-gated here: the gather that made it ran the whole gate green on `621caeaa5`, which differs from `5ae01d87e` in two line documents only (`claude/work-ledger:docs/queue/HOST-TOOLS-GATHER/gate-621caeaa5.txt`).

**The door's own test** (`view.test.mjs`, *the lab door carries the lab's calls only*): four kinds forwarded with their arguments,
`close`, and five refused without reaching the worker (`metrics`, `strip`, `valueAt`, `connect`, an unknown name). Four mutants of
`View.lab`, each killed: the refusal removed, a product call (`metrics`) let through, `close` not special-cased, the arguments dropped.

**The lab's two calls the gate does not reach.** `ledger` (a lab harness's result after the fill) and `cine` (each paint of a
lab's cine) run only under `levers.js`'s `?post=` and `?cine=`. [`raw/view-lab-door/lab-run.mjs`](raw/view-lab-door/lab-run.mjs)
opens the page so, over the gate's series and the TS client, and reads what the page posts: base `5ae01d87e` and the tip post the
same result (3 frames, all exact, the same 14 boot stamps, a cine of 10 draws in 1 s at 100 ms), and with `cine` taken out of the
door the page posts no result and says `no lab call "cine"` (a mutant, killed). Rows: [`raw/view-lab-door/lab-run.txt`](raw/view-lab-door/lab-run.txt).

**The surface, counted** (`view.js`'s public names, read). Before: 22 (`current`, `boot`, `dial`, the constructor, `connect`,
`connectExact`, `show`, `exact`, `setDisplay`, `resize`, `repaint`, `valueAt`, `ledger`, `metrics`, `strip`, `play`, `tick`, `pause`,
`playing`, `cine`, `check`, `close`). After: 16, the 15 the page uses and `lab`. `view.js` 195 → 174 lines; the probe's code diff
over `client/` and `lab/` +39 −44, of which +22 the door's test.

**What the door is not.** The constructor's `lab {watch, settle, check}` is unchanged: it is the door's other half, the view
worker's start arguments. The view worker's `CALLS` still answer `ledger`, `check`, `cine`, `repaint` and `close` to any message: the
door is on the page's side only. Importing the worker's lab half only when `lab` was given (the page's V2 sketch) was not built: the
half is four table entries and a dynamic `import` already made only when `lab.check` names a module, so a second module would add
more than it hides; the owner's rule is no structural change without a strong reason. `Controller.valueAt` and
`client/paint/reference.js`'s `toSource` stay: the controller's tests call it, and [`../../viewer/architecture.md`](../../viewer/architecture.md)
names it for the measurement tools (not built); taking it out is a second candidate, not probed.

**Docs on the branch** made to say what it does: `ARCHITECTURE.md` §Messages, `docs/design/client.md`, `docs/client/design.md` and its
drawing (`valueAt` out of the intents, the lab's calls through the door).

## For the owner

`View` is the object the page drives. Seven of its 22 names were there only for the lab and the gate's viewer check: `tick` and
`valueAt`, which nothing used, and `ledger`, `check`, `cine`, `repaint`, `close`, which the check and the lab harness use to look
inside the view worker. The probe deleted the first two and put the other five behind one method, `view.lab("ledger")` and so on,
which refuses anything else by name. What a reader of `view.js` must learn as the product is now 15 names and one marked door. The
gate is green after each of the three steps, the viewer check passes through the door on both browser clients, and the two lab
calls the gate never exercises were run by hand and return what they did before. Nothing the product page does changed, so nothing
was timed. The channel itself stays: the check still needs a way into the worker, and the worker still answers those five calls.
Your choice is V1 (keep the five methods, drop `tick`) or V2 (this branch); `Controller.valueAt` is a separate, later question,
since the planned measurement tools would use it.
