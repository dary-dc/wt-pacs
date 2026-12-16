# Read-ahead against window and on demand (READ-AHEAD-O1)

`run.mjs` times the presets read-ahead (V, and again as the A/A arm AA), window (P) and on demand (F) on one tree,
interleaved, through the relay of `lab/window-v0/jump.mjs`. Every arm's clock starts at frame 0 shown, so on demand's
jumps are timed like the others' (`docs/client/evidence/ask-model.md` §13.6, O1). Since 2026-12-16 the presets are
named wider (was read-ahead) and nearby (was window), and `run.mjs` asks for them so; the rows here keep the old names.

Cells: J1 the far jump during the download, RT reading frame by frame (`lab/modes/run.mjs`'s on `claude/modes-one` at `71b0fb3df`),
S the scroll, X the lossless press. The tree's server carries `lab/ranked-deep-cause/log.patch`, so each row holds what
the lossy server wrote in that visit (`server.written`, an ask as `a<index>`).

The rule, the rows and the verdict: `claude/work-ledger:docs/queue/READ-AHEAD-O1.md`.
