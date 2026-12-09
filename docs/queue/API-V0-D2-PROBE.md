state: started
started: 2026-12-09 11:46 UTC
heartbeat: 2026-12-09 12:03 UTC
by: pkQr4ydG
outputs: claude/api-v0-d2 (from claude/release-v0 5ae01d87e): a3907b5fb tick out; 26f976163 + 825e589f9 the lab door; 281f35ae1 valueAt out; 883f96a9b and the next docs commit: ARCHITECTURE.md, design/client.md, client/design.md and .html as the probe leaves View; docs/client/evidence/view-lab-door.md started
## Resume
2026-12-09 12:03 UTC: probe commits and docs pushed (tip 3 docs commits past 281f35ae1). Prerequisites installed. First gate on the tip: everything up to the
viewer check passed (viewer check whole, TS and WASM, through the door); it stopped at lab/page-open/stale-port.mjs on an environment fault
(global playwright 1.56.1 wants headless_shell-1194, the container has 1243; worked around outside the repo by a copy under
/opt/pw-browsers/chromium_headless_shell-1194). The gate re-runs on the tip now.
Next: gate on a3907b5fb (tick) and 825e589f9 (door); evidence page; client line; result.
## Result
