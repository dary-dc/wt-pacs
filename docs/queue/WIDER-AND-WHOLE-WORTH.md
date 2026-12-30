state: done
started: 2026-12-30 19:29 UTC
heartbeat: 2026-12-30 19:33 UTC
by: F5ZKuNE2
outputs: claude/work-ledger, ef7ad1c4d, no PR

## Resume

2026-12-30 19:29 UTC: Reading (1)-(2) on claude/release-v0 8f4e57e66: presets.js, downloader.js keep part, cache.js (every preset keeps decoded frames in OPFS), ask-model §12.14; next: count keep-only code, LIST-DESIGN page, viewers' docs, write docs/queue/WIDER-AND-WHOLE-WORTH/page.md on the ledger
2026-12-30 19:29 UTC: claimed. Next: the brief.

## Result

Theory and reading only, at `claude/release-v0` `8f4e57e66`: `docs/queue/WIDER-AND-WHOLE-WORTH/page.md` (ledger `ef7ad1c4d`).
Read: every preset, *nearby* included, keeps each decoded frame in the cache and reads it back before the wire, so a loop, a return and a second visit never refetch without them; *wider* and *whole series* add only frames not yet seen, and only where the series exceeds its memory window (`dbts_b1` alone among fixtures).
Their code: ≈ 80 product lines (≈ 64 in `downloader.js`), ≈ 230 test lines, ten special cases, a level-series refusal; in the ordered list a second kind of entry past D.
For (measured elsewhere, `dbts_b1`, 20 Mbit/s, one container): −0.4 to −1.3 s on a scroll and a link silence. Against: +98 ms on a far jump, ×3.5 just after the fill on LTE, +1.4 to +4.5 MB never seen, server packets ×1.30–1.94; *whole series* the whole series on a phone.
Other viewers (docs quoted): Cornerstone prefetches the whole stack when enabled; OHIF's study prefetch is off by default; Weasis downloads whole series at once (desktop).
No defect found: nothing to fix here. Scope: one series larger than its window, no phone; every "how common" not known.
Owner's decision: keep both, keep *wider*, remove both, or remove both and fold a 2 s one-way look-ahead into the default (keep-ahead-depth §9.2.1). Theory favours removing *whole series*; *wider* holds the one measured benefit.
