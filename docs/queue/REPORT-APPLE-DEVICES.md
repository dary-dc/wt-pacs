state: done
started: 2026-12-24 21:02 UTC
heartbeat: 2026-12-24 21:06 UTC
by: Fz3S27Tc
outputs: claude/report-apple-devices b8254a602, PR 828

## Resume

2026-12-24 21:05 UTC: d212e82cb: deviceOf fix + 2 tests (fail before; 4 mutants killed), branch stacked on claude/readers-devices f10a295e8 (the evidence page lives there, PR 825); next: evidence page §Our own readers corrected in place, gate --quick, line doc, draft PR into claude/release-v0
2026-12-24 21:02 UTC: claimed. Next: the brief.

## Result

Done: draft PR 828 into `claude/release-v0`, from `claude/report-apple-devices` at b8254a602. The branch is stacked on PR 825 (`claude/readers-devices`), because the evidence page it corrects lives there.
What changed in `deviceOf`, in `client/viewer/telemetry.js`:
- A Mac agent with `maxTouchPoints` above 1 now counts as an iPad, phone or tablet.
- On iOS, the version comes from Safari's `Version/` token, and from the `OS` token when Safari's is missing. Safari freezes `OS 18_6` on iOS 26.
- Nothing is added to the report.
Sources, quoted verbatim in the evidence page: the WebKit post on Safari 13, the Safari 26.0 release notes, WebKit bug 298717, MDN on `maxTouchPoints` and a 2025 article on Safari 26's agent. That no Mac has a touch screen is theory: no source was found for it.
Checked: two new tests, each failing on the code before the change. Four mutants were killed. A touch screen on Windows or Linux stays as it was, because only a Mac agent is re-read.
Fixtures: synthetic agents quoted from those sources (the Windows one built, not quoted); nothing ran on an Apple device.
Gate: `--quick` stops at its prerequisites, because the container has no WASM pkg. The comment budget, line-doc sizes, link check (3 unresolved, as before) and client tests were run directly and passed.
`docs/app/evidence/readers-devices.md` §Our own readers was corrected in place.
Still wrong: nothing tells an iPad from an iPhone. A visit report sent by a page served before this change still has the old reading, and nothing in the report shows which reading it has.
For the owner, in plain words: once this is served, the count of our own readers puts iPads with phones and tablets, not with Macs, and shows iPhones on iOS 26 as 26. You can read the count without that caveat, but only for reports sent after the change.
