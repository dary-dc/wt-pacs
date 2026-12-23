# PAGE-MESSAGES-TRIM-FIX-2-REVIEW: findings

Blind (this session wrote none of the work). Read `claude/page-messages-trim` at `5fc6cc60d` (PR 684, draft into
`claude/release-v0`) against PAGE-MESSAGES-TRIM-FIX-2's brief and its parent `1959f1853`. A cloud container; docs only, so
no fixture, no timing.

## The brief's claim, recounted (read)

From `client/transport/downloader.js` at `5fc6cc60d`:
* in (`onmessage`'s `link`, then `command`'s `m.kind ===`): `link`, `start`, `dial`, `ask`, `want`, `check`, `telemetry`,
  `ack`, `undelivered`, `close` = **10**.
* out (every `toConsumer({ kind: … })`): `failed`, `frame`, `uncached`, `cached`, `pixel-port`, `kept`, `started`,
  `telemetry`, `closed` = **9**. `decode` and `init` go to the decoder Workers, not the consumer; no `resumed` or `recycled`
  is sent; `resumedAt` and `recycledAt` ride the `telemetry` reply (line 946).
* `docs/design/api-v0.md` §3 *Today* lists exactly these 10 and 9. `ARCHITECTURE.md` §Messages' tables hold the same 9 out
  kinds (`frame` in two rows, from a decoder and from the downloader).
* No other line of `api-v0.md` names `resumed` or `recycled` as sent today (`git grep`: lines 45, 63, 80, each saying they
  are gone).

## Nothing else changed (read)

`git diff 1959f1853 5fc6cc60d`: `docs/design/api-v0.md` (§3 *Today*, its P2 bullet, its 12-09 decision line) and
`docs/lines/client.md` only. No code. `scripts/comment_budget.sh`: ok.

## Blocker

* **B1. `docs/lines/client.md` is 12 832 bytes, over the gate's 12 288-byte cap** (`scripts/gate.sh` line 88, "every line
  doc in docs/lines/ is at most 12 288 bytes"). The step, run on the tip in a work tree: `docs/lines/client.md is 12832
  bytes, over 12 288`, exit 1. Sizes by commit (`wc -c`): `claude/release-v0` 12 282; `b79ccae91` 12 521 (the first over);
  `4c5e9fe92` 12 667; `1959f1853` 12 789; `5fc6cc60d` 12 832. So the branch's gate has been red since the trim's first
  line-doc commit; FIX-2 added 43 bytes. No earlier review ran the gate whole, and no Actions run exists for
  `5fc6cc60d` (`actions/runs?head_sha=`: none). A branch whose gate fails is not ready to merge.
  Simplest fix: fold the line doc's #684 paragraph (and, if needed, an older finished entry) so the file is at most 12 288
  bytes, nothing else; then the gate's step passes on the tip.

## Nits (none blocks)

* **n1.** `api-v0.md` §3: "PR 684 (2026-12-22) took `resumed` and `recycled` out, now stamps in the `telemetry` reply" reads
  better as "…out; their stamps now ride the `telemetry` reply".
* **n2.** "The rest of this section reads the state before P1" is true of the *Today* prose and *Options*, but the decision
  line below it now reads the state after PR 684; "the prose and options below read…" would be exact.
* **n3.** `ARCHITECTURE.md` §Messages' head still says "leaving 10 in and 11 out" (a dated 12-09 correction); its tables are
  current. Outside FIX-2's brief (api-v0 only); worth one clause when the file is next touched.

## The simpler form

The docs change is already minimal: three lines of api-v0 and a dated correction sentence.

## Verdict

Not ready to merge: B1. The api-v0 recount is right and nothing else changed. Fix row PAGE-MESSAGES-TRIM-FIX-3 and its
review appended.
