# WIDER-AND-WHOLE-WORTH-REVIEW: findings

Blind review, 2026-12-30, of `docs/queue/WIDER-AND-WHOLE-WORTH/page.md` (ledger `ef7ad1c4d`), by a session that wrote
none of it. Read against `claude/release-v0` `8f4e57e66`, `docs/client/evidence/keep-ahead-depth.md`, `ask-model.md`
§12.14, `return-seen-wait.md` §7 and §12, `docs/queue/LIST-DESIGN/page.md` (draft 3), and the three viewers' pages
fetched again today. Theory and reading only, like the page: nothing was run.

## What holds (read and recomputed)

* **The cache is not theirs** (read): `downloader.js` `keep()` (l. 804) writes every frame whose decode did not fail
  under every preset; `serveKept()` (l. 398) reads a wanted frame from the cache before the wire; `Controller`
  sets `#keepAhead = keepMs > 0 && budget < n` (l. 165); `presets.js` gives *wider* `keepMs: 10_000`, *whole series*
  `Infinity`. The keyframe re-ask after a failed decode of a cache read (`uncached`, l. 808) is gated on `cfg.keepMs`,
  and rightly: only the keep part writes frames not yet decoded.
* **Their code**: the ten keep-ahead tests (`downloader.test.mjs` 1854–2062), the level-series refusal
  (`viewer.js` l. 364), `room()` read only by `serveKeep`; the ≈ 64 downloader lines are plausible (the five keep-only
  functions are 42 lines before the state and the `"keep"` cases).
* **The figures** recomputed from keep-ahead-depth §6: −960 / −364 / −1 244 / −342 ms, +98 ms; +1.4 MB (12.4 − 11.0,
  ×1.13), +4.5 MB (23.2 − 18.7, ×1.24). From §2's table: 3.9 GB, 26 min; 12 frames, 25 MB. Derived: 37 ms a frame and
  0.30 s a group at 100 Mbit/s; 0.19 s at 20 Mbit/s; 17.0 MB decoded against 0.463 MB coded, ×37; 35 × 17 MB ≈ 600 MB.
  ask-model §12.14: ×3.51 (LTE), ×4.59 (LOSS), packets ×1.30–1.94, fill ×1.08–1.16. All as quoted.
* **The return**: its cause is decode contention and the fix is proposed for *nearby* (return-seen-wait §7, §12): as quoted.
* **The viewers' quotes**, fetched again 2026-12-30: Cornerstone3D `maxImagesToPrefetch: number = Infinity`,
  `preserveExistingPool: boolean = true`; OHIF's three `studyPrefetcher` lines verbatim, its "deafult" included;
  Weasis `weasis.download.immediately` `true`, "Start to download series immediately", 3 and 4. All verbatim.

## B1 · The fourth option is shown without the condition its pass rests on (blocker)

§5's table gives "remove both, one-way K in the default" as "−0.8 s (measured, `cubic-restart` only)" on scroll and
silence and "no cost (measured, one link)" on the far jump; §5 (b) says "no jump cost under `cubic-restart`, proposed to
the owner there"; §6 tells the owner *wider*'s benefit "could be kept as a small, fixed amount of fetching ahead inside
the default, which the earlier depth study already proposed". The source scopes it otherwise, verbatim
(keep-ahead-depth §8): "with the far jump's slow mode removed (`--congestion cubic-restart`) … the one-way K passes the
rule … and is **proposed to the owner as the default (outcome K)**, scoped to that controller; under today's `bbr` the
reading below stands", and §9.2.1: "The pass holds under `cubic-restart`, which is not the server's default today
(`bbr`, the transport's open question T1); under `bbr` the same arm failed by the slow mode (§9.1)". Read at
`8f4e57e66`: `tuning.rs` `#[default] Bbr`. Under `bbr` the same arm cost the still jump +97 ms (§9.1, one more
slow-mode visit than N); under `cubic-restart` its silence gain was −75 ms against a 53 ms floor, not −0.8 s
(the −0.8 s is the scroll alone).
*Why it blocks:* the page exists for the owner's choice, and of the four options it shows one as free on the jump when
that holds only if the server's congestion controller also changes, which is an open question of its own.
*Fix:* in §5 (b), the table's fourth row and §6, say that option 4 passes only under `cubic-restart`, that under
today's `bbr` it costs the still jump +97 ms as *wider* does (§9.1), and give its scroll and silence figures apart
(−800 / −75 ms under `cubic-restart`; −723 / −966 ms under `bbr`). The options and the recommendation may stay.

## Minors (none blocks)

* **m1 · A benefit of *wider* left out.** ask-model §12.14, J3 ("20 at 2 s"): *wider* made that jump earlier, ×0.73 on
  LTE and ×0.57 on LOSS (−0.29 s, −1.5 s); and J2 on LOSS ×1.41 later is a cost not listed. §2 and §3 quote only J1.
  Add both lines.
* **m2 · "survives the visit" holds on disk only.** `cache.js`: where OPFS refuses, frames are kept in memory up to
  `MEMORY_BYTES` (256 MiB) and dropped silently past it (`remember`), and memory does not outlive the page. So §1's "the
  cache … survives the visit" and §6's "opening the same series again never downloads twice" hold where OPFS works;
  a loop past W on a series over 256 MiB coded without OPFS refetches. Say so in one clause each.

## Verdict

Not "holds" yet: B1 appends WIDER-AND-WHOLE-WORTH-FIX and its review WIDER-AND-WHOLE-WORTH-FIX-REVIEW to
`docs/queue-list-2026-12-30.md`. The rest of the page — what the two settings do, their code, the measured figures,
the viewers' quotes and the first three options — holds as written.
