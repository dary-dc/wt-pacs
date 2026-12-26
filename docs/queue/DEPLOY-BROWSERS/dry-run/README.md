The reader's dry run before CI, not counted: one 4-core cloud container, headless Chromium 159 (SwiftShader) over
DevTools, each commit's own tree served on loopback by `lab/deploy-browsers/serve.sh`, the drop by iptables on `lo`.
`local.jsonl`: rounds 0–2 on the candidate's tree (round 0's page check judged by a key the result does not have, round
1 on a reused profile before the reader wiped the origin; round 2 every step passes), then one on `f893d7743` (every
step passes but the carrier check, which its page does not report). `mutants.jsonl`: the ask's yes made a no (the
report step fails, nothing else); the network never restored (the network, report and WebSocket steps fail). The first
"never restored" row passed its WebSocket step from the origin's frame store: the reader now wipes that origin first.
