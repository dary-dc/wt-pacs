state: started
started: 2026-12-02 07:06 UTC
heartbeat: 2026-12-02 07:39 UTC
by: TrsL6N8Q
outputs: —
## Resume
Merge commit f4357887 made locally in /home/user/rev (claude/eval-release + PR 453, docs/lines/client.md resolved),
not pushed. Mutants M1-M8 run: all killed but M6 (the predecessor-in-hand clause; survives unit tests and both ts
rigs). Probe: a jump while a group decodes (40 ms per frame) re-sends its keyframe's acked frames 16, 17 on the
merged tree and on the parent alike (pre-existing); a remedy (a wanted frame itself held counts as taken on) closes
it, all tests and rigs green. Running: scripts/gate.sh --quick on the merged tree. Next: push the merge, the findings
in PR 453's body, a follow-up row WINDOW-REFETCH-DECODING (+ -REVIEW), docs/lines/client.md.
