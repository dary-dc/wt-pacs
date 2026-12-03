state: started
started: 2026-12-03 15:11 UTC
heartbeat: 2026-12-03 15:15 UTC
by: kNmYuXGp
outputs: claude/scroll-feel (from claude/eval-release c5b811b9b)
## Resume
Pushed: the four modes in client/view/controller.js (#target, #path, #stepped), plumbed through view.js, view-worker.js, viewer.js; the decode floor (opts decodeAtLeastMs) from claude/view-feel's lab/devices/feel/decode-floor.patch. Unit tests green.
Next: a browser check (lab/viewer/scroll-feel-check.mjs) on a crafted 60-frame series, each mode, decode floored at 135 ms, judged from view.scrollLog(); then docs/queue/SCROLL-FEEL/instructions.md for the owner.
