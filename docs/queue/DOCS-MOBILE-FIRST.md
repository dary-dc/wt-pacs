state: done
started: 2026-12-24 20:34 UTC
heartbeat: 2026-12-24 20:37 UTC
by: WbXVQnAj
outputs: claude/docs-mobile-first, ebe1af994, PR 824

## Resume

2026-12-24 20:36 UTC: d175ef141 on claude/docs-mobile-first: ARCHITECTURE §The product, CLAUDE.md line, four pages corrected. Next: draft PR into claude/release-v0, line doc, appended row, done.
2026-12-24 20:34 UTC: claimed. Next: the brief.

## Result

Done: draft PR 824 into `claude/release-v0`, `claude/docs-mobile-first` `ebe1af994`; docs only, nothing measured.
(1) `docs/ARCHITECTURE.md` §The product states it once: phones first, computers second (the owner, 12-24), the iPhone perhaps most common (not confirmed), the direction under study (network part native, page kept, no product for a browser alone), open. (2) `CLAUDE.md` one line pointing there. (3) Corrected in place, dated: `docs/lines/native.md` §Goal, `docs/native/README.md` (the plan's target, §4's MAUI/React Native reason, §6's order), `docs/native/quic.md`'s question. Dated history left: `docs/av1/queue.md`, `docs/reviews/experiments-off.md`.
Checked: `grep -rniE "desktop[- ]first|computers? first|phones? (last|second)" --include=*.md --include=*.html .` leaves only those histories and the corrected lines; `scripts/check_links.py` 3 unresolved, all pre-existing; line docs under 12 288 bytes on the merge with `claude/release-v0`. Gate not run (no code step changes).
(4) Conclusions drawn from desktop first that may fall: a) Tauri 2 ranked above Capacitor and the bare WebViews as the only shell naming phones and computers (`app-shell-options.md`): could change the direction's shell, so APP-SHELL-PHONE-FIRST and its review appended; b) .NET MAUI and React Native set aside for no Linux (§4); c) the "basic" winit window shape (§7.2), built for a desktop window; d) quinn's weighting with no iOS CI (`quic.md` §5.1, still open); e) M2's "a native client buys nothing" read on desktop containers only. b–e reopened here: none; d is the transport decision row's to weigh.
In plain words: the pages now say phones come first; one earlier choice (which app shell) leaned on computers and gets a fresh look.
Owner decision: merge PR 824 to accept the rule in `CLAUDE.md`.
