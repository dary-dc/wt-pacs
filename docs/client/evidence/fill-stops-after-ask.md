# Can a fill stop after an ask made during it?

**Question:** The gate's `client/contract/ask-during-fill.html?client=downloader` was red once on CI (run 51697083194,
attempt 1, code of `claude/release-v0` `2b7610d05`): `the fill completes without being asked again (63 of 120)`, then
green on its rerun and on the release's own push. Does the downloader's fill stop after an ask made during it (a product
defect), or does only the test's wait end too soon (its timing)?

## Protocol (2026-12-25, before the first counted run)

**Decision.** Product defect → trace which side drops the rest of the fill, fix it by its design, a test that fails
without the fix. Test timing → the page's wait becomes an event, never a longer timer. Neither reproduced in 400 runs →
the page says, on a red, what it saw, and the gate's next red decides.

**Theory.** The page waits for 500 ms with no frame after the ask is served, then counts. The downloader asks for the
rest on the asked frame's envelope head (`docs/WIRE.md` §An ask during a fill); its stall watch re-dials only after
3 s with no byte (`deadlines.stallMs`). So a red at 63 means a pause of at least 500 ms after frame 63, 40-odd frames
after the ask: the rest was asked, ran, and stopped or paused. Predictions: *defect* — the rest never comes within 4 s
more, or comes only by a re-dial (the telemetry's `resumedAt` or `recycledAt` set); *timing* — the rest comes on the
same session within 4 s, with no re-dial, and the server's session line shows the cause (`lost`, `congestion_events`).

**Rig.** `lab/ask-during-fill-loop/run.sh 200 downloader`: `run_wire.sh`'s server and series (200 synthetic frames of
256 KiB, 2 MB send window, debug build), one server for every run, the page driven by `drive_page.cjs`, one row per
run in `rows.jsonl` with the page's log and the server's session lines. On a red, the page now waits up to 4 s more
and logs how many more frames came, the last twelve arrivals with their times, and the telemetry's re-dial stamps.
`.github/workflows/ask-during-fill-loop.yml` runs it on `ubuntu-24.04` twice: idle, and busy (one `yes` a core).
*Behaviour, not time:* a runner's times are not a phone's, and nothing here is quoted as a reader's wait.
