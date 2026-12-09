# `View`'s lab calls behind one door

**The question.** Decision D2 of [`../../design/api-v0.md`](../../design/api-v0.md) §4: can the calls only the lab and the
viewer check make on `View` (`ledger`, `check`, `cine`, `repaint`, `close`) go behind one `View.lab(kind, args)`, with
`tick` and `valueAt` deleted, and the gate's behaviour checks still pass? A probe, **not a decision**: nothing here is merged;
the owner reads it.

**Protocol** (written 2026-12-09 by the worker that ran it, before the runs). Branch `claude/api-v0-d2` from `claude/release-v0`
`5ae01d87e`. Three commits, in order: `tick` out (`git cherry-pick -x fa44282b1` from `claude/delete-lab-hooks`); the door (option
V2); `valueAt` out. After each, `scripts/gate.sh` whole (browser steps included), what broke and why. The door's own test is
mutated. The product's surface on `View` counted before and after.

**Fixtures and their limits.** Results pending.
