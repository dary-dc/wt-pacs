state: started
started: 2026-12-03 13:35 UTC
heartbeat: 2026-12-03 14:10 UTC
by: QoY2cwfH
outputs: claude/memory-churn (to come)
## Resume
claude/memory-churn: §7 predictions, rig, the 21 counted rows (lab/viewer/rows/memory-churn.jsonl, 3 rounds x 7 arms) pushed.
The cause is shown (shared arms 5.0-9.7 GB peak in 90 s, transfer 0.85-1.0 GB, forced gc back to ~450 MiB).
Now: the timing run of the fix, shared vs transfer on the parent (the fix flips the default to what pixels:"transfer" does):
`NODE_PATH=$(npm root -g) node lab/viewer/memory-churn.mjs /home/user/series 8 "shared=dbts_b1-q8-g1:10" "transfer=dbts_b1-q8-g1:10:transfer" "a-shared=dbts_a1-q8-g1-cut:10" "a-transfer=dbts_a1-q8-g1-cut:10:transfer" >> lab/viewer/rows/memory-churn-timing.jsonl`
Then: the fix commit (frame-buffer.js default ArrayBuffer, `pixels: "shared"` the lab's old arm, decoder.test.mjs mutated),
§7's result, the line doc, the status Result.
## Result
