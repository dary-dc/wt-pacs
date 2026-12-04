state: started
started: 2026-12-04 17:46 UTC
heartbeat: 2026-12-04 18:00 UTC
by: LGE3KvJo
outputs: (in progress) findings here; scripts and rows in docs/queue/LOSSLESS-BACK-REVIEW/; reads claude/lossless-back at 873c593f4
## Resume
Running (from 17:56 UTC): docs/queue/LOSSLESS-BACK-REVIEW/matrix.sh, stops.mjs and wrap.js (to be pushed with the rows): parent c299b0c32 and fix 873c593f4 side by side, the series server killed for 10, 60 and 300 s, two rounds in opposite orders, us_cine_smoke only (no DBT fixture in a cloud container). Setup: cargo build --release -p series-server; server/scripts/gen_dev_cert.sh --if-needed; worktrees of both commits with client/dev-transport.json, server/dev-cert and wrap.js copied to client/transport/ts/dist/probe-wrap.js. If stalled: rerun matrix.sh (about 35 min). Read so far: the fix's diff, Chromium's throttle source as LOSSLESS-BACK copied it (a dial cancelled while held is not penalised), client/view/controller.js #fetchExact and #wait.
