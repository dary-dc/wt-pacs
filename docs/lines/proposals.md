# Proposals

Last verified 2026-12-16 against `claude/release-v0` `71550b59b` (LINE-DOCS-PROPOSALS: the file in
`claude/worker-usage:docs/design/worker-usage.md` N4's order, finished entries left to git; each removed section is a
line of `claude/work-ledger:docs/queue/LINE-DOCS-PROPOSALS/map.md`, and the whole file as it was is `git show
71550b59b:docs/lines/proposals.md`). Not a line of its own: the demo path's proposals of 2026-11-10 to 11-13, their red
team and second round (PR 358), whose findings and decisions now live in [`../client/`](../client/design.md).

## Plan

Empty: by the design, a line's plan comes from the owner's design session. This file has no line to plan for.

## Goal

Keep findable where each of the 11-13 proposals went, and what of them is still open.

## One view

| proposals (old §) | where the finding lives now | verdict there |
| --- | --- | --- |
| P1, R2, R4 | [`congestion-controller.md`](../client/evidence/congestion-controller.md) | BBR holds for random loss; R4 (a 32-packet window under BBR) withdrawn |
| P4 (a 32-packet window under Cubic) | `71550b59b` §P4 only | withdrawn: a tie under loss |
| P2, R1 (§P2, §Round 2 *Tiles at equal quality*) | [`decode-speed-of-the-optimal-quality-picture.md`](../client/evidence/decode-speed-of-the-optimal-quality-picture.md) | tiles not ready by R1's rule |
| P3, R3 | [`wake-before-lossless.md`](../client/evidence/wake-before-lossless.md) | holds as plumbing |
| P5, R0, §Red team's spread | [`measurement-noise-floor.md`](../client/evidence/measurement-noise-floor.md) | P5 withdrawn, kept as the A/A floor |
| P6, R5 | [`dav1d-fetched-on-need.md`](../client/evidence/dav1d-fetched-on-need.md) | form (c) meets rules (1), (2) |
| I1, I2, I3 (§Integrity) | [`optimal-quality-reconstruction-digest.md`](../client/evidence/optimal-quality-reconstruction-digest.md), [`integrity-model.md`](../client/evidence/integrity-model.md) | I2 not adopted at the ingest by I2-RUN's rule |
| S1–S8 (§Simplify) | `docs/reviews-2026-11-13.md` §4 | S1, S3, S4, S6, S7 done; S2, S5 the owner's then |
| H1–H3, FD1–FD3, F1, F2, T1, N1 (§Consolidated) | the client's §Decided ([`../client/design.md`](../client/design.md)): the resolution preview, the cache, only a lost ask asked again, telemetry, the host network | decided 11-14 to 12-01 |

## In flight

Nothing. No row of any open queue file names this file.

## PRs

Checked 2026-12-16 with `gh api`; none of these heads is an ancestor of `claude/release-v0` `71550b59b`.

| PR | what | state |
| --- | --- | --- |
| #368, #370 | I1–I3's build; the client load report | draft; listed in [`client.md`](client.md) §PRs |
| #375 | CLEAN-2, carried by `claude/unified` (`claude/work-ledger:docs/queue-2026-11-14.md`, CLEAN-2-REVIEW dropped) | draft into `claude/demo-fixes-2`; closing is the owner's |
| #376, #377 | a late decode deadline on a stopped page given again; the beacon's visibility record ([`hidden-page-decode.md`](../client/evidence/hidden-page-decode.md)) | drafts; the next phone round merges #376 ([`client.md`](client.md) §Owed runs) |
| #378 | a lost exact ask asked again (F1) | draft; the next phone round merges it ([`client.md`](client.md) §Owed runs) |

## Owed runs

None queued. Two questions stay open in their evidence, never queued: rule (3) of P6 against its reference arm's own
spread ([`dav1d-fetched-on-need.md`](../client/evidence/dav1d-fetched-on-need.md)), and why a larger first flight
slows `l` under quinn's BBR ([`congestion-controller.md`](../client/evidence/congestion-controller.md)). TILES-STEP
(P2's bar in code steps) is held, never queued (`claude/work-ledger:docs/queue-2026-11-14.md` §Trimmed 2026-11-18).

## Waits for the owner

* Closing or keeping #375, #376, #377 and #378, once the next phone round has run.

## Pointers

The scripts in `lab/proposals/` cite this file's old sections (§P1 to §P6, §R1 to §R5 and their amendments): read
them at `git show 71550b59b:docs/lines/proposals.md`. The 11-13 consolidation's sources: `docs/reviews-2026-11-11.md`
§4, `docs/reviews-2026-11-13.md`; the Fable proposals, [`../proposals/`](../proposals/).
