# IN-FLIGHT-ON-RELEASE-REVIEW: findings on PR 599

Reviewed 2026-12-22. PR 599: `claude/in-flight-on-release` `16d3d984f` into `claude/release-v0` `aa8e4958e`. The release has not moved; the merge base is its tip.
The PR's own change is two commits on `45954012a`: `fbbe4295c` (§5) and `16d3d984f` (the line doc). `45954012a` is PR 592's reviewed fix branch, `claude/migration-docs-review`, which MIGRATION-DOCS-INTO-RELEASE-FIX-REVIEW passed with no blocker.

## What was read, and how

* The diff touches only `docs/transport/evidence/migration-mechanics.md` (§5, its Fixtures-and-limits bullet, the plain-words paragraph), the line in `docs/transport/design.md`, and the transport line in `docs/lines/transport.md`. No code changes.
* quinn-proto 0.11.19 was fetched from crates.io. Its sha256 prefix, `0e750cca55fe`, matches the one §5 quotes, and the release's `Cargo.lock` pins 0.11.19.
* **Every code line §5 cites was re-read at `aa8e4958e` and in that crate.** quinn: `mod.rs` 224, 1499–1500, 1558–1559, 1688, 1692, 1697, 1723–1724, 1788, 1803, 1831–1832, 1869–1871, 1920, 2814, 3043–3045, 3054, 3063, 3069, 3096, 3730, 4053; `paths.rs` 67, 102, 131, 159, 181–182, 303; `streams/state.rs` 613, 732, 742; `send_buffer.rs` 97–98; `config/transport.rs` 382, 384; `bbr/mod.rs` 330, 534, 648; `cubic.rs` 113, 266; `assembler.rs` 60–73. Server: `tuning.rs` 16–19, 28–33, 95–96, 118–119; `link.rs` 46, 132–139, 203–228; `planner.rs` 97–98, 104–105; `docs/adr/stream-shape.md` 6–10. Client: `session.ts` 64–72; `frame-session.ts` 9, 134–140, 147–155, 183, 211–227, 236, 260, 264–274; `downloader.js` 29, 44, 76, 146–147, 254–296, 542–546, 568–569, 595–602, 614–623, 639–651, 786, 844–858; `consumer.js` 44, 132, 175–181.
  Each one says what §5 says it says. ACK frames are handled before `migrate` (the frames are processed above `mod.rs:3043`). The server's `fills` counter is never reset in a session, so a re-issued `k` ranks below every earlier fill.
* `client/transport/` and `server/src/transport/` are unchanged between `f76188be3` and `aa8e4958e` (`git diff --stat` is empty), as §5 states.
* The arithmetic was recomputed: the 1 024 ms PTO; `n` = 2 for BBR and 5 for `CubicRestart` on a 262 144 B frame; every cell of the table.
* **Against the brief**:
  * (a) and (b) were re-checked.
  * (c) covers which frames can complete out of order, the client's keying by index, `landed`, and whether the ranking changes what the reader sees first.
  * (d) covers the reconnect case.
  * Theory, derived and measured are labelled. Nothing measured is claimed beyond the borrowed RTT band, which is labelled.
  * The old "`shared`: one stream" reading is corrected in place with a dated note that names the retracted claim.
* `scripts/check_links.py`: 3 unresolved on the branch and the same 3 on the release (none in this diff).
* CI: the `gate` run 50932224153 on `claude/release-in-flight-on-release` at `16d3d984f` succeeded, read through `gh api`. No local gate was run; the change is docs only.

## Blockers

None.

## Minor

* **M1, *derived*: more than one frame can be sent twice.** (c)'s "one place that assumes an order" follows a single frame `k`. If `to` lands in window 1 while several frames of the run still owe lost tails:
  * Every owed frame in the new run `k..j−1` (`j` is the first frame after `k` that has landed) is sent twice. The old copy is delivered, and the new copy is dropped.
  * An owed frame past `j` is outside the new fill's `pending`. Its old-stream retransmission is dropped in `deliver` (`frame-session.ts:149–155`) and the frame stays wanted (`downloader.js:292–293`), so a later run sends it again.
  * The verdict holds: a move delays frames or sends them twice and breaks nothing. The cost is up to the owed frames' bytes, not one frame's.
  * When it happens: an in-flight window wider than one 262 144 B frame at the move, for example a Wi-Fi window grown past BBR's 240 000 B start.
  * Not a blocker. It belongs in §5's next edit.
* **m2: §3 still names quinn-proto 0.11.18** as the server's version, at lines 166 and 213, while §5 says the release pins 0.11.19. The PR's author named this. OLD-BASE-AUDIT, which re-reads each study claim at the release's tip, owns it.

## Nits

* n1: `client/transport/ts/session.ts:70–71`'s comment still describes "shared mode", which is gone from the release. This is outside the docs row and the author named it. It is product code, so it is left for a code row.
* n2: in (d), the lines `:619–623`, `:44`, `:493`… follow a `frame-session.ts` citation but are in `downloader.js`, so the file should be named. `:504` is `ep === epoch` guarding `arrived`, which has the same effect as the "returns on `ep !== epoch`" the text describes.

## Verdict

Ready to merge: `claude/in-flight-on-release` `16d3d984f` (PR 599) into `claude/release-v0`, at the owner's word (§Merges 12-21 22:45: no row pushes to the release). It carries PR 592's reviewed `45954012a`, so merging it merges PR 592 too.
The line doc's "its review owed" is left as written: changing it would add an unreviewed commit to the branch under review.
