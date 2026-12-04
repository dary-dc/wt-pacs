state: started
started: 2026-12-04 00:46 UTC
heartbeat: 2026-12-04 00:53 UTC
by: 6RVUSe1y
outputs: (none yet)
## Resume
Merged claude/release-next-fix into claude/release-2026-12-03 locally (07380e643, not pushed); gate whole running on it. Found so far (measured, the page's own CSS and DOM in headless Chromium): at 320 to 393 CSS px the folded bar's height follows the lossless button's hidden flag (54 against 82 px), so the picture's canvas changes height each time the button shows or hides. Next: confirm on the running page (a scratch copy of check.mjs with --shift, grey series), then the verdict; a blocker appends RELEASE-NEXT-FIX-2 and its review and does not merge.
