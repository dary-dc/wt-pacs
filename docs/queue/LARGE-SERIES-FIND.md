state: done
started: 2026-12-02 05:26 UTC
heartbeat: 2026-12-02 05:33 UTC
by: Ddmy9L8N
outputs: docs/queue/LARGE-SERIES-FIND/findings.md on claude/work-ledger (3dbddf90e and this commit); docs/lines/codecs.md §Open item 7
## Result

1. Earlier searches listed first (FIXTURES.md §Provenance: NETPROBE, NATIVECINE, POCGAP; data.json; DATASET-HUB) and not
   repeated; new here, IDC v25's index queried by size, 13 headers read by range, BUVFM's zip directory read by range.
2. Top three, all EA1141, CC BY 4.0, lossless, in scope, fetch commands in findings §The top three: (1) a DBT volume of
   1 444 961 324 B, 53 x 4096x3328, 10 bits: 1.70x dbts_b1's bytes (measured); (2) a DBT volume of 97 x 2971x2016,
   12 bits, 1.16 GB: 1.94x dbts_b1's frames; (3) a study of 8.45 GB, 39 series, 8 DBT volumes (multi-gigabyte study).
3. Then: BUVFM's 120 full-length breast clips, up to 1 109 x 512x512 (MJPEG, lossy-sourced, CC BY 4.0); a 6.6 GB
   liver cine series (lossy, off scope); BCS-DBT's 104-frame volume (CC BY-NC 4.0, as POCGAP found).
4. EA1141 holds 200 DBT volumes larger than dbts_b1 and 47 studies over 4 096 MB. Coded sizes are derived only (at
   dbts_b1's ratio about 181 MB for (1)); nothing was fetched or coded.
5. Fixtures and limits: metadata only; frames read from 13 headers, not all 4 262 volumes; licences from IDC's and
   Zenodo's licence fields, not each page; breast ultrasound re-checked on Zenodo and Hugging Face only, since 10-11.

For the owner: our biggest test series, dbts_b1, is 852 MB as the scanner wrote it and 107 MB once coded exactly. The
same public collection we already use holds bigger ones under the same open licence: a volume 1.7 times larger with
much bigger frames (4096x3328, more than six 1080p screens each), a volume with almost twice the slices (97), and
whole exams of 8 GB or more, eight tomosynthesis volumes each. Those three are the next fixtures for the window, the
resolution preview and a multi-gigabyte study; each is one curl or one idc-index call. Breast ultrasound has nothing
new: the longest open clips run to about 1 100 frames but were saved as lossy video, so they test frame count only.
Decision for the owner, none required now: whether to fetch and code (1)-(3) into the fixture set next week.

## Resume

Done. No review row: the brief asks for findings in the status file and names none; no PR.
