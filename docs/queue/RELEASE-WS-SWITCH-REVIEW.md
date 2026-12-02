state: started
started: 2026-12-02 12:06 UTC
heartbeat: 2026-12-02 12:22 UTC
by: WWBh5CEu
outputs: claude/release-ws-switch-merged cfada6a7d (PR 464 merged onto claude/eval-release 771e18524; one conflict, docs/lines/client.md's dated line, both kept)
## Resume
Merged tree pushed: claude/release-ws-switch-merged cfada6a7d. Mutants M1-M6 re-run on it: 6 of 6 killed (RELEASE-WS-SWITCH-REVIEW/mutants.jsonl). Code read: head.js, build.sh, product_test.sh, crafted.mjs,
entrypoint.sh, check_equivalence.sh, dev-server.py and its test; no blocker so far. Next: prerequisites (npm ci in
client/transport/ts, playwright, fetch_openjph.sh, fetch_xxh3.sh), mutants M1-M6 re-run, an end-to-end ?client=ws load
against the server with --websocket (the PR's stated gap), scripts/gate.sh --quick on the merged tree, findings into
PR 464's body, then the merge: git push origin claude/release-ws-switch-merged:claude/eval-release (fast-forward only
if claude/eval-release is still 771e18524; else re-merge and re-gate).
## Result
