state: done
started: 2026-12-24 03:50 UTC
heartbeat: 2026-12-24 03:53 UTC
by: zwkNHdK8
outputs: claude/ideal-protocol 68db0d66a (fix 934c951c5), PR 763 updated

## Resume

2026-12-24 03:51 UTC: pushed 934c951c5 on claude/ideal-protocol (B1, M1, m1-m3); next: scratch merge onto claude/release-v0, line-doc and link steps, PR 763 body, done
2026-12-24 03:50 UTC: claimed. Next: the brief.

## Result

Done: `docs/design/protocol.md` corrected in place on `claude/ideal-protocol` `934c951c5`, then `claude/release-v0` merged in at `68db0d66a`; draft PR 763 body updated. Docs only, nothing built or run.
B1 closed (read): `git merge-base --is-ancestor f28f488eb 8d8f81d40` holds and PR 774's body gives 1.002x against 1.050x (`dbts_b1-q8-g8`, LTE stand-in, 12 rounds, headless Chromium in a cloud container). The summary's "today" column, §5, §7's opening row and *For the owner* now give today's opening as 1.002x sent for each byte needed, one live cause of a frame sent twice (a jump during a list, 1.24-1.29x), and `fill_ended` (PR 667, open into `claude/sent-bytes-fix`) as the one fix still to merge.
M1 closed: the recommended column is *memory for the reports only*, "no memory that changes what is sent", in the summary, §7's table and its verdict paragraph; what is recommended did not move.
m1-m3 rode along: the native list is `Session::fill`; `issueFill` waits for no ended list still owed; held asks at a jump are D-1 (1 + 3/65 = 1.05, derived); `cache.js` evicts nothing, keeps no new frame past 256 MiB in memory, drops one failing its digest.
Line doc: merged onto `claude/release-v0` (itself at 12 288 B) `docs/lines/transport.md` came to 12 521 B; the conflict resolved on the branch and the file trimmed to 12 272 B (shorter pointers, no entry dropped).
Gate: `--quick` stops at the WASM prerequisite in this container (`docs/queue/MESSAGES-COMPLETE-FIX/gate.log`); by hand on the branch, line docs within 12 288 B, links only the base's three unresolved.
In plain words: the page told you two fixes were waiting, but the one for the opening is already in the release, so today only a jump in the middle of a batch sends images twice, and one fix (the server saying where it stopped) remains to merge. The recommendation is the same and now named exactly: the server remembers what it sent only to count it, never to leave anything out.
Owner: yes or no to "memory for the reports only" and `fill_ended` as the messages the team is shown.
