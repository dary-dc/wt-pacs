# GATHER-STUDIES-REVIEW: blind review of `claude/release-gather-studies` `55da266aa` (draft PR 624)

Reviewed 2026-12-22 by a session that wrote none of the work, against GATHER-STUDIES' brief and plan
(`docs/queue-measure-2026-12-22.md` §GATHER-STUDIES, §Reviews). Not merged (the row says so).

**Verdict: no blocker. Ready to merge: `claude/release-gather-studies`, `55da266aa`** (into `claude/release-gather-product`, at the owner's word).

## Checked (each rerun here, not read from the PR body)

* **Each merge at its reviewed commit.** The second parent of all 19 `--no-ff` merges equals the commit the brief names
  (601, 614, 600, 597, 595, 607, 610, 611, 612, 613, 618; 603 left out), and for the rest the commit its last review
  passed: 602 `ecd39bce5` (PR head `90e692e50` adds only a line-doc commit), 615 `33756f7cc` (PR head `6b7c7a89a` adds
  three unreviewed commits, rightly left out), 617 `183f9c832`, 606 `23048eb7b`, 599 `16d3d984f`, 598 `b32a2cc05`,
  608 `110ba2809`, 616 `8d6648d3d`. For each merge, the commits it brings (`git rev-list M^1..M^2`) are no more than
  that PR's own against its base: nothing unreviewed rides in from 606's or 618's stacked bases.
* **Product directories.** Against #623 (`822bfd511`): `server/src` and `ingest/` unchanged; `client/` changes only in
  `transport/downloader.js`, `consumer.js` (two `LAB_KEYS`) and `downloader.test.mjs` (#583's and #602's lab options,
  off unless asked: with `networkChange` unset `networkChanged()` ends in `watch()` as before) and `client/README.md`.
* **Left out, named.** #603 (`3f1c108eb`, reviewed, no blocker; adds `server/src/transport/lab_get.rs`) and #605; the
  six one-run workflows and two `env.txt`, each document pointing at its commit (every `.github/workflows/*.yml` the
  tree cites and lacks is marked "not carried into the release").
* **Conflicts, both sides.** A script listed every line either side added (against the merge base; for
  `lab/switch-client/` against #585's `3687932f5`) that the merge lacks. All are explained: rewordings that keep both
  sides (599/600's §5 note, #597's 0-RTT line, the test's summary line), the line docs' rewrite (longer text at
  `f09556301`), and run.rs's carried make-before-break on `Path`. One exception, m1.
* **Tests.** `node client/transport/downloader.test.mjs` ok; `lab/session-survival/handover_test.py` 41 ok;
  `cargo test -p switch-client` 24/24 on 3 of 4 full runs (m2); `scripts/comment_budget.sh` passes; line docs
  12 108–12 282 bytes, all under 12 288. CI: `gate` and `deploy` green on `55da266aa` (run 51079709247).
* **Mutants on the merge's resolution** (run.rs): never taking make-before-break fails
  `a_reconnect_beside_a_live_old_path_lets_the_old_connection_finish`. Two survive, both also on the source branches (m3).

## Findings

* **m1 (minor).** `docs/lines/release.md` lost #595's and #598's in-flight entry at merges `ff17562a4` and `547f947ea`
  ("keeps the gathered product's trimmed text"). No line doc now says the owner's read of the paths inventory's
  proposals and §Product and lab is owed; `transport.md:101` lists both only as gathered. The PR body's "both sides were
  kept wherever they added text" does not hold for this file (the merge commits say so). Fix: one line in
  `release.md` §In flight at the next edit.
* **m2 (minor).** The gate does not run `lab/switch-client`'s tests (`scripts/gate.sh:383` names five lab packages), so
  CI's green says nothing of the three-way merge of `run.rs`. Here the first full run failed
  `a_dark_path_under_a_fast_pace_is_a_change` (a 1 s dark path under a 50 ms pace, during a cold build), then passed in
  3 full runs and 8 alone: timing-sensitive under load. Add the package to the gate's lab line when that test is steadied.
* **m3 (minor, from the reviewed PRs).** Mutants that survive on the tip and on their source branch: `still_assigned(...)`
  replaced by `false` in the OS trigger (tip; #613 `176e71c2c`), and `self.path = next` dropped after a re-dial (tip;
  #615 `33756f7cc`). No test pins the `old_stays` flag's source or the path's update after a reconnect.
* **n1.** `client/transport/downloader.js` cites a queue page (`docs/queue/SWITCH-ARMS-ADVOCATES/page.md`) from product
  code, against CLAUDE.md §Names; as #602 was reviewed.
* **n2.** The PR body says `client/README.md` has "#583's lines and four stale doc lines that #595 corrected"; against
  #623 it differs by one two-line paragraph (`pixels`: transferred is the default).

Fixtures and limits: this container, no built WASM transport, so the gate itself was not run here (CI's run is the
check); Rust tests on one 2026-12-22 build; no phone, emulator or lab host.

## For the owner

PR 624 puts the 12-22 lab tools and studies on one branch over #623, each at the commit its review passed; nothing in
the server or ingest changes, and the client changes only by two lab options that are off unless asked. Nothing was
found that should stop it. Your decision: #603 was in the list to gather but adds a lab-only GET path to the server's
code, so it was left out and waits beside #623 for your word on whether lab paths may enter `server/src`.
