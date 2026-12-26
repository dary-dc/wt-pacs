# ADR: an unchecked hardware view is no argument against the phone's hardware decoder

**Status:** accepted · **Date:** 2026-11-23, widened 2026-12-06 · **Whose:** the owner ·
**Related:** [`../decode/hardware.md`](../decode/hardware.md) (the decoder's evidence),
[`exactness-in-production.md`](exactness-in-production.md) (what is checked: the exact frame)

---

## Decision

The phone's hardware decoder for the DBT view is **tried, not dropped**. The view is a preview and claims nothing, so a
painted view with no digest is no argument against a decoder; "not measured" is a reason to measure. The exact frame is
still checked before it is marked *Lossless*.

## The owner's words

* 2026-11-23, for the demo: "we will accept hardware decoding and not checking. So the OQ badge or symbol that we will
  show will be about the view, not the checking anymore."
* 2026-12-06: speed is reason enough to try it, and an unchecked painted view is already accepted elsewhere (element
  playback), so "no digest" is no argument against it.

## Why this page

A verdict reviewed on 2026-12-06 recommended discarding the decoder for the first release, in part because its view
could not be checked; the owner withdrew it the same day, and the arm and its phone cells were pre-registered on
`claude/hardware-table` (`a110a99a6`, `docs/decode/hardware.md` §23; the arm `2c7e27482`, `9aff2b1bd`). A page that still asks whether an unchecked hardware view is acceptable is
answered here.

## What brings it back

Nothing is set aside here: whether the decoder is used is decided by its phone cells ([`../decode/hardware.md`](../decode/hardware.md)), not by the check.
