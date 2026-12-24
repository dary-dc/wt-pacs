# MESSAGES-COMPLETE-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of MESSAGES-COMPLETE-FIX: `claude/ideal-protocol` `934c951c5` (the fix)
and `68db0d66a` (`claude/release-v0` `8d8f81d40` merged in), draft PR 763 into `claude/release-v0`, against
`docs/queue/MESSAGES-COMPLETE-REVIEW/findings.md` B1 and M1 and the fix's plan. 2026-12-24. Docs only: nothing built or run
but the docs steps below.

## B1: closed (read)

* `git merge-base --is-ancestor f28f488eb 8d8f81d40` holds; PR 774 (merged into `claude/release-v0`, merge commit
  `f28f488eb`) body, verbatim: "a frame written twice in **0 of 12** visits against 10 of 12; bytes 1.002× sent for each
  byte needed against 1.050×" (`dbts_b1-q8-g8`, a relay stand-in for LTE, headless Chromium in a 4-core cloud container).
* The page at `934c951c5`: the summary's today column names "one live cause" (a jump during a list, 1.24-1.29x) and the
  opening's as "fixed in the release since `f28f488eb` (PR 774): the opening 1.002 ×"; §5 the same; §7's opening row
  "1.002 today ... 1.050 before it"; the recommendation paragraph and *For the owner*: PR 774 in the release, `fill_ended`
  (PR 667) "still to merge". `1.050` appears only as before the fix (3 places). "Each has a fix built and measured on its
  own branch" is gone. *For the owner*'s "nothing was sent twice with it" matches PR 774's 0 of 12.

## M1: closed (read)

* §7's table marks *memory for the reports only* recommended; the summary's bold line, §7's verdict ("memory for the
  reports only, no memory that changes what is sent") and *For the owner* ("it remembers what it sent only to count it")
  agree with the summary's proposed row ("a bit a frame, for its report only") and §9. What is sent is unchanged: the
  recommendation did not move. "The server keeps no memory" remains only where it describes today's code (true:
  `planner.rs`) or C's want without memory (§7, theory).

## Nothing else changed

* `git diff 8d8f81d40 68db0d66a`: `docs/design/protocol.md` and `docs/lines/transport.md` only. The merge left the page
  untouched (`git diff 934c951c5 68db0d66a -- docs/design/protocol.md` empty).
* Every hunk of `e15fb2378..934c951c5` in the page maps to B1, M1, the header's dated correction note, or m1-m3, which
  the plan let ride along; each checked at `8d8f81d40`: `Session::fill` (`client/native/src/transport.rs:87`, sends
  `StreamFrames`); `ended.size === 0` (`downloader.js:500`); `cache.js:13` "Nothing is evicted", `MEMORY_BYTES = 256 * 2 ** 20`;
  §7's held asks now `D` − 1 and 1 + (`D` − 1)/`W` = 1.05 at 65 (derived, 1 + 3/65 = 1.046), as §8 says.
* `docs/lines/transport.md` at `68db0d66a` against the release: the conflict resolved, the messages entry kept, every
  entry kept, 12 272 B.

## Docs steps (on `68db0d66a`, a scratch work tree)

* Every `docs/lines/*.md` within 12 288 B (the gate's step, by hand). `scripts/check_links.py`: 3 unresolved, the same 3
  in `docs/cloud-queue.md` and `docs/av1/queue.md` as on `claude/release-v0` `8d8f81d40` itself. The whole gate was not
  run: docs only, and the fix row's `--quick` stops at the WASM prerequisite in this container; branch not `claude/release-*`,
  so CI runs no gate on it.

## Minor (for the gathering row; no fix row)

* **m1.** *For the owner*: "What wasted bytes was the browser asking again ... after a jump in the middle of a batch" puts
  in the past a cause the summary calls live; "is" for the jump would match.
* **m2.** The line doc's trim dropped details git keeps but a reader of the file loses: "keep-alive on 443" (#781), the
  branch names of PR 527 and the dial deadline, and the cellular sitting's "against the lab host". No entry lost.

No blocker. Not merged, as the brief says.
