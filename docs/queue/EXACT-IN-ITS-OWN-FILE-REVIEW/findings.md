# EXACT-IN-ITS-OWN-FILE-REVIEW: findings

Blind review, 2026-12-24, of `claude/one-downloader-design` `f8a51f948` (draft PR 761, into `claude/one-connection-trial`):
`docs/client/evidence/one-downloader-design.md` §6 and its top correction, `docs/client/design.md`'s line, `docs/lines/transport.md`.
Every *read* citation of §6 was opened at `84c71627d` (`claude/one-downloader-trial`) and at `f8a51f948`. Nothing built or run;
docs only, so no gate beyond the line-doc size: a scratch merge of the branch onto `claude/one-connection-trial` (`a31dd5a76`,
not pushed) is clean, three files, every line doc within 12 288 bytes.

## What holds (read)

* `exactSeries` is written by ingest (`lab/av1/tools/ingest_coded.py:61`, `ingest/from-parser/same.py:69`) and read by the page (`client/viewer/pair.js:5-17`).
* `checkPair` compares codec, frame count, size, bits, sign, the read-as fields and the 16-hex `sourceFingerprint`, and asks an xxh3-64 digest for each frame (`pair.js:25-38`).
* E's side path already takes its digests from the **exact series' own metadata**, padded with N nulls (`viewer.js:380-387`, `downloader.js:786-789`), and `checked` hashes by `m.index` (`decoder.js:30-43`); `quality` labels *lossless* only on an exact frame whose check passed (`controller.js:380-386`). So the page's claim that a wrong or replaced exact file loses the label and never gets it falsely holds, and no server pair check or pair digest is needed (theory resting on that read).
* An ask past the planner's count is refused (`planner.rs:162-168`, `frame_in_range`); the tree holds a store while a session reads it (`series_tree.rs:125-169`); `FrameStore::with_index` takes another container's table (`frame_store.rs:51-53`).
* The containers' figures are those of `docs/disk-layout/containers.md` (MXF cold open 14.7 ms against `sbnd2`'s 161 µs at N = 335, line 519; the verdict, lines 540-551).
* E's recount: passes on DEEP18, LTE and CLEAN, LOSS not decided (`exact-frames-as-further-indexes.md` lines 292, 323).
* Nothing outside the brief changed: the row's commits touch the three docs only; the release is not changed.

## B1 (blocker): the page's own decision is left unanswered under separate files

The page opens with its decision: "Whether a design exists that is simpler than today **in code and in parts at run time**".
§6 counts form (b) only "above E's parts" (+28 server, +2 client), and §For the owner says "About 28 server lines and 2 page
lines are added", but E as built is itself not today: §3 counts it against today. Under (b) the page keeps `pairFetched`
and its fetches (§6.4: "`pairOf` and `checkPair` unchanged"), so the client removes the instance's 30 lines, not one
bundle's 53 (§3's E column already says 30), and the ingest append's 12 is not paid. **Derived from the page's own theory
counts:** removed 30; added client 28 + 2, server 31 (E's band and loop write, §3) + 28 (§6.1) = 89; **net about +59 lines
against today**, against one bundle cured's +18 and one bundle minimal's −3. At load the exact series' metadata and
transport file are still fetched (§3's "at load" row reads "none" for one bundle). Parts at run time are still one worker,
one session, one admission place. So under the owner's separate files one downloader is simpler at run time and **not**
in code; neither §6 nor §For the owner says so, and the held build's decision rests on that cost.

*Fix:* §6.1 gains the net-against-today line for (b) (and (a), (c)), in §3's terms, with the run-time parts beside it; §3's
E column is filled in from it rather than pointing to §6.1; the page's decision gets its answer under separate files in
one sentence; §For the owner states the net, not only the increment over E. No measurement; a docs change on
`claude/one-downloader-design`.

## M1: (b) as written needs `--root`; under `--series` it is (a)'s flag

`Sessions::store_for` reads the session's URL only under `--root`; under `--series` "the path is not read"
(`server.rs:219-229`), so there is no tree in which `?exact=` can be "found as the view is". The single-series deploy
(`deploy/server-start.sh` without `EVERY_SERIES`, `deploy/README.md` §An optimal-quality series, the `pair` profile), the
local dev server (`server/dev-server.py:174-180`, `--exact-transport`) and the lab harnesses that run two servers all run
`--series`. §6.1's row "deploying a series: nothing new; the `pair` profile's second server on 4434 goes" therefore holds
under `--root` only (which `deploy/host-setup.sh:58` writes by default); under `--series` (b) needs `--exact-series PATH`,
(a)'s about 8 lines, and what the server does with `?exact=` under `--series` is not said. The held build's step (1)
already allows the flag ("only if the deploy needs it before the tree"); the design page should say the same. Does not
change the recommendation. *Fix:* in the same fix row: §6.1's (b) column names `--root` and the `--series` case, its count
and what `?exact=` under `--series` does (refused, or the flag).

## m1, m2 (wording, gathered into the same fix row since one is owed)

* m1: §6.1 calls the 2026-10-13 container verdict "measured"; `containers.md` labels it "*proposed*" (line 540). Its rows are measured; the verdict is a proposal.
* m2: (c)'s case cites MXF's 14.7 ms open; for AV1 in MP4 the same table shows a tie on open (159 µs) and bytes, and the arm failed only the round trip ("AV1 not packable by the tool", line 545). The owner named MP4 for AV1, so (c)'s cost for the view's file is the packer and the parser, not the open.

## Verdict

One blocker (B1), one major (M1), two minors. Not merged (the brief: "not merged"). Fix row EXACT-IN-ITS-OWN-FILE-FIX and its
review appended; EXACT-OWN-FILE-BUILD (held) now needs the fix's review.
