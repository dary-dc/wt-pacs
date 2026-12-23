state: done
started: 2026-12-23 00:08 UTC
heartbeat: 2026-12-23 00:19 UTC
by: NAaf5CeZ
outputs: findings on claude/work-ledger a82a367d3; reviewed claude/server-flags-trim 1793b2742, PR 689

## Plan

Decided: a blind code review of `claude/server-flags-trim` (PR 689, `1793b2742`) against SERVER-FLAGS-TRIM's brief and
plan, by §Reviews (`docs/queue-measure-2026-12-22.md`); not merged. Steps, simplest first:
1. Diff `claude/release-v0`..branch: each change mapped to brief items (1)-(4); anything outside the brief named.
2. Claims rerun: series-server tests default and `lab-levers`; carrier; absence check on parent (fails) and branch (passes);
   `cargo build --workspace --all-targets`; lab workspace build; comment budget.
3. Mutants redone: the lab-levers flag test, the probe constant/hang test, the carrier old-names test.
4. Deploy files grepped: no flag a deploy passes changes; `run_wire.sh` reason read.
5. Simpler form looked for (e.g. the `pub` narrowing, the LabLevers carry).
Checked by: findings in `docs/queue/SERVER-FLAGS-TRIM-REVIEW/findings.md`; ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-23 00:15 UTC: claims rerun green (tests default/lab-levers/telemetry/classify/image feats, carrier, study-db, ws build excl. from-parser [needs libopenjph], lab ws; warnings same as parent); next: absence check parent vs branch, mutants, findings
2026-12-23 00:09 UTC: diff read (release-v0 524e57ed0..1793b2742, 23 files); next: rerun tests default/lab-levers, carrier, absence check parent vs branch, workspace + lab builds, then mutants; scratch branch review-sft locally
2026-12-23 00:08 UTC: claimed. Next: the brief.

## Result

Done: no blocker. **ready to merge: claude/server-flags-trim, 1793b2742** (draft PR 689 into `claude/release-v0`; not merged, by the row). Findings: `docs/queue/SERVER-FLAGS-TRIM-REVIEW/findings.md`.
Measured here (one cloud container, behaviour only): series-server tests green in default, `lab-levers`, `telemetry`, `lab-classify` and the lab image's feature set; carrier, study-db green; workspace (less `from-parser`, which needs libopenjph here and is untouched) and lab workspace build; warnings identical to the parent's; comment budget ok.
The absence check fails on the parent's binary (both flags found) and passes on the branch's. A lab build started as `run_wire.sh` starts it reaches `ready` with `send_window=2000000`; no deploy file passes either flag.
Five mutants redone (both carries in `apply`, the flag back in the default build, the probe at 6 s, the carrier's old names as aliases): each killed by its test.
The census's two exceptions confirmed: `fod::MAX_FOD_LEN` private breaks series-server (E0603); `ReadStats` is read by `lab/container-bench`. The absence grep belongs in `check_telemetry_absent.sh`, as done, not `check_lab_absent.sh` (that one checks lab sources, not flags).
Not rerun: `run_wire.sh`'s browser arms (unbuilt bundles); the gate stops at its WASM prerequisite here; CI shows no run on 1793b2742. No line doc changed: a review with no output branch.
n1 (nothing to do here): `server/Cargo.toml`'s `lab-levers` comment names four of ten flags, stale before this change; it points to `server/README.md`, which lists all ten.
For the owner: the change does what it says. The two tuning flags no deployment uses now exist only in the lab's build, the probe and the carrier lose a needless option and a mismatched spelling, and the server's library shows only what other code uses. Nothing a deployment passes or a reader sees changes, so it can go into the release branch as is.
