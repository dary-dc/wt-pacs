# PHONE-PLAN-NATIVE-REVIEW: findings

Blind review (this session wrote none of the work) of `docs/queue/PHONE-PLAN-NATIVE/page.md` at ledger `f11fddfb3` and the
five build rows it appended, 2026-12-24. Attacked first, as the brief asks: whether each cell can show what it says it
decides. Read at the page's own pins: `claude/release-v0` `c5089e005` (`lab/phone/viewer_cells.py`, `client/view/controller.js`,
`client/view/presets.js`, `docs/native/evidence/viewer-in-app-shell.md`, `docs/native/evidence/native-migration.md` §5.3),
`claude/native-shared-switch-parts` `e7f5e5df7` (`first-version.md`), `claude/app-client-cost` `10d5d65d8`
(`docs/app/evidence/client-cost-emulated.md`), `claude/native-transport-decision` `985f1eb9a` (`docs/app/decision.md`), and
the rows of 2026-12-22, `docs/phone-rows/raw/2026-12-22/phone-sitting-1/viewer-switch-0318beb2d.jsonl` (cell S, one S23, home
Wi-Fi, one carrier). Labels: *stated*, *measured* (a row), *derived* (arithmetic here), *theory*. Nothing was run.

Every derived total on the page was recomputed and holds (GB: 6.6 / 6.7 / 9.8 / 12.2 / 15.3, 9.2 left; B1's 0.65 GB;
B's 150–180 min; 23.2 MB ÷ 5.525 MB/s = 4.2 s; 7.4 ÷ 11.05 = 0.67 s), except m2.

## Blockers

**B1. B1's repaired cell would repeat cell S's fault: at the page's `t` the window has arrived before the loss, and the
check reads the wrong moment.** The rule is "window bytes ≥ 2 × r_max × t", `t` timed from the first picture, giving
`t` ≤ 0.67 s, and "the report's `view` read at the `svc wifi disable` command". Two things the derivation leaves out:
* *The fill starts before the first picture.* In cell S's own rows the 10-frame, 7,378,024-byte window (`view.window` 10,
  `fillView.bytes`) completed **0.73–0.94 s after the report's `firstPictureMs`** in pairs 1–9 (`fillView.at −
  firstPictureMs`: 734, 893, 765, 772, 784, 750, 811, 937, 801 ms; pair 0 10.8 s), *measured*. So the factor 2 is not there:
  at the fastest open, 0.67 s leaves 0.06 s.
* *The link outlives the command.* The disable command returned 0.058–0.104 s after it was issued (`switches[0].s − 8`,
  the same rows) and Wi-Fi's address went **0.31 s after it returned** (`docs/queue/PHONE-SITTING-1-READ/read.md` l. 20,
  *measured* there). The loss is at `t` + 0.37–0.41 s ≥ 1.04 s after the first picture.

So with this phone and link (*derived* from these rows, assuming the 12-23 rates hold), **in 9 of 10 opens the whole wanted
window would be on the phone at the loss, while the check, read at the command, still sees frames owed and calls every one
of them valid.** That is the exact case the row was written to repair, and the case PHONE-SWITCH-FRAMES-OWED-REVIEW is told
to attack. *Simplest form that shows it:* (1) the driver polls the report's `view` (`held`, `window`, `bytes`, `linkFrames`)
about every 100 ms from the first picture to the walk's end and keeps the polls in the row (no client change: `view.bytes`
and `linkFrames` are the link's counters, `controller.js` `telemetry()`); (2) *nearby*'s `svc wifi disable` is issued at the
first picture (t = 0: loss about 0.4 s after it, inside 0.73 s, *derived*); (3) the void rule is read at the **loss**, Wi-Fi's
address removal in the phone's own events (`phone_net.py`, as sitting 1 logged it), not at the command: a round with
`held = window` at the last poll before the loss is void; (4) *on demand*'s "0.1 s after frame 8's ask" judged the same way.
What it removes: the `2 × r_max × t` rule and its `r_max`, which no longer decide anything.

**B2. A3 cannot rule the route out: no outcome has a bound, and the void rule voids the refuting event.** A3 says it
decides "whether keeping the page costs a phone enough memory or processor to rule the route out", and that "the bound is
the pre-registration's". The pre-registration it names (`client-cost-emulated.md` §The decision, *stated*) has two bounds,
and neither rules a route out on a phone: "within 1.2 × … memory and processor drop out of the family choice"; "at least
1.5 × … the phone's own check goes to the owner's list". The decision page's refutation is "an iPhone kills or freezes the
page kept at a study's peak, or the phone's memory ratio is far above the emulator's" (`decision.md` §4, *stated*): "far
above" is no number, and the emulator already measured 1.98 × with the page-kept route still recommended. So every A3
result leaves the route where it is. Worse, A3 voids "a sample past a kill": on the phone a kill of the page is the one
outcome that would move the decision. And A3 runs one 56-frame series (the emulator page's fixture), so it cannot show "a
study's peak". *Simplest form:* before the run, a phone decision table pre-registered by the cell's build row, with the
number the decision page will act on (a ratio, or the page's own PSS against the phone's memory class, the author's choice
stated with its reason), a kill or a low-memory kill of the page **counted as the refuting outcome**, and the fixture a
study's series in turn (or the largest demo series), named with its limit.

## Major

**M1. B1's "pays" number cannot be compared with what it is set against.** "*pays* → the measured wait is the number the
native first version must beat (*FV* §2 predicts 0.32–0.74 s + `D_os`)": a step's wait is what is left after the frames held
ahead are spent; *FV*'s band is the time to a first frame on the new path. The rows hold no arrival time (*the read* §2 a).
The polls of B1 (1) give the browser's own recovery, the first rise of `view.bytes` after the loss: that is the number to
set against *FV*'s band and against B3. Also report per round the margin at the loss, (window's first frame not held −
cursor) × 0.937 s, so a "rides it out" verdict carries its scope (it hid a recovery of r s behind m s held).

**M2. A4's WebView arm voids what it should report.** "*Void:* as §D (`crossOriginIsolated` false …)". In the shell's
WebView, not being cross-origin isolated is a cost of the route (*VS* removed the start-up guard for that reason on iOS;
on Android it isolates through `Document-Isolation-Policy` and an allowlist "where the WebView offers it"). In the WebView
arm a false `crossOriginIsolated` is a result, reported with the WebView's version, not a void.

**M3. B3's arm `F` in place of `D1` rewrites a pre-registered rule.** `native-migration.md` §5.3 fixes two rules on D1:
the loss rule (D1 − E-os on the fill) and "Wi-Fi appears: *make-before-break reconnect is preferred* if E-os − D1 is ≥ 0 in
at least 9 of 12 pace rounds" (*stated*). `F` is make-before-break at Wi-Fi's return, so with `F` as D1 the second rule
compares migration with a make-before-break reconnect, a question no page pre-registered. The file's rule: "An existing
protocol is run as written, not rewritten." *Simplest:* `F` beside `D1` (one arm more per round, about +0.6 GB, *derived*
from 2.4 GB over the cut's arms, not checked against the short-sitting page), or the rule re-registered before the run.

**M4. The decision page's §Owed is not placed.** `decision.md` §Owed on a phone lists five items "to the native phone
plan's list"; the page says "None yet". Item 1 is B1 (with M1, the stay-in-the-browser arm the skeptic's case asks for);
item 4 is A3; item 3 needs an iPhone. **Item 2's keep-alive arm on migration** and **item 5, "the page's WebSocket inside
the app on a network that drops UDP"**, are on no sitting. Each placed, or dropped with its reason.

**M5. V keeps 5.0 GB, the largest share, without saying what it decides now.** H and sitting 2 are dropped because no
outcome leads to a build for a browser-only reader; V ("the browser viewer's waits on both hosts") gets no decision under
the direction. The brief: "Browser-only cells go last or are dropped, each with its reason." Give V its decision or drop it.

## Minor

* **m1.** "two groups of 8, about 7.4 MB": the rows say a window of 10 frames, 7,378,024 B (`view.window`, `fillView.bytes`),
  as *the read* §2 a does ("10 frames (7.4 MB)").
* **m2.** A's 150–210 min: its parts sum to 170–210 (30 + 35 + 45 + 60–100).
* **m3.** The table gives A no lab host, while APP-SHELL-PHONE-CELL's brief serves A1's frames "from the lab host's
  `series-server --raw-quic`"; *VS*'s "the host" is the machine the emulator ran on. Say which, and if the lab host, A holds it.
* **m4.** Sitting 2's drop: B1 decides reading pace only; the decision page says that if the browser hides the switch "the
  app's case shrinks to jumps and the open", and the browser's cost on a jump after a switch is then measured nowhere. Say so
  in the drop's reason.

## Verdict

Two blockers (B1, B2) and M1–M5. Not ready to hand to the owner as the phone's order. Fix row PHONE-PLAN-NATIVE-FIX and its
review appended. Because PHONE-SWITCH-FRAMES-OWED was already started when this was written (status file `started`, 20:4x
UTC), its brief, and those of APP-SHELL-PHONE-CELL and NATIVE-FIRST-VERSION-PHONE-ARM, carry an amendment line pointing at
B1/M1, B2/M2 and M3, so the build follows the corrected form without waiting on the page.
