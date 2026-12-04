state: started
started: 2026-12-04 01:47 UTC
heartbeat: 2026-12-04 01:51 UTC
by: BTJTQWHx
outputs: claude/middle-phone-bench (from claude/phone-run-2 c89370d70; draft PR into claude/phone-run-2 at the end)
## Resume
Done (claude/middle-phone-bench): held.js (cell 1's in-memory decode moved out of bench.js); static-bench-plan.mjs and its test (10 arms in Williams rows: cell 1's 8 and route-policy 6's split-1, split-2; drift arms last; reading: saturation, drift, split verdict); static-bench.html/.js (both SBND bundles fetched whole, arms decoded from memory, rows logged and saved).
Next: make_static_bench.sh (copies client/ and lab/devices + bundles into a static dir); static_bench_dry.mjs (node static host with COOP/COEP, headless Chromium, synthetic pair from round_headless.sh's packing, ?mutate=1 must fail every HTJ2K arm); mutate the plan test; README section, round-2.md line; docs/lines/client.md; gate --quick; draft PR; append MIDDLE-PHONE-BENCH-REVIEW.
ingest/tools.sh building in the container (needs meson: pip install meson ninja).
