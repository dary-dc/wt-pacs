state: started
started: 2026-12-03 14:15 UTC
heartbeat: 2026-12-03 15:08 UTC
by: QNhSnCQm
outputs: claude/view-feel (lab/devices feel round and its dry run, docs/phone-rows/view-feel.md; cloud rows landing in docs/phone-rows/raw/view-feel/)
## Resume
Pushed on claude/view-feel: the phone command (`release_round.sh feel`, dry run green: 3 rounds, 9 opens, none failed), a fix to the
page hook's first picture (frame 0's latest paint was read: a step back to 0 or its exact frame moved it; the mobile round's J cell
too), `whole` watched from the open, `lab/devices/feel/cloud.sh`. The 135 ms decode floor is moot here: this container decodes a
dbts_b1 view frame in 250-330 ms (decodeMs, measured), slower than the phone's 133-135; the lever works (600 ms held).
Running since 14:49 in /home/user/vfrun (a worktree with decode-floor.patch applied): `cloud.sh docs/phone-rows/raw/view-feel 8`,
open-plain and lte-plain alternated, 7 arms a round. If this session dies: the rows already pushed stand; rerun the same command
on a fresh worktree (it resumes per condition dir), then `python3 lab/devices/release_read.py .../open-plain/rows.jsonl`.
Next: push rows every ~20 min, the read, §4 of view-feel.md, the answer.
