state: blocked
started: 2026-12-23 19:53 UTC
heartbeat: 2026-12-23 19:53 UTC
by: eDJ8GChr
outputs: none: PR 772 not merged into claude/release-v0, so no web image at its merge

## Resume

2026-12-23 19:53 UTC: claimed. Next: the brief.

## Result

Blocked at its start condition, no work done. The brief starts this row only once `claude/release-v0` holds PR 772 and `image.yml`
has published the web image at that commit. At 2026-12-23 19:55 UTC PR 772 is open and unmerged (head `0017a976d`, base
`claude/release-v0`, whose tip is `f893d7743` from 12-23 16:24 UTC and does not contain it), so no web image at its merge exists either.
REPORTS-WITHOUT-LOOPBACK-REVIEW ended "ready to merge" but its row is "not merged". Missing: PR 772's merge into `claude/release-v0`,
then `image.yml`'s web image at that merge commit.

For the owner, in plain words: this change removes the extra local port from the by-hand install page, but it can only be done once
the new report receiver is actually in the release branch and built into the published image. Neither has happened yet, so nothing
was changed. Merge PR 772 (it was reviewed ready); once the image build finishes, this row can be put back in the queue as is.
