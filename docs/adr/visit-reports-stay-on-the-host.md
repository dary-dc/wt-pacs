# ADR: visit reports stay on the host

**Status:** accepted · **Date:** 2026-12-19 · **Whose:** the owner ·
**Related:** [`telemetry-in-production.md`](telemetry-in-production.md) (what a report holds and when it is sent),
[`../../deploy/README.md`](../../deploy/README.md) §Visit reports (where it is kept, how it is read)

---

## Decision

A visit report stays where nginx's receiver writes it, one line of the host's append-only `visits.log`. Nothing copies it
off the host and no database holds it, for now.

## Supersedes

The owner's word of 2026-12-18, "every user's report is kept and copied off the host, automated visits not", reversed the
next day. Kept: every report is kept, and automated visits are not.

## Why this page

The 12-18 wording outlived its reversal: a design for keeping every report off the host was written for it (PR 570, open,
nothing built), and a deployment study of 12-23 lists "copied off the host" among the owner's needs (PR 740, its §1, R13).
A question about where reports go starts here.

## What brings it back

The owner named no condition beyond "for now". A return starts from PR 570's design.
