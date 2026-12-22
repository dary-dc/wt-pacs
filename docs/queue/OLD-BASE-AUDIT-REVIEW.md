state: done
started: 2026-12-22 00:58 UTC
heartbeat: 2026-12-22 01:01 UTC
by: H9XuHPji
outputs: claude/work-ledger: findings docs/queue/OLD-BASE-AUDIT-REVIEW/findings.md; FIX rows appended; PR 600 not merged

## Resume

2026-12-22 00:58 UTC: Reading PR 600 (claude/old-base-audit 026837e23) diff from 45954012a against release-v0 aa8e4958e.
2026-12-22 00:58 UTC: Reading PR 600 (claude/old-base-audit 026837e23) diff from 45954012a against release-v0.
2026-12-22 00:58 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: PR 600 (`claude/old-base-audit` `026837e23`) reviewed against `claude/release-v0` `aa8e4958e`; findings in `docs/queue/OLD-BASE-AUDIT-REVIEW/findings.md`.
Every one of the audit's corrections re-read in the release's code holds: `bbr` the default at 240 000 B (the derived 3R/2R and two-round figures redone), `head.js` `CLIENTS`, `networkChanged()` absent at the release, the origin check, the pinned quinn-proto 0.11.19 / quinn-udp 0.5.16 diffs (crates fetched, sha256 matched; `migrate` :3063, `AF_INET6` :781), the patch hunks, the app shell's fetches and dialling link, four clock sources, the stream-shape rows. Nothing else changed; CI gate green (run 50932720507); check_links 3 unresolved, as before.
B1 (blocker): the brief's search for other present-tense shared-stream claims missed decode/README.md:619,632 (whose memory bound it moves), native/quic-compared.md:80,84, av1/adr-unit.md:185, native/README.md:504,595,601, WIRE.md:459.
m1: CLIENTS.md dates the change 2026-12-02 where the release's is 2026-12-11. n1: the `--allow-origin` note sits off the server command.
Not ready to merge: OLD-BASE-AUDIT-FIX and OLD-BASE-AUDIT-FIX-REVIEW appended to the queue file. Fixtures: none run; readings of code and crates only.
In plain words: everything the audit changed is right, but it missed a few documents that still describe the old single shared stream as current, one of which draws a memory conclusion from it; a short fix row finishes that before the merge.
