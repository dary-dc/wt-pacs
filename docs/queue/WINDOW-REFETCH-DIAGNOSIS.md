state: started
started: 2026-12-01 15:26 UTC
heartbeat: 2026-12-01 15:32 UTC
by: cu8XMTYt
outputs: claude/window-refetch-1130 (not yet pushed)
## Resume
Done: read the findings and cache-plan §11.1 (paths 1-6). Reproduced the in-flight restart with a timed stand-in
(one frame per 74 ms, a fill ended by any message, as docs/WIRE.md §An ask during a fill): `setWant` widens the want
to whole groups and `ack` deleted the begun group's records, so the group's acknowledged head counts unsent, the run
ends and the group is asked again from its keyframe; then the re-asked keyframe can take the decoder whose chain was
mid-group and the next frame fails "frame N of its group did not decode". Next: failing tests in
`client/view/window.test.mjs` / `downloader.test.mjs`, the fix, the backward waits.
## Result
