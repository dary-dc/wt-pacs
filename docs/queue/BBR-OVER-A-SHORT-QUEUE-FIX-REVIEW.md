state: done
started: 2027-01-02 12:56 UTC
heartbeat: 2027-01-02 12:59 UTC
by: 5rw9o2tX
outputs: docs/queue/BBR-OVER-A-SHORT-QUEUE-FIX-REVIEW/findings.md on claude/work-ledger; PR 1117 not merged

## Plan
Decided: review only; nothing run on a link, nothing merged, no code change. Reviewer wrote none of the row, its review or the fix.
(1) Nothing but the named lines changed: `git diff 6c9a782fb4 a8f8f61ae8` on `claude/bbr-bound-delivered` touches only the evidence file,
the `design.md` line, the line doc; the ledger page's diff from 43533b5a98 touches only B1, m1–m5's lines; no code file.
(2) Every corrected figure read back from `model.tsv`, `drops.txt`, `steps.txt` (scripted where the figure is a median or range).
(3) The ProbeBW quote and §5.5.10.2 found verbatim in the fetched draft (ledger copy, sha256 checked; refetched if reachable).
(4) PR 1117's body says not without PR 1108; line doc size step. Ends "holds" or blocked for the owner.

## Resume

2027-01-02 12:56 UTC: claimed. Next: the brief.

## Result

Holds, 2027-01-02: BBR-OVER-A-SHORT-QUEUE-FIX read blind against its brief and the review's findings. Not merged; nothing run on a link.
Only the named lines changed: on `claude/bbr-bound-delivered` `6c9a782fb4..a8f8f61ae8` the evidence file, the `design.md` line and the
line doc (12 286 B), no code; on the ledger page only B1 and m1–m4's lines, each marked corrected. Every B1 figure read back from
`model.tsv` (the fix is `bbr-bound-d`); m2–m4's ranges from `drops.txt` and `steps.txt`; the ProbeBW quote verbatim at §5.5.10.2 of
draft-ietf-ccwg-bbr-04, refetched and byte-identical (sha256 2647ced7…). PR 1117's body says not without PR 1108.
Minors, none blocking: the evidence's unchanged "both under 2 % past the first 2 s" holds only with PR 1108; the owner's paragraph gives
n's figures before naming the sampler; PR 1117's body has a Generated-by footer; no CI has run on a8f8f61ae8 (base is not release-v0).
Fixtures: the author's rows and model (Python relay at 20 Mbit/s, headless Chromium, MTU 1 200 model); this review reran no model or gate.
Findings: `docs/queue/BBR-OVER-A-SHORT-QUEUE-FIX-REVIEW/findings.md`.
For the owner: the write-up now says the fix is a trade, and its numbers match the rows. Whether to keep it, only with PR 1108, is yours.
