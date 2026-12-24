state: done
started: 2026-12-24 22:20 UTC
heartbeat: 2026-12-24 22:34 UTC
by: ohmgr8aV
outputs: claude/messages-by-metrics, b0c3e5535, PR 826

## Resume

2026-12-24 22:34 UTC: 1bc54c33c+ line doc within size on the merge; gate --quick --no-browser running; PACE-IN-FOURS appended; next: PR 826 body, done
2026-12-24 22:32 UTC: dbcd9ef18 §7 pushed; next: append the fours' diagnostic row to the queue file, line doc, line-doc size check on claude/ideal-protocol, PR 826 body, done
2026-12-24 22:29 UTC: 41028b647 lab/want-message/forms.mjs pushed (check reproduces RETURN's 27); next: §7 of docs/design/protocol-metrics.md, then line doc, PR 826 body, done
2026-12-24 22:28 UTC: rows read: A unheld r150 lands frames in fours (one slow step, three fast); writing lab/want-list/count.mjs (forms, gestures); next: §7 of protocol-metrics.md
2026-12-24 22:21 UTC: claimed; reading protocol-metrics.md, want-message rows and wantOrder; next: lab/want-list/ count script, then §7 of protocol-metrics.md
2026-12-24 22:20 UTC: claimed. Next: the brief.

## Result

`docs/design/protocol-metrics.md` §7 on `claude/messages-by-metrics` b0c3e5535 (PR 826 updated); counts from `lab/want-message/forms.mjs` over `wantOrder` (derived; its `--check` reproduces the list's 27 measured on RETURN). Theory, nothing run on a link.
Forms: ranges, with a lone frame written as an index, are never longer than indexes. Under *nearby* the want is the window and the three forms are the same list. They differ only under a keep part. There, a still reader in 2 000 frames gives 2 000 indexes and 1 998 ranges, both over the 1 024 cap. Window-exact-plus-two-ranges gives 16 entries (window 15) or 513 (window 512); no series outgrows the cap and no refill is needed. Its cost: past the window, one side is filled before the other. No server change: it is a ranges list the page writes.
Refill: send the next list once less than rate × (RTT + 16 ms) plus the next frame is still owed; this uses the loaded RTT. Waiting for everything costs 0.8 % of the link (r150) to 4.9 % (worst pairing), once per cut list of 50 kB frames (derived).
Message count: in the trial each step needed one new frame (groups of 1, ~1 s apart), so there was nothing to batch: one message a step in any form. A list batches only if it is re-sent on its head (or refill) and the reader moves more than K frames a round trip, e.g. 3 against 5 to 10 at K 2.
Today's pace: on r150 unheld, frames land in fours. There were 58 steps of 1.5–3.4 s, each followed by three with a median of 314 ms (measured). The code read (one write at a time, strictly falling ranks, quinn highest-rank-first) says they should land one by one. Cause not separated; PACE-IN-FOURS and its review appended.
§6's trial must add: a groups-of-8 cell, several frames a gesture, small frames, and the landing time of each frame plus the `session path` line.
Gate: --quick --no-browser stops at the WASM prerequisite (as before); comment budget ok; line docs within size on the merge.
For the owner: a list of numbers and a list of ranges are one list written two ways. The suggested form never outgrows its limit and needs nothing new on the server. Your "new list once all arrived" costs a few percent at most. The trial's counts matched because there was nothing to batch. Today's slow step on the slow link comes from frames arriving four at a time, a cause still to find.
