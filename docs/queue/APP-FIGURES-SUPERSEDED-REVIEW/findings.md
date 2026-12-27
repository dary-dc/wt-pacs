# APP-FIGURES-SUPERSEDED-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/app-figures-superseded` at `d210fbe6c2`, draft PR 1073
into `claude/app-docs-gather`, against its brief and plan. Text only, nothing run. 2026-12-27.

**Sample.** `docs/app/README.md` §Each choice and the runs under it has 12 rows. Five were drawn with
`random.Random(20261227).sample(range(1, 13), 5)`, which gave rows 2, 6, 10, 11 and 12. Each was traced again to the
newest run of its arm: in `docs/` at the PR's tip, and in `docs/queue/` and `docs/phone-rows/` on `claude/work-ledger`
(every status file written since 2026-12-26 18:00 UTC whose name touches links, shells or iOS).

## The five rows, traced

| row | choice | traced to | holds? |
| --- | --- | --- | --- |
| 2 | on Android: shared memory with its journal, then the port, the scheme, the loopback last | `docs/phone-rows/raw/2026-12-26/links-phone/verdict.json`: `journal` 6.245 and 30.916, `port` 8.447 and 33.716, `ws` 16.457 and 43.335 s a GiB (decode off, then on). `PHONE-LINKS-2026-12-26.md`: `wt` stalled in 3 of 4 visits. No later phone run of the links (only `2026-12-27/route-a-cost`, which ran the loopback link alone) | **yes**, figures exact. m2 |
| 6 | no link binds the network's speed | `local-link-cost.md` §6 (2026-12-22, `phone-sitting-1/app-shell-probe/`): scheme 10.98, port 3.52 ms. The network's 53–65 ms is §1's (2026-12-10, `sitting-cellular`, LTE). The 12-26 sitting's asked-frame times have both ends on the phone, so they are not a link's own hop and do not overtake §6 | **yes**. m1 |
| 10 | the plain system web views as A's shell | `viewer-in-tauri.md` §Which shell leads (derived, 2026-12-25), over counted runs 51683813039 (iOS, 12-24) and 51718621527 (Android, 12-25), behaviour only. Later: Capacitor and React Native equal to the plain shell (12-27), and the plain shell's Android paint one level off (ANDROID-PAINT-ONE-LEVEL-CAUSE; its fix is PR 1062, not merged) | the row holds, but the same page contradicts it: **B1** |
| 11 | where A fails on the iPhone, C before B | `routes-by-channel.md` "Changed" item 1: the owner's 12-25 rule. No run ranks B against C. Both ran exact on the iOS 26.2 simulator, behaviour only (README §Results row 1) | **yes**, theory alone. m3 |
| 12 | iOS undecided until an iPhone is at hand | No device run of an iPhone anywhere in `docs/phone-rows/`. IPHONE-PAINT-CORRECTED and IOS-PAGE-TWO-HEIGHTS-FIX ran on simulators. IPHONE-NAMED-BUFFER-LIVE (started, a runner) is not a device | **yes** |

## Blocker

**B1. The README says Tauri was not run, three times, and its own new row 10 cites Tauri's runs.** At `d210fbe6c2`:

* `docs/app/README.md:154`, §The shells of A, Tauri 2's trial cell: "not run; viable by its sources (*WT* §3.3)".
* `:376`, §What is not in yet: "Tauri's, read and not run".
* `:410`, §In plain words: "Tauri is read, not built".

Against these, `lab/viewer-tauri` exists, and `docs/native/evidence/viewer-in-tauri.md` reports counted runs:
iOS 51683813039 at `237c79112` (12-24) and Android 51718621527 at `c1926eb45` (12-25), measured, behaviour only.
Row 10 (`:316`) rests on exactly that trial: "level with Tauri on behaviour". So the page now holds both readings.
This is the brief's case: a choice's "why not" ("not run") that a run had overtaken, here the Tauri trial. The
three lines are on the base already. But the brief sweeps `docs/app` for every "why not", and the new table makes
the contradiction one screen apart. What that run did not cover: the viewer's paint check, our link, a phone.

## Minor

* **M1. The emulator's 1.98 × is still quoted where its own recomputation gives 1.90 ×.** `client-cost-emulated.md`
  §Recomputed 2026-12-25 gives K ÷ C at peak as 1.90 × (1.71–2.05), with other apps' processes taken out. The PR
  touched these sentences, but they still give 1.98 × as the figure: `decision.md:270`, `routes-compared.md:139`,
  `routes-without-a-link.md:22`, `resources-by-route.md` §4. `decision.md:293` and `README.md:281` use 1.90, so
  `decision.md` gives both. No choice moves on it (*derived*). It is the same class as the brief's 1.30, and outside
  the five rows drawn.
* **m1.** Row 6's run cell reads "12-22" alone. It names neither the probe's rows (`2026-12-22/phone-sitting-1`) nor
  the network figure's run (2026-12-10, `sitting-cellular`, LTE, another evening), which the rule a choice names
  beside it asks for.
* **m2.** Row 2 places "the scheme" on Android between the port and the loopback, but no Android figure supports
  that place: the README's link table says the scheme on Android "stops at nested workers". The cell could say the
  scheme's place is the owner's rule only.
* **m3.** Row 11's "none measured" could read "behaviour only (B and C exact on the iOS 26.2 simulator); nothing
  ranks them".
* Aside, not of this PR: in `PHONE-LINKS-2026-12-26.md` and `page-kept-whole.md`, `shared` decode on counts 1 round
  (1 miss, the battery at 40.1 °C). The raw `verdict.json` counts 2 visits and 0 misses (30.935). The record's rule
  is applied after `verdict.py`. The pages follow the record.

## Also checked

The corrections quote the old words in place: `decision.md` (4 places), `routes-compared.md`, `native/design.md`
and `local-link-cost.md`, each read in the diff. `decision.md`'s "Chrome's 1.11 × and 0.95 ×" is the README's
0.90 × and 1.05 × inverted, so they agree. The diff touches only `docs/app`, `docs/native` and `docs/lines/app.md`.

## Verdict

Not ready to merge: B1. The fix rows APP-FIGURES-SUPERSEDED-FIX and APP-FIGURES-SUPERSEDED-FIX-REVIEW are appended
to `docs/queue-measure-2026-12-22.md`. Nothing was merged.
