state: done
started: 2026-12-06 22:17 UTC
heartbeat: 2026-12-06 22:20 UTC
by: hoqg9YVQ
outputs: findings here; a rerun and a lever-off mutant's rows in docs/queue/CACHE-COLD-READ-REVIEW/ (rerun/, lever-off/); no commit to claude/cache-cold-read; nothing merged
## Resume
Done 2026-12-06 22:21 UTC. Reviewed claude/cache-cold-read at f8ae09797 whole (git diff ab2cc0fb0 f8ae09797: 18 files, docs and lab only, no product file).
No blocker, so no fix loop. The three findings below are for the branch's next writer (none is a row; the branch is not merged and has no PR).
Commands used: `node lab/opfs-cache/cold-read/run.mjs --rounds 8 --frames 48 --out DIR` (rerun), the same with direct.py's
`if i in cold:` made `if False and i in cold:` and --rounds 4 (lever off), `summary.py DIR/rows.jsonl`; comment_budget.sh,
check_links.py (0 unresolved), check_personal_paths.sh, plan.test.mjs and cache.test.mjs passed on the branch.
## Result
**No blocker.** The verdict (a decoded frame's cold read ~26-28 ms against ~97 ms to decode its view again on a 4-core cloud host;
coded only stands, the phone failing on writes) holds and replicates. Checked: the sources (CDD §8.2 H-0-3, H-1-1, H-1-3 and the
measuring sentence, under media performance class V, verbatim; file_posix.cc at b796ea3c: `open_flags |= O_RDWR;` and the open()
line, no O_DIRECT in the file); the cited numbers (groups.md O|G1|Q8 97.1 WebCodecs and 135.0 dav1d; device-model R 57.1; 127 MB/s
in docs/design/client.md; §3's 358 MB/s and 37x); every ratio and break-even of §7.4 (230 and 500 MB/s, 68 ms) recomputed.
Measured here (*measured*, another session of the same host kind: 4 vCPU Xeon 2.10 GHz, 15.7 GiB, Chromium 158.0.8127.88, 17 039 360 B
pseudo-random frames, the product's cache.js; one cloud host, not a phone's or laptop's flash):
* Rerun, 8 rounds x 48: D 28.5 / 27.7 ms, P 26.9 / 26.7, later 21.7 / 22.3; D - P +2.3 (-1.8-5.4), 7 of 8 rounds; 384/384 whole; 0 of 4 161
  pages resident for D, all for P. Saturation as written (1.14 GB/s at two readers).
* Lever-off mutant (the O_DIRECT copy skipped), 4 rounds: D 21.4 / 21.7, P 22.0 / 21.8, D - P +0.1 (2 of 4), all pages resident: killed.
  The branch's own mutant (10 ms held inside the first read's timer) only tests the summary's columns, not the lever.
Findings (none blocks): F1 §7.3's "a new process costs nothing (P against a, b: +0.2 ms)" did not replicate: +4.5 (0.2-5.0) ms here,
P 3.5-5.4 ms over the later reads in 7 of 8 rounds (round medians), though +0.2 again in the lever-off run; the split floor / disk / new process is host-
and run-dependent, so the sentence should say "in that run" and §7.3's "positive every round" becomes 8 of 8 there, 7 of 8 in a rerun.
F2 add the lever-off mutant beside the held-read one in §7.2 (rows here). F3 nits: §7.1 cites file_posix.cc :610-661 but the quoted
open() is line 664; direct.py's `word_of` docstring names page.js, the function is in lab/devices/coldread.js; the protocol was
written by the session that ran it, as §7 says (CLAUDE.md §Measurement asks for a separate session).

For the owner: the question was whether a big decoded slice read back from the browser's storage, when the computer has nothing
of it in memory, is faster than decoding it again. I ran the same test again on a fresh cloud machine of the same kind: reading
and checking one 17 MB slice took about 28 ms from disk, against about 97 ms to decode it again, so reading wins by about three
and a half times, as the first run found. I also broke the test on purpose by skipping the step that pushes the slices out of
memory: the disk-cold reads then became exactly as fast as the memory reads, which shows the step does what it claims. One detail
did not repeat: the first run found that a newly opened browser reads at no extra cost, and on my run it paid about 5 ms more on
its first read; that changes nothing in the conclusion. The recommendation stands: keep only the compressed slices, because the
phone cannot write decoded slices as fast as it makes them.
