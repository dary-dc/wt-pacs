state: done
started: 2026-12-06 14:47 UTC
heartbeat: 2026-12-06 15:10 UTC
by: mNV61btg
outputs: claude/pacs-sync-mr2 69573793b (from main ab2cc0fb0), draft PR 503 into main: lab/metadata-store/rsync-list/ (count.py, measure.py, summary.py, README.md, rows/calls-2026-12-06.jsonl 192 calls, rows/summary-2026-12-06.txt), docs/ingest/rsync-updates.md §7.1 new and §0, §6, §6.1, §8 corrected in place, docs/lines/metadata.md; here docs/queue/PACS-SYNC-MR2/ (protocol.md pre-registered at 392ca45a5, findings.md, the same scripts and rows); PACS-SYNC-MR2-REVIEW appended. Gate --quick --no-browser green at 69573793b.
## Resume
Done 2026-12-06 15:10 UTC. Next: PACS-SYNC-MR2-REVIEW (due 12-06 16:00).
## Result
* Measured (rsync 3.2.8, ct: 262 instances, 526 groups, written by the PCS's parser; synthetic 2 000: 4 002 groups; 3 interleaved runs, within 20 B):
  the metadata call's file list is 55 892 B (ct) and 383 601 B (2 000) raw, and exactly the same under -z, --zc=zlib and --zc=zstd --zl=1.
* Prediction (rsync-updates.md §7): raw 40-60 KB / 300-420 KB holds; "-z <= 0.6x" contradicted (1.000x). rsync(1): -z "compresses the file data".
* §6.1's condition (2), listing <= 34 KB / <= 221 KB: fails. Derived by #223's rule from the measured whole call (100.5 KB, 591.4 KB):
  P4 - P3 = 1.50 s (ct) and 9.06 s (2 000) at 0.5 Mbit/s up -> P3; 0.75 s / 4.53 s at 1 Mbit/s and 0.37 s / 2.27 s at 2 Mbit/s -> E (P4).
* Limits: one real series, one synthetic; bytes only, one host; rsync code not read; M-R3 not run (its share, 1.26x and 1.79x, recorded only).
* For the owner, in plain words: before sending files rsync sends a list of them, about 70 bytes a file. We assumed -z would shrink that
  list; it does not, it only shrinks the files' contents. For a normal CT series the list is 56 KB, for a 2 000-image one 384 KB. On a
  0.5 Mbit/s rural uplink that is enough to make "resend all the metadata each time" (P4) slower than "ask the PACS what it lacks"
  (P3) by more than the 1 s and 5 s bars agreed for it; from 1 Mbit/s up, the simpler P4 stays inside them. The choice stays yours;
  packing the metadata into one file before sending might rescue P4 at 0.5 Mbit/s and is not measured.
