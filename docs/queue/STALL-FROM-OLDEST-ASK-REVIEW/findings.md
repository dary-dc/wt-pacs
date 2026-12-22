# STALL-FROM-OLDEST-ASK-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/stall-from-oldest-ask` at `5992f7db2`, draft PR #668 into
`claude/release-v0` (base `524e57ed0`), against STALL-FROM-OLDEST-ASK's brief, its M1 correction and WASTE-CLIENT-REVIEW M2.
2026-12-22, by the reviewing session.

## What was rerun (*measured*, this container: 4 cores, headless Chromium from the image, TS client only)

| check | result |
| --- | --- |
| dispatch rig, whole, on `5992f7db2` | 757/757 |
| the two new clauses + the three survival clauses beside them, on release `524e57ed0`'s `downloader.js` | 10/12: both new clauses fail ("16 asks, 1 dials"; "third dial 607 ms after the second, stallMs 300") |
| the same five on `5992f7db2` | 12/12 |
| mutant A1: `owedSince = performance.now()` at each ask (undoes (a)) | killed: 756/757, the reader-pace clause |
| mutant B1: `if (heardAt) quietMs = deadlines.stallMs` deleted (undoes (b)) | killed: 756/757, the give-back clause |
| mutant A2: `owedSince` never cleared when nothing is owed | **survives**: 757/757 (m1) |
| the rows recomputed from the jsonl (dry, radio, slow, deep, dark) | every number in the page's Results table matches: dry 3 010–3 019 vs 6 418–6 435 ms (6/6 each); radio/slow/deep 0 re-dials, 7/7 both; dark built 7/7, median 66 115 ms [59 877–71 739], release 4/7, 155 727–198 058 ms |
| order of commits | protocol `42725e747` (18:33 UTC) before the first counted row (the dry run's first switch at 18:34:00 UTC, by its own clock); `deep` and `dark` added at `bad4d48c7` before `dark`'s first run, labelled outside the rule |
| arms interleaved | every cell alternates b,r / r,b by round, 7 rounds |
| `scripts/gate.sh --quick --no-browser` on `5992f7db2` | not run: its prerequisites step stops on the missing WASM client build (`gate.log`), which this container cannot build (no wasm-pack); no CI run on `5992f7db2` either. The dispatch rig was run by hand, TS client only |

## Code

(a), (b) and M2 are as the brief asks, in the smallest form found: one stamp (`owedSince`) set when the session goes
from owing nothing to owing something and at `adopt`, cleared in `watch` when nothing is owed; the wait given back in
`watch` from the session's own `lastByteAt`. The simpler-looking alternative (give the wait back in `arrived`, beside
`redials = 0`) needs a whole frame, so it would keep the doubled wait across a slow frame whose bytes are moving: the
built form is the right one. Nothing outside the brief changed in `client/`. Outside `client/`, the lab rig fixes are
declared on the page (the `client=` worker swap, `run.mjs` writing rows as they land and waiting out a blackout).

## Findings

**B1 (blocks the merge; docs only).** The page's owner paragraph states as the old version's behaviour what its own
§Misses calls uninvestigated: "the old one … failed to start in 3 of 7 tries" (`stall-at-a-reading-pace.md:136-137`),
while `:96-98` says "Not investigated: the hang is in the start of the code this change replaces, or in the page under
blackouts". Both runs together (`dark-first.txt`, `dark.txt`, *measured*): `release` delivered nothing and reported
nothing for 600 s in **5 of 11** starts; `built` in **0 of 11**, but `built` failed outright at the start in 1 of 11
("the downloader failed to start: Opening handshake failed.", `dark-first.txt` round 2). The change does not touch the
start path (`openSession`, the opening fill, `resume`) beyond `watch`, so the cause is not shown to be the release's;
the `release` arm's `worker.js` is a hand-made, uncommitted file (`client/arm-release/`, protocol `:36-38`), so the arm
cannot be rebuilt to check it. CLAUDE.md §Docs: "A claim that is not measured says so." Fix: the owner paragraph and the
verdict's `dark` line say "the release arm hung silently at the start in 5 of 11 starts, cause not found, possibly the
rig's"; the 66 s vs 155–198 s comparison stays, scoped to completed fills.

**m1 (minor, a test gap).** Mutant A2 survives: nothing holds that a reader who pauses longer than `stallMs` with
nothing owed, then asks, keeps a live session. Without the clear, that ask is re-dialled at once (shown: the probe
clause below fails on A2 with 2 dials, passes on `5992f7db2` and on the release). Probe, for `client/contract/dispatch-rig.ts`
after `aRedialThatDeliversGivesTheWaitBack`:

```ts
/** A reader who pauses longer than stallMs with nothing owed, then asks, is not re-dialled for the pause. */
async function aPauseWithNothingOwedIsNotSilence(DownloaderClient: DownloaderCtor, check: Check) {
  const stallMs = 300;
  const got: Frame[] = [];
  const { c, fake } = await open(DownloaderClient, { decode: false, survival: { ...QUICK, stallMs }, onFrame: (f) => got.push(f) });
  c.want([0, 1]);
  await settle();
  for (const i of [0, 1]) await fake.pushFrame(i, enc.encode(`fill-${i}`));
  await until(() => got.length >= 2);
  await new Promise((r) => setTimeout(r, 3 * stallMs));
  void c.requestFrame(1).catch(() => null);
  await new Promise((r) => setTimeout(r, stallMs / 2));
  check((await fake.dials()) === 1, `survival: an ask after a ${3 * stallMs} ms pause with nothing owed keeps its session (${await fake.dials()} dials)`);
  c.close();
}
```

**m2 (minor, theory).** `owedSince` is cleared only when `watch` runs with nothing owed; paths that empty the owed set
without calling it (`serveWant`'s `wanted.clear()` when a run ends, `forgetEnded`, `unkeep`) leave it stale until the
armed timer fires, at most `quietMs` later. An ask in that window inherits the old stamp, so it may be re-dialled sooner
than `stallMs` after it, though only when the path really was silent for `stallMs` while owing. Not observed; named so
the next reader of `watch` knows the bound.

**m3 (minor).** The rule's cells did not provoke (b)'s named risk (no false re-dial in `radio` or `slow`, either arm, against
`ARCHITECTURE.md`'s 3 of 7 on its own day). The page says so plainly (`:118-123`); `dark` is the only evidence of (b)
under long silences, and it is outside the rule. Nothing to fix; the owner should read (b) as kept by the letter of the
rule, untested on its risk.

**A problem found, its action (this file's rule).** The silent start hang under blackouts (5 of 11 `release` starts,
600 s with nothing reported) and the outright start failure (1 of 11 `built`, "Opening handshake failed.") are a reader's
problem whichever arm owns them: a viewer opened during a 3.5 s outage either never loads or fails without a retry.
Appended as START-UNDER-BLACKOUT and its review.

## Verdict

Not ready to merge: B1 first. The code is right and its claims rerun; STALL-FROM-OLDEST-ASK-FIX (B1, and m1's clause)
and its review are appended. After that review: ready to merge `claude/stall-from-oldest-ask` at the fix's commit.

Fixtures and limits: the rig's fake transport in headless Chromium (TS client only; the WASM client not built here);
the rows are the work's own, recomputed, not rerun; one 4-core container; nothing on a phone or the lab host.
