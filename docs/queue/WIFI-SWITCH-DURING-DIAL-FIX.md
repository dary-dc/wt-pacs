state: done
started: 2026-12-23 16:44 UTC
heartbeat: 2026-12-23 17:14 UTC
by: T6AKbftJ
outputs: claude/wifi-switch-during-dial-fix 40a9057be, PR 766

## Resume

2026-12-23 17:06 UTC: 2026-12-23 17:06 UTC: fallback-check 51385834037: release arm green, fix arm running. PR body at hand; then draft PR into claude/release-v0, ledger done.
2026-12-23 16:57 UTC: 2026-12-23 16:57 UTC: waiting fallback-check run 51385834037 at dcf45e0b4 (gh api repos/dary-dc/wt-pacs/actions/runs/51385834037/jobs); then draft PR into claude/release-v0, ledger done.
2026-12-23 16:47 UTC: 2026-12-23 16:47 UTC: fix 579b7b758, workflow trigger dcf45e0b4; node suites green, gate stops at prerequisites (gate.log). Waiting fallback-check run 51385834037; then draft PR into claude/release-v0, ledger done.
2026-12-23 16:46 UTC: 2026-12-23 16:46 UTC: fix and test pushed (claude/wifi-switch-during-dial-fix 579b7b758), mutant killed; docs updated. Next: gate --brief, fallback-check CI read, draft PR into claude/release-v0, ledger done.
2026-12-23 16:44 UTC: claimed. Next: the brief.

## Result

Done. A network switch during the next session's dial now keeps the page on WebTransport: `networkMoved` is cleared in `resume()` where the old session is dropped, not in `adopt()` (option (a), the same line moved; (b) not needed).
Test: `aSwitchsSilenceKeepsWebTransport` runs `change` and `offline` during the dial too, quic,quic,tcp in all four (*measured*, node 22.24.0, `downloader.test.mjs`'s fakes only). Mutant, the line back in `adopt`: both during-dial cases give quic,tcp (2 failed).
`downloader`, `consumer`, `cache`, `screen` tests green; comment budget ok; `gate.sh --quick --no-browser` stops at prerequisites here (no WASM package; gate.log). `fallback-check.mjs` on CI run 51385834037 at dcf45e0b4: green on both arms (the trigger extended to this branch).
Cost (*derived*): a recycle (off by default) carries a switch seen before it into the session it swaps in, at most one extra stall wait before a move. No phone, emulator or Safari run; none asked.
Docs: websocket-fallback.md §Built dated correction, transport design Decided line, the emulator evidence's rule sentence, release line doc.
In plain words: if the Wi-Fi changes at the very moment the viewer is connecting, it no longer mistakes that for a broken connection and switch to the slower fallback for the rest of the page; it reconnects the fast way, as it already did when the change came later.
