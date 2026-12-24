state: done
started: 2026-12-24 20:30 UTC
heartbeat: 2026-12-24 20:45 UTC
by: jYKo252A
outputs: claude/messages-by-metrics, 7efe36686, PR 826

## Resume

2026-12-24 20:41 UTC: page and line doc pushed on claude/messages-by-metrics; running: advocate subagent for A, gate --quick --brief (log docs/queue/MESSAGES-BY-METRICS/gate.log); next: advocate's section in, scratch merge onto claude/ideal-protocol, draft PR, done
2026-12-24 20:38 UTC: page docs/design/protocol-metrics.md pushed at 6280a3e9d; next: advocate of today's messages (fresh subagent) writes its section, then draft PR into claude/ideal-protocol, line doc, done
2026-12-24 20:31 UTC: branch made from release-v0 with ideal-protocol and want-message-trial merged (conflicts resolved, server cargo check and the downloader test pass); next: read docs/design/protocol.md, the want-on-the-wire evidence, write docs/design/messages-by-metrics.md
2026-12-24 20:30 UTC: claimed. Next: the brief.

## Result

`docs/design/protocol-metrics.md` on `claude/messages-by-metrics` (7efe36686), draft PR 826 into `claude/ideal-protocol`; nothing run, no product code.
Metrics first (§1): five decide (round trips to the first frame, waits, link idle, bytes sent for each byte needed, frames lost, the server's bound); messages up, lines and the rest break ties.
The owner's list, the list as ranges (C+) and the run kept through asks are one design written three ways (§2).
r150's 14 % (theory): quinn's send window counts delivered-but-unreleased bytes as well as unsent ones (read in its source), and a held-back sender stops growing cwnd (RFC 9002 §7.8); the segment-retention reading alone is refuted by r40's tie. Check owed: cwnd on r150 at two windows.
Smallest safe cap (derived): 2–3 frames at 0.46–2.2 MB on every link; 4–54 at 50 kB. The four-asks limit: 1.00 on the measured fixtures, 0.47 of the link at 50 kB r150, 0.10 at cellular p90 (derived).
The advocate for today's messages (a fresh subagent) made seven corrections, all taken: A needs no hold (C+ is +20 % against A on r150's scroll, measured), and the four-asks fix is inside A (the accepted ADR's D_min).
Recommendation: today's messages at their best (`askDepth` by the link, `fill_ended`, no hold). The list stays the candidate to beat: it needs an observable for unsent bytes that quinn was not found to offer.
Fix row appended: ASK-DEPTH-BY-LINK and its review. Gate: `--quick` stopped at prerequisites (no wasm target here); link check's 3 unresolved are the same on the target; line docs within size on the merged tree.
Plain words: we wrote the yardsticks first. Measured, your list sends each image once only if the server is held back, and held back it is a fifth slower on the slow link than today's messages, which need no hold. Today's four-at-a-time limit only hurts small images on fast links, and its fix needs no new message.
Owner decision: keep today's messages at their best (recommended), or fund the list's trial (§6), which first needs a way to see which written bytes quinn has not yet sent.
