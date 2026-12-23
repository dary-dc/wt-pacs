# ONE-DOWNLOADER-DESIGN-REVIEW: findings

2026-12-23, blind (the page by im2rnFcx; this review by D4roNEhC). Read: `docs/client/evidence/one-downloader-design.md`
on `claude/one-downloader-design` at `91acf7e21` (PR 761, into `claude/one-connection-trial` at `d9e6158a4`); code at
`d9e6158a4` (the branch changes no code: `git diff d9e6158a4 91acf7e21 -- client server scripts` is empty). Nothing built
or run; every finding is **read** (file and line at `d9e6158a4`) or **derived** (arithmetic shown).

## Checked and right

* §1's table, by its lines: the instance is `viewer.js:360-378`, `view.js:82-90`, `view-worker.js:99-102` (32 lines with
  their comments, "30" fair); `pairFetched` `viewer.js:330-340`; `planner.rs:96-98` ends the fill on an ask unless the lab
  lever `fill_resumes` (`lab_levers.rs:70`, off by default) is on; `link.rs:131-136` awaits each frame's write;
  `link.rs:68` heads a frame with its index only; `admission.rs:9` is 16 an address; `cache.js:5` 256 MiB in memory.
* The level series as precedent: the page's metadata keeps `frameCount` F and `resolutionPreview`
  (`level-series.mjs:64-67`, `viewer.js:74`), digests `[null × F, …]` (`viewer.js:291`); the bundle's own header holds 2F.
* §2's side path does not disturb the session: `requestFrame` arms a waiter and leaves the fill alone
  (`frame-session.ts:241-254`).
* §3's arithmetic: −4 = 28 + 9 + 12 − 53; +17 with the server's 30; 21 = 30 − 9.
* §4, recomputed: 2.99-3.18× = (2.11 + 4.2..4.6) ÷ 2.11; 3.98× = (2.11 + 6.29) ÷ 2.11 (6 MiB = 6.29 MB); 1.22× =
  (2.11 + 0.46) ÷ 2.11; disk 1.82× = (0.46 + 2 × 2.11) ÷ 2.57; today's floor + 0.14-1.68 s and the pause's + 0.09-0.46 s
  are REL's and PR's "left over the floor" in U:§2 (`one-connection-for-both-series.md:328-329`); 41-204 ms and
  +0.09..+0.84 s are the blind review's B1 (`docs/queue/EXACT-ONE-DOWNLOADER-THEORY-REVIEW/findings.md:32,39`).
* Gate's docs steps on the branch (already up to date with its base): line docs within 12 288 B (transport.md 12 285 B);
  `scripts/check_links.py` 3 unresolved, all older than this change (`docs/av1/queue.md`, `docs/cloud-queue.md`).

## Blocker

**B1. One bundle drops E's fill cap without a reason, so a whole-series fill runs into the exact frames, and §5 step 1's
"nothing changes for a reader" holds only for clients that name both ends.** `docs/WIRE.md:51`: "either end may be omitted
(`from` → 0, `to` → the last frame), `{}` is the whole series"; `fill_range` reads an absent `to` as `frames − 1`
(`planner.rs:155-158`) and `frames` is the store's count (`server.rs:507`), 2N in one bundle. U:§1 listed exactly this part
for E ("a fill capped at `N−1` on a paired series, so `{}` keeps meaning the view", `one-connection-for-both-series.md`
§Under the new goal §1); the design page neither keeps it nor counts it. Today's browser and native clients name both ends
(`frame-session.ts:270,459`, `client/native/src/transport.rs:88`), so the release is safe in practice; the protocol is
not. A client that asks `{}` of a one-bundle series is sent N view frames and N exact ones: **5.6× sent for each byte
needed** on `dbts_b1` ((0.46 + 2.11) ÷ 0.46, derived). *Fix:* either the planner caps an open `to` at `exactFrom − 1`
(the server reads `exactFrom` already; counted in §3) or `{}` is redefined in WIRE; say which in §2, §3's server row and
§5 steps 1-2, and the trial's page names the test (a `{}` fill on a one-bundle series ends at N−1, mutated).

## Minor (no fix row of their own)

* m1. The pause's "adds 72 lines" is not reproduced: `git diff --numstat 524e57ed0 d9e6158a4 -- client server`, tests,
  `dist/` and the manifest left out, is +68 −4 (consumer 5, downloader 28/2, frame-session 21/2, controller 13,
  view-worker 1). Give the command and the count it gives.
* m2. §3's "client added" omits the controller (`controller.js:396,404,423`: `exactClient` becomes the one client with
  `N + i`) and its test fakes' new shape; a few lines, inside the estimate's noise, but named.
* m3. One shared cache: the memory cache stops storing past 256 MiB (`cache.js:32`); today the exact frames have their own
  256 MiB. Under one, about 120 presses (256 MiB ÷ 2.11 MB) leave later view frames uncached, so a revisit sends them again
  where OPFS refuses. Say it in §3's caches row, or keep two budgets under one key space.
* m4. §4's table gives 1.00× for a press while the text gives up to 1.22× "in every design": state that the column leaves
  out the slice's own view frame, or put 1.00-1.22× in every row.
* m5. §5 step 4 lists WIRE's ask `≥ N` but not WIRE §The envelope ("the series' metadata names the codec", WIRE:87),
  which becomes "by index range, `exactFrom`".
* m6. The lab lever `--send-window-follows-cwnd` sizes the window by the store's largest frame (`server.rs:155-157,210`):
  on a one-bundle store that is an exact frame, 2 × 2.11 MB instead of 2 × 0.46 MB. If the trial uses it, its arms differ
  in window; the trial's page should say so.
* m7. A candidate not weighed: the second downloader kept, its session pooled on the view's connection (the WebTransport
  API's `allowPooling`; the W3C draft: "multiple WebTransport sessions on one connection, when pooling is enabled"). It
  would keep the 30 lines and drop the second connection; whether Chromium and the server support it is not checked here.
  One line dismissing it with a source.
* m8. `docs/lines/transport.md` lost "E trial owed (12-23)"; EXACT-ONE-DOWNLOADER-TRIAL is still owed (line docs hold the
  work in flight).

## Verdict

One blocker (B1): its fix row ONE-DOWNLOADER-DESIGN-FIX and review appended to `docs/queue-measure-2026-12-22.md`. Not
merged (the brief: not merged). The design's recommendation stands with B1 fixed: B1 costs the server about two lines.
