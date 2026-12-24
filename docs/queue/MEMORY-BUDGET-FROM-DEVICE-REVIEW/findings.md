# MEMORY-BUDGET-FROM-DEVICE-REVIEW: findings (2026-12-24)

Blind review of `claude/memory-budget-from-device` at `74254bdf1` (draft PR 820 into `claude/release-v0`), against the brief
(`docs/queue-measure-2026-12-22.md` §MEMORY-BUDGET-FROM-DEVICE) and the row's own result. A design: nothing to rerun or mutate.
Reviewer wrote none of it.

## What was checked, and how

* **Scope.** `git diff --stat c5089e005...74254bdf1`: four docs files (the evidence page, two `design.md` lines, the native line
  doc); no code. Nothing outside the brief. Merged onto `claude/release-v0` in a scratch tree (`74d2be897`, no conflict):
  `docs/lines/native.md` 11 566 bytes (limit 12 288); `check_links.py` 3 unresolved, the same 3 as the base. No queue,
  campaign or lever name in the added lines.
* **Sources (§1), re-fetched 2026-12-24 15:50 UTC with curl, tags stripped, searched as fixed strings.** Every quote found
  verbatim: Windows `MEMORYSTATUSEX` (both), `CreateMemoryResourceNotification` (both); kernel `proc.html` MemAvailable,
  `psi.html` trigger, `cgroup-v2.html` (both); Apple `os_proc_available_memory` (all three; its platforms list iOS, iPadOS,
  Mac Catalyst, tvOS, visionOS, watchOS, no macOS, as the page says), `DISPATCH_SOURCE_TYPE_MEMORYPRESSURE`, `…_WARN`
  ("at the warning stage"), `…_NORMAL` ("has returned to normal"); Android `ComponentCallbacks2` (`RUNNING_LOW`,
  `RUNNING_CRITICAL`, and "Starting in API level 38, this signal is repurposed to indicate per-app memory pressure against
  system-imposed limits"), `ActivityManager.MemoryInfo` (both). Not re-fetched: the Windows page-file page, Apple's
  Activity Monitor guide, `getMemoryClass`, "polling is not recommended" (quoted in the earlier sources file §8, not here).
* **Our use (§2), recomputed from the code at `74254bdf1`.** Defaults: `--budget` `64 << 20`, `--credits` 4, decoders
  `min(3, cores)` (`window.rs` 42–49, 402); `Windows::default` 6 MiB / 15 MiB (`transport.rs` 24–27); jobs and decoded
  channels both `a.credits` (`window.rs` 406–407); scratch `Vec<i32>` resized up, never shrunk (`decode.rs` `alone`).
  A decoder reserves its credit before it takes a job (`view.rs` `decoders`), so decoded frames in flight are at most K:
  the page's K × s is right. Arithmetic: P = 3328 × 4096 = 13.63 M; s = 26.0 MiB; 4P = 52.0 MiB; 2560 × 1600 × 4 × 3 = 46.9
  MiB; the store holds 2 frames. Browser figures (430 MiB + 1.08 ×, 180 ms) match the browser page §3; 256 MiB matches
  `controller.js` `VIEW_MEMORY`.

## Blocker

**B1. Our use is undercounted on an AV1 series, and the floor's sum is off.** (*derived* from the code)
(a) `decode.rs` `payload` collects a second `Vec<i32>` of n samples (`let out: Vec<i32> = self.samples[..n]…collect()`)
before narrowing, so each AV1 decode holds 4P beside its scratch: N × 4P = 3 × 52 = 156 MiB more at peak on a series
the size of `dbts_b_max`, one of the two series §5 names (`dbts_b_max-q8-g1`). `decoder.copies()` already counts it
(1 + av1). Neither §2's table nor §3's `U` and floor carry it; the rule built as written would under-budget by up to that
much on exactly the series where it matters, against its own premise ("count every part").
(b) The floor: §3 says "208 MiB of frames, about 340 MiB with the rest". By §2's own terms the rest is
T 15 + 4P 52 + s 26 + painter (s + 47 = 73) = 166, so 374 MiB plus a coded frame, plus 52 more for one AV1 decoder.
(c) Smaller, same table: each decoder also holds its job's coded frame while decoding (K + N coded frames, not K).
**Fix:** the page's §2 row and §3's `U` and floor carry the AV1 copy (per AV1 decoder 4P while it decodes), the floor's
sum recomputed, "about 400 MiB" and "a sixth" rechecked, `design.md` Open 6 and the result's numbers moved with them.
The copy itself is a waste the rule's build should remove (map straight into `narrow`, as the HTJ2K path does); the native
path is paused (the owner, 2026-11-15), so the fix names it on the page as what the build removes, like the scratch, and
changes no code. Fix row MEMORY-BUDGET-FROM-DEVICE-FIX and its review appended.

## Minors (none blocks; gathered as the file's rules say)

* **m1.** §3 rule 3: "a frame let go is in the native cache, so it costs a decode … not a fetch" holds only with `--cache`;
  the default is none (`window.rs` 395–403), where a frame let go costs a fetch.
* **m2.** With a cache, the store evicts only frames whose write has finished (`view.rs` 362, `w.load`), so a halving on a
  warning may not free at once; the rule's "at once" should say "as writes finish" or the build should change it.
* **m3.** On iOS, `R + what we hold` is the app's own limit, not memory shared with other apps; the ½ there leaves half
  of our own limit to no one. The page's reason for ½ ("the other half to the apps beside us") is the desktops' and
  Android's; §5 should set iOS's share apart (*theory*).
* **m4.** `docs/native/design.md` Open 6 gives the proposed rule but not the options with what theory predicts for each
  (CLAUDE.md §Docs: *Open* lists options); the fixed 64 MiB, a fixed larger one and the rule are §5's arms and fit there.

## Verdict

Sources sound and verbatim; the rule's shape (count every part, half the room, halve on a warning, slow growth, shed
before the floor, refuse rather than be killed) answers the brief's five parts and is labelled theory; the browser's
least change and the refuting test are sound. B1 must be fixed before the page's numbers are relied on. Not merged
(the row's output: "not merged").
