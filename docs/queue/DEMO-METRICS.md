state: started
started: 2026-12-02 09:06 UTC
heartbeat: 2026-12-02 09:31 UTC
by: MeAYhEXW
outputs: claude/demo-metrics (from claude/eval-release d15ef333c)
## Resume
Built, unit tests mutated (11 mutants killed), browser check `check.mjs --metrics` passes both views (Chromium 158,
SwiftShader). Found: Chromium 158 has no WebTransport getStats, so bandwidth comes from the downloader's own bytes in;
round trip and loss shown only where getStats exists (Firefox, not run here). Gate green but the decoders' docker
rebuild (no daemon; decoders untouched), absence checks run by hand: ok.
Next: lab/demo-metrics/fill.sh /home/user/parent 50 16 > lab/demo-metrics/rows/fill-1202.tsv (parent d15ef333c at
/home/user/parent; arms A A2 B M), summarise, PR into claude/eval-release, append DEMO-METRICS-REVIEW row.
## Result
