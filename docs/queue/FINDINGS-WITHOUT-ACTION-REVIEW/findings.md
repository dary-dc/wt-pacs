# FINDINGS-WITHOUT-ACTION-REVIEW: findings (2026-12-22)

Blind review of `docs/queue/FINDINGS-WITHOUT-ACTION/page.md` (`9c6628261`) and the six rows it appended to
`docs/queue-measure-2026-12-22.md`. **Read, not run.** Every source line below was read at `claude/release-v0` `822bfd511`
(its tip at 15:40 UTC, the commit the page read), the exact-frame design at `claude/exact-behind-fill`'s tip.

## What holds

* The owner's example: decided against, as the page says. `transport-conclusions.md:3034-3035` "**Not proposed again:** …
  a pacer patch alone"; `:222-224` "a prototype pacing a controller at its own rate overflowed as much".
* Row 1: `connection-migration.md:202-206` quoted right; `downloader.js` `ask()` :499, `issueFill()` :588 stamp `issuedAt`,
  `watch()` :599-601 doubles `quietMs`, reset only at :787 (`start`); `adopt()` :836-841 resets `dialMs`, not `quietMs`.
* Row 2: the pause is decided and not built (`queue-2026-11-30.md:3248` "decided, Amendment 12; not built"; no pause in
  `client/transport` or `client/viewer`); the server's half of R is in (`600b96832`, `docs/WIRE.md:31`).
* Row 3: `hidden-page-decode.md:71-73` and `phone-rows/README.md:128` quoted right; `decoderFor` :146-147 and `orphaned`
  :157 fail a non-key frame whose decoder was replaced.
* Row 4: `dav1d-fetched-on-need.md:43-47` quoted right; `head.js:44-55` preloads dav1d; `proposals.md:48` "None queued".
* Row 5: the quoted cells are at `decode/README.md:3265-3267`; `pins.sh:5` `EMSCRIPTEN_VERSION=3.1.74`.
* Row 6: `viewer.js:344-353`: on the list's path `dialled` is undefined, so the catch terminates nothing; `view.js:77`
  makes the dial and `:105` ends downloaders only in `#end`. Derived, and true.
* One-liners spot-checked: `tuning.rs:96` `initial_rtt_ms: None`, the +699-701 ms table at `transport-conclusions.md:1878-1883`;
  `merge-readiness.md:350-352` PGO; `tuning.rs:93` keep-alive off. The ranking follows the stated gains. No private names.

## Blockers

* **B1. EXACT-PAUSES-FILL leaves out the owner's chosen route and rewrites an existing protocol.** The brief's arms are P, P′
  and B. The protocol it starts from, `docs/design/exact-behind-fill.md` §5 (`claude/exact-behind-fill`), has arms "the
  release; P; B; P with B; P with R; and, in the read-ahead cells only, P′", and its §4 says "P alone may gain little of the
  excess; **R** (the reset) or **B** … is what takes that part away". R's client route is the owner's call of 12-12 (§8), and
  its server half is already in (`600b96832`). This file's rule: "An existing protocol is run as written, not rewritten."
  Run as the brief stands, the row could adopt P without ever measuring the route the owner chose. *Fix:* the brief runs §5's
  arms as written (P+R built on the client: cancel each fill stream's reader at the pause), minus the host cell (this file:
  nothing on the lab host, said as a limit), §5's rule unchanged, the per-cell predictions on the page pushed first.
* **B2. DECODER-REPIN's adoption rule cannot apply and replaces the written one.** "adopted only where A/A spread is under the
  effect" adopts per cell; an emscripten pin is one build for every set. The protocol already written, `decode/README.md:3046-3048`
  (P-EMSDK): "adopt when ≤ ×0.97 on every set at 1× and 4× in ≥ 8 of 10 rounds and no fill over ×1.01", and the codecs page
  records it "not adopted by its every-set rule" (`codecs/README.md:163`), the last verdict "the cells, for the owner"
  (`decode/README.md:3273`). *Fix:* the brief runs P-EMSDK's rule as written on the runner, with the A/A arm only to say
  which cells the runner can resolve; the page names the owner's pending call on the EMSDKNET cells.

## Major

* **M1. STALL-FROM-OLDEST-ASK (b) names one risk and not the one the doubling guards.** Resetting `quietMs` after a delivered
  byte changes the documented rule "each re-dial that silence causes doubles the wait for the next" (`ARCHITECTURE.md:1665-1666`).
  The measured cost it removes is there too and is not cited: "three stalls … the third costs 12.8 s", +22.5 to +25.4 s on a
  61 MB fill (`ARCHITECTURE.md:1753, 1758-1760`). The risk it adds: the `radio` cell's false re-dials ("a false re-dial in 3 of 7",
  `:1683`) recur at 3 s instead of backing off. *Fix:* cite both; the interleaved run adds the `radio` and `slow` cells of
  `lab/session-survival/cells.sh`, rule: false re-dials and completions not worse.
* **M2. A second way the same group is lost, not on the page.** `av1/README.md:1722-1726`: "At G > 1 a fixed bound loses whole
  groups on any CPU slow enough for one frame to take 2 s … Re-asking the group from its keyframe after a mid-group flush also
  works" (proposed, not built; measured at 4× CPU: "six slices stayed on their previews for the rest of the visit", `:1729-1730`).
  Still holds: `av1-webcodecs.js:47` `STALL_MS = 2000`, `:100`. No row (grep of every queue file). It is row 3's mechanism.
  *Fix:* REPLACED-DECODER-GROUP's brief covers a group flushed mid-way as well as a decoder replaced, one test each.

## Minor

* **m1.** "draft #41 (`7b4519c5`)": PR 41 is **closed** (head `3054d01b`); the owner's yes needs a new PR. Say so.
* **m2.** §The rest's last two lines ("Corrected by whoever next edits", "listed only because `client.md:103` still says it
  waits") are not actions under this file's first rule. Three doc lines: correct them on a branch from `claude/release-v0`.
* **m3.** The page keeps only measured or sourced findings, yet row 6 and row 1's reset are derived. Label them as code-read
  defects kept by the code; row 1's reset has its measurement in M1's lines.
* **m4.** Not checked here, for the fix to settle: `reviews-2026-11-13.md:74`, the integrity check's six unfixed findings
  ("a frame refused as not as coded leaves the previous frame's green ✓ on screen"); the code moved since, and the page neither
  keeps nor excludes it.

## Verdict

Two blockers, both in the appended briefs, not in the findings: FINDINGS-WITHOUT-ACTION-FIX and its review appended. The four
rows whose briefs change (STALL-FROM-OLDEST-ASK, EXACT-PAUSES-FILL, REPLACED-DECODER-GROUP, DECODER-REPIN) now need
FINDINGS-WITHOUT-ACTION-FIX-REVIEW done; DAV1D-ON-NEED and LIST-CONNECT-WORKER are right as written and go now.
Nothing to merge: the page is on `claude/work-ledger`.
