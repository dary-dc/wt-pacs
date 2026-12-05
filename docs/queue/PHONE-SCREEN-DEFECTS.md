state: started
started: 2026-12-05 17:06 UTC
heartbeat: 2026-12-05 17:18 UTC
by: MfL9soLQ
outputs: claude/phone-screen-defects 1593bf0a5 (from claude/release-2026-12-04 at abc59e2c7)
## Resume
Claimed. Next: read docs/lines/client.md §In flight on claude/release-2026-12-04, branch claude/phone-screen-defects from abc59e2c7, reproduce the three defects in headless Chromium (320/360/412, portrait and landscape), fix, diff boxes against base, desktop unchanged at three widths.
17:25: branch claude/phone-screen-defects made from abc59e2c7 (not yet pushed); prerequisites building (README §Prerequisites). Defects read: in tap mode #counts is absolute at bottom base+8px with a 20 px slot (index.html); unfolded it writes full words (strip.js write()) and wraps upward over the panel's foot. Next: measure at 320/360/412 portrait+landscape with a 515-frame series and with worst-case three-digit counts, then fix.
17:55: base measured (515-frame copy of the contract's grey-16, headless Chromium, touch emulated): at 320 px the counts wrap to two lines even folded ("515 memory 0 cache 0 coming 0 not asked") and cover the panel's buttons and the picture's last 20 px; unfolded at 360 and 412 the same. Fix pushed: --counts measured by a ResizeObserver in viewer.js (makeRoom, shared with --bar), --edge takes it. Next: count picture resizes during a fill at 320/360; desktop and metrics rule A/B (445a01d5e's line reverted vs as is); claims in check.mjs --phones; mutate; gate.
