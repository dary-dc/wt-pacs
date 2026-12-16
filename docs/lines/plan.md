# Plan: the demo path, one path into main, a unified repository

Last verified 2026-12-16 against `claude/release-v0` `71550b59b` (LINE-DOCS-RELEASE: the file in
`claude/worker-usage:docs/design/worker-usage.md` N4's order, finished entries left to git; each removed entry is a line
of `claude/work-ledger:docs/queue/LINE-DOCS-RELEASE/map.md`, and the plan as written on 2026-11-10 is `git show
71550b59b:docs/lines/plan.md`; PR states by `gh api` 2026-12-16 about 03:05 UTC).

## Plan

Not written. The plan of 2026-11-10 (the demo path D0–D10 to 2026-11-13, M1–M6 into `main`, U1–U24 line by line,
O1–O14) is superseded: the demo ran on `claude/core`, the lines were unified by merges into `claude/unified`
(`claude/work-ledger:docs/queue-merge-2026-11-15.md`), and the release is `claude/release-v0` (PR 509 into `main`,
[`release.md`](release.md)). A new plan comes from the owner's design session (worker-usage.md N2).

## Goal

One path into `main`, each merge reviewed by a session that did not write it, and a repository unified enough that
unsupervised work starts from one clear state (the owner, 2026-11-09).

## In flight

* Nothing runs under this plan. What it left open is below. The archive index (O7) became a policy proposal for the
  owner (`claude/work-ledger:docs/queue/ARCHIVE-POLICY-TRADEOFF.md`, `DISCARDED-RECORD*.md`); the PR bodies' "Generated
  by" lines (O14) wait for the owner's yes; one name per concept (U20) is the remaining TERMS-DK renames
  (`claude/work-ledger:docs/lines/coordination.md` §Resume 2026-12-15, *After the release*).

## PRs

The PRs this plan named that are still open (19), with the action it proposed; each close is the owner's.

| PR | branch → base | the plan's action |
| --- | --- | --- |
| #37, #39, #40, #96 | pre-rebuild history (`ccr-10b47d42-tr6zpv`, `project-thread-9jumbi`, `-212`, `wip-276-ONEQUEUEPRODUCT`) → `av1-unified-mainbase` | close; archive (U12, O12) |
| #205, #217, #257, #214 | notes "not to merge" (`day-summary-2026-10-27`, `merge-order-2026-10-28`, `-10-29`, `viewer-spike`) | close; archive (U15, O6) |
| #193, #215 | `viewer-requirements`, `viewer-a-step1` | close (U18, O6) |
| #255, #297, #300 | `line-viewer` → `main`; `viewer-seam`, `viewer-seam2` → `line-viewer` | keep, parked (U18) |
| #265 | `core-exp2` → `core` | close; archive after M3 (U4) |
| #303 | `core-onepass` → `core` | close: it lacks mainbase's signed 8-bit range fix (U21, M3) |
| #309 | `av1-paint-depth` → `av1-unified-mainbase` | archive: no reduced-depth preview (U11); kept out of `claude/unified-codecs` (call M6) |
| #327, #328, #330 | `oq-client-fixes`, `oq-depth-cut`, `phone-setup` → the demo's bases | close as carried (D5); their branches are in the release |
| #332 | `av1-noise-ratio` → `av1-noise-point` | keep: a protocol not yet run (U10; [`codecs.md`](codecs.md) §Owed runs) |

## Owed runs

None of its own.

## Waits for the owner

Closing the PRs above (O6, O12); the PR bodies (O14); the archive policy (O7). The plan's other questions are read as
superseded by the unification by merges (*not checked one by one*).

## Pointers

The plan as written, with its state of 2026-11-10, its tables and its UNSURE items: `git show
71550b59b:docs/lines/plan.md`. The inventory it rests on: `claude/repo-inventory:docs/inventory-2026-11-09.md`. The
unification by merges: `claude/work-ledger:docs/queue-merge-2026-11-15.md` and `docs/queue/MERGE-*`.
