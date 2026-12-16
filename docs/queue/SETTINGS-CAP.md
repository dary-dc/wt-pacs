state: done
started: 2026-12-16 01:39 UTC
heartbeat: 2026-12-16 01:53 UTC
by: Qr6iPWwt
outputs: claude/settings-cap a4ef68187 (from claude/usage-settings 6a1cdf95f); draft PR 534 into main, not merged; check session session_01BSzJmwZ6K7RsfwXS7XX8FA
## Resume
Done 2026-12-16 01:53 UTC. Nothing to resume.
## Result
`"bashOutputMaxChars": 10000` added to `.claude/settings.json` (a4ef68187, one line); draft PR 534 into `main`.
*Source*, the CLI 2.1.348 settings schema, verbatim: "How many characters of a successful Bash or PowerShell command's output Claude receives inline (default 30000; values clamp to 4000-128000). Output past this is saved to a file and Claude receives a short preview plus the path."
*Measured*, one session started on the branch in this environment (01:40 UTC): 9 000 characters came back inline in full; 12 000 (12 120 bytes) came back as "Output too large (11.8KB). Full output saved to: …/tool-results/bth2xp6t3.txt" with lines 0–3 and 106–119 inline; the file held all 12 120 bytes. No key refused.
*Not met, pre-existing*: that session's Stop hook (from PR 528, not this row) wrote no record on `claude/usage`. Its clone held only `origin/claude/settings-cap`; verbatim: `fatal: invalid object name 'origin/claude/work-ledger'.` The hook reads its scripts from that ref and exits 0, so any session started on a branch other than `claude/work-ledger`, `main` included, records nothing, silently. *Derived*: the fix is a fetch of that ref in the hook command, in PR 528; not made here (outside this brief).
Line doc: none touched; the ledger's settings line is the owner's after the merge (the brief).
Fixtures and limits: one session, one model, one environment; one size each side of the cap; preview size as the session reported it, not counted.
**Owner decisions**: merge PR 534 after PR 528; fix PR 528's hook (fetch `claude/work-ledger` before `git show`) before relying on records from sessions started on `main`.
**For the owner, in plain words.** Sessions now see at most 10 000 characters of any command's output; anything longer goes to a file, and they get the start, the end and where the file is, so nothing is lost. I tried it in a fresh session on the branch and it behaves that way. While checking, I found that the token record does not get written for sessions started on any branch other than the ledger: they don't have the ledger branch in their copy, so the hook finds nothing and quietly does nothing. That comes from the earlier hook change, not this one, and needs a one-line fix there before records from `main` can be trusted.
