state: done
started: 2026-12-23 06:03 UTC
heartbeat: 2026-12-23 06:11 UTC
by: v94x2ofP
outputs: claude/switch-best-designs, 5b6df4623, PR 712

## Resume

2026-12-23 06:10 UTC: Page corrected at 82caac54d (B1, B2, M1-M5, m1-m4); next: design.md's line, line doc, check_links.py, scratch merge onto claude/release-v0 and the line-doc size step, PR 712 body, done
2026-12-23 06:07 UTC: Sources read (B2: patched quinn-proto 0.11.19 answers an off-path PATH_CHALLENGE, mod.rs:2856-2857/:856-883, re-validates after migrate :3098-3122); B1 recomputed (scratchpad dx.py); next: edit docs/transport/evidence/switch-designs.md on claude/switch-best-designs, then design.md line, check_links, scratch-merge size step
2026-12-23 06:03 UTC: claimed. Next: the brief.

## Result

B1, B2, M1–M5, m1–m4 corrected in place in `docs/transport/evidence/switch-designs.md` on `claude/switch-best-designs` (`82caac54d`, `5b6df4623`, PR 712 updated, draft). Nothing was run.
B1 (*derived*): `ΔX` now includes the second window's stall, `max(0, R − 240 000 B / r)`, with `R` and `r` one term per corner. That gives 0.03–0.09 s at 262 144 B, 0.013–0.026 s at 131 kB and 0.06–0.12 s at 607 kB. Best reconnect against best move is −0.12 to +0.11 s on every switch with numbers (was about ±0.25 s). Against a standby it is −0.07 to +0.11 s, and against a dial at the signal −0.12 to +0.11 s (*NM* §4's band). The tunnel row is 0 against a reconnect that keeps its old session, and −0.23 to −0.05 s against one that dials. The browser's R1 carries the ask in its URL, which makes a false alarm cost 0.07–0.21 s. The headline, §7 and design.md's line were updated to match.
B2 (*source*, quinn-proto 0.11.19 with the release's three patches, sha256-pinned): the server answers a PATH_CHALLENGE from a new address without moving (`mod.rs:2856–2857`, `:856–857`; `migration(true)` at `server.rs:293`). After the move it builds a new unvalidated path and challenges it again (`:3098–3122`, `paths.rs:83`, `:160`). So against this server a probing move times as M2, and the headline and §7 item 4 stand on the source. This is not provisional.
M5: the release's port-only patch (`port-only-change.md`) makes *MM* §3's "every move resets" out of date for an IPv4 client's port-only change. The page now follows the patch.
Checked: every changed number recomputed from its terms. `check_links.py` shows 3 unresolved links before and after, so none are new. The scratch merge onto `claude/release-v0` `d38be878b` is clean, and every line doc is within 12 288 bytes (transport 12 286).
For the owner: the reviewers were right that the page's sums overstated the gap. Done carefully, moving a connection and reconnecting differ by about a tenth of a second either way, not a quarter. Our server answers a "does this path work?" probe, but it still checks the new address after the move. So probing first buys safety, not speed, and keeping a second connection open stays the one design predicted to win.
