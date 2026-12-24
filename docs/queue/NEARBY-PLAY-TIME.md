state: done
started: 2026-12-24 04:33 UTC
heartbeat: 2026-12-24 05:26 UTC
by: VuZJvVTZ
outputs: claude/nearby-play-time, 9763f5f2f, PR 809

## Resume

2026-12-24 05:25 UTC: result pushed at 748d8c35f: decode-bound (outcome A), no fault; next: gate --quick --brief, scratch merge size check, draft PR into claude/nearby-strip-design, done
2026-12-24 05:06 UTC: campaign running, 35 of 64 runs landed (rows.jsonl uncommitted while it appends); next: summary, result, design.md line, line doc
2026-12-24 04:56 UTC: campaign running (64 runs, 17 landed and pushed at a319aa9a8); if stalled: restart serve.sh then campaign.sh into a new rows file for the rounds missing; next: summary, result section, design.md line, line doc
2026-12-24 04:56 UTC: campaign running (64 runs, 17 landed and pushed at a319aa9a8); if stalled: restart serve.sh then campaign.sh into a new rows file for the rounds missing; next: summary, result section, design.md line, line doc
2026-12-24 04:46 UTC: protocol pushed at 5de9c9e34 (docs/client/evidence/play-outruns-decode.md); next: the 64 counted runs, hosts: lab/viewer/play-lag/serve.sh /home/user/data/series dbts_b1 /home/user/release (release worktree at 8d8f81d40; series by scripts/demo-series.sh from dbts_b1), then lab/viewer/play-lag/campaign.sh docs/client/evidence/raw/play-outruns-decode/rows.jsonl; summary.py reads them
2026-12-24 04:34 UTC: claimed 04:35; branch claude/nearby-play-time from claude/nearby-strip-design abd422761; fetching dbts_b1 (852 MB, IDC) to /home/user/data/dbts_b1, building series-server; next: the page's protocol pushed before any counted run
2026-12-24 04:33 UTC: claimed. Next: the brief.

## Result

Decode-bound (outcome A), no fault: `docs/client/evidence/play-outruns-decode.md` on `claude/nearby-play-time` (draft PR 809 into `claude/nearby-strip-design`), protocol pushed at `5de9c9e34` before the first counted run.
Measured: 64 runs on the product's viewer in headless Chromium, seeded order, none void. The release `8d8f81d40` and the branch `abd422761`; `dbts_b1` (50 × 2560×3328, 10 bits) at G 8 and G 1; 100 and 200 ms a step; the browser on 4 cores or pinned to 1. Every frame was in the device's cache before each play.
On 4 cores the decode rate alone was 18–30 frames/s, about 85 ms a frame. None of the 32 runs had a late tick, a skipped frame or a step over 50 ms, on either tree. Each frame landed at least 690 ms before its tick. Cache read 2–6 ms, ack 0.1 ms, paint at most 10 ms after its tick.
On 1 core at 100 ms the rate was 7.9–10.4/s, about the play's 10, and both trees fell behind alike (27–46 late ticks in 160 a cell).
No frame was decoded behind the reader with its whole group behind, in any run.
The release alone had late key steps on 1 core at 200 ms (3 of 8 runs, up to 162 ms; the branch 0 of 8). Its G 8 queue makes a frame wait 144–347 ms for a decoder (0 on the branch). The branch's fix under review (PR 799) already removes this, so no new fix row.
Fixtures and limits: one public series, loopback, software decode, one 4-core cloud container. One core stands in for a slower machine. No time here is a phone's or a reader's.
Gate: `--quick` stopped at its prerequisites (no wasm-pack here). Comment budget, line-doc size and syntax pass. No product code changed, and CI does not run on this branch.
Owner: the owner's machine's decode rate is unmeasured. Where it is below the play, by arithmetic a larger window only delays the outrun, and faster (hardware) decoding removes it.
