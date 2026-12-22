# LAB-OUT-OF-PRODUCT-FIX-REVIEW: findings, 2026-12-22

Blind review (this session wrote none of PR 637, its review or its fix) of `claude/lab-out-of-product` b1c7a996f..fa51d36bc
(five commits: cc8173018 m1, b69ccf6d3 m3, 5cb84aa13 m4, e5088d728 m5, fa51d36bc the line doc), against the FIX brief and
`docs/queue/LAB-OUT-OF-PRODUCT-REVIEW/findings.md` m1 to m5.

Fixture: a cloud container, Node 22, cargo; no wasm-pack, no docker, no browser run here, so the full `scripts/gate.sh` was
not run. No CI check run exists on fa51d36bc (read via the API: none); the branch is not `claude/release-*`, so `gate.yml`
does not run on it.

## m1: callers checked again (read, here)

* `git grep` at fa51d36bc for `frame-clock/sources`, `LAB_SOURCES`, `sources.test`: only two prose lines in `docs/` (the
  evidence page's and C8's pointers to history). No import, no script, no gate step.
* Every `.play(` and every `source` passed to the cine: `viewer.js` (default `timeout`), `lab/viewer/levers.js:83`
  (`"timeout"`), `view.test.mjs` (`"posted"`, default). `clock.js` keeps `timeout` and `posted`; nothing names `raf`,
  `channel` or `wait`. On `claude/release-v0` 524e57ed0 `LAB_SOURCES` and `frame-clock/sources` occur nowhere.
* b1c7a996f holds both deleted files (`git cat-file -e`), so every pointer to it is true.
* `scripts/gate.sh` loses only the `sources.test.mjs` line; ISOLATION-NEED's status file carries the note (21:45).
* m2 falls with m1, as the brief allows.

## Nothing outside m1 to m5 (read, here)

`git diff --stat b1c7a996f fa51d36bc`: 11 files, +21 −166, each in m1 (sources.js, its test, gate.sh, clock.js's line,
ARCHITECTURE ×2, client/design, frame-clock evidence, paths-inventory C8's plan item 6), m3 (`client/paint/README.md`),
m4 (paths-inventory C8), m5 (`planner.rs` `Fill::new`) or the line doc (`docs/lines/codecs.md` #637's row). No product
behaviour changes. Merges with `claude/release-v0` 524e57ed0 without conflict.

## Claims rerun (measured, here)

| claim | rerun |
| --- | --- |
| `cargo test --lib` default 159, `lab-levers` 177 | 159 passed, 177 passed |
| m5 is one literal, each build needs its arm | mutant: `cfg` dropped → default build fails (E0433, E0560); field dropped → `lab-levers` build fails (E0063) |
| clock, view, view-worker, frame-clock measure, viewer levers tests | all pass |
| `check_lab_absent.sh`, `comment_budget.sh` | pass, pass |

m3's wording quotes the review's 2 of 3 runs as measured, which is what the review measured; not rerun here.

## Findings

No blocker.

* **n1, nit.** `clock.js`'s `SOURCES` line now carries history ("deleted unrun, last at b1c7a996f") which `CLAUDE.md`
  §Comments places in `docs/`; the brief asked for the pointer, and the evidence page it names says the same. A plainer
  line: "The tick source the worker runs on its own: docs/client/evidence/frame-clock-in-a-worker.md." Not a fix row.

ready to merge: `claude/lab-out-of-product`, fa51d36bc (PR 637).
