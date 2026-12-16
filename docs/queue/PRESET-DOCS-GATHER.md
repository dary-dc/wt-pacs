state: done
started: 2026-12-16T03:13Z
heartbeat: 2026-12-16T03:42Z
by: PWGPZPoJ
outputs: claude/preset-docs-gather 42c83f561 (from claude/release-v0 71550b59b), draft PR 543 into claude/release-v0 (not
  merged; PRESET-DOCS-GATHER-REVIEW merges it)
## Resume
Done. Nothing left for this row; PRESET-DOCS-GATHER-REVIEW reads PR 543.
## Result
* 54e2f4f89 merges claude/view-dk-design e09b76fa4 (ask-model.md §13 and §14, lab/view-dk/); 5c87bf9e4 merges
  claude/read-ahead-o1 e0e8107f3 (lab/read-ahead/, the evidence the default stays). Both --no-ff, nothing rewritten.
* Conflicts only in docs/lines/client.md: the release's order (PR 530) kept, each branch's new entries appended to
  §In flight verbatim; their old "Last verified" history left to git. 42c83f561 adds one line saying so.
* One change past conflict resolution, flagged for the review: 6db929a07, lab/read-ahead/README.md names
  lab/modes/run.mjs on claude/modes-one at 71b0fb3df; without it check_links fails on the merged tree (1 unresolved).
* Checked, *measured* on this tree: every ask-model.md section the code cites resolves (§1, §3.1, §4, §12.1, §12.6,
  §12.12, §12.14, §14, §14.2); check_links 0 unresolved; comment budget ok; scripts/gate.sh --brief (WASM client built
  here, wasm-pack 0.15.0, the ingest venv on PATH) passes every step up to the decoders' docker rebuild, which fails:
  no docker daemon in the cloud container; the branch changes nothing under client/decode/. The three absence checks
  after it, run by hand: each OK. The deploy nginx check skipped (no nginx).
* Limits (the fixtures): docs and lab scripts only, nothing timed; the merged documents' own numbers are their reviews'
  (dbts_b1-q8-g8 and the view-dk inputs), not re-derived here. client.md is now 19 002 bytes, over LINE-SIZE-CHECK's
  12 288: that row's gate check will name it.
* For the owner, in plain words: the code in the release already points at the design page that explains its data
  usage presets, but the release's copy of that page stopped two sections short. This row brings in those two
  sections and the measurement that kept the current default, both already reviewed, without rewriting anything; the
  client's line file lists them as still open. Nothing for you to decide here; PR 543 merges after its review.
* Owner decisions: none.
