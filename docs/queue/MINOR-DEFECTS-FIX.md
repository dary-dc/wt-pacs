state: done
started: 2026-12-22 16:31 UTC
heartbeat: 2026-12-22 16:42 UTC
by: LDh4RWp2
outputs: claude/minor-defects-fix, f9d6e6557, PR 636

## Resume

2026-12-22 16:41 UTC: tests 741f1abf8, fixes f9d6e6557 on claude/minor-defects-fix, server+client tests green; next: draft PR into claude/release-v0, then done
2026-12-22 16:39 UTC: S1 S2 S3 C1 C4 still true at release-v0 55da266aa; five failing tests at 741f1abf8 on claude/minor-defects-fix; next: the fixes (S3 in review M1's form)
2026-12-22 16:31 UTC: claimed. Next: the brief.

## Result

The five minor defects of `docs/queue/DEFECT-HUNT/page.md` (S1, S2, S3, C1, C4), all still true at `claude/release-v0` `55da266aa`, are fixed on `claude/minor-defects-fix` `f9d6e6557` (draft PR 636 into `claude/release-v0`). Each test failed before its fix (`741f1abf8`, tests only).
S2, S3: a read abandoned by a seek, or in a recycled tile slot, no longer fails the frame asked next. The tile form is review M1's, tightened: go on only when the slot is cleared (no read, no frame held).
S1: the loss bound's growth saturates. C1: a run ending by failure wakes the cache's writes. C4: a lost level frame is named by its slice.
Docs: `docs/adr/disk-access.md`'s open item corrected in place (its "a session ends on the first error either way" was wrong); `docs/lines/metadata.md`.
Fixtures: unit tests only (synthetic 4–5-frame bundles, the store's fail-reads lever, stand-in OPFS, transport and decoders). The tile fix is shown on the pool path only; the ring path compiles and is checked by reading only. No browser, network or phone.
Gate: `--quick` stopped at the transport WASM prerequisite (no wasm target here). Ran instead, green: server tests (173), downloader and controller tests, comment budget, client type-check. CI's gate is the full run.
No overlap on the same lines with `claude/jump-wait` in `downloader.js`.
For the owner: five small bugs are fixed. The one a reader could meet: a frame skipped past that failed on disk ended the viewing session. No decision is asked.
