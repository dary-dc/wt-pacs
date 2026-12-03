state: done
started: 2026-12-02 14:46 UTC
heartbeat: 2026-12-02 15:26 UTC
by: PkNrW3ii
outputs: PR 468 merged into claude/eval-release 5d0d454cc (--no-ff; line doc ff64bb760 on claude/window-v0-build);
  findings in PR 468 body, section Re-review
## Resume
Done. Next: WINDOW-V0-SWAP (its needs are met: WINDOW-V0-TIMED done, the build's review done, no blocker).
## Result
* **No blocker; PR 468 merged** `--no-ff` into `claude/eval-release` (`5d0d454cc`), keep-ahead behind `?window=v0`,
  off by default.
* **B1 closed** (measured, node): the review's probe re-run from a scratch copy, 30 runs, OPFS refused, 20 MiB frames
  and a 40 MiB one with 36 MiB of room: frame 21 asked once, nothing after it; with the fix's two lines removed, 20 times.
* N1 and N3 fixed with mutated tests; N2, N4, N5 stated in `ask-model.md` §12.13. `mut.sh` 27 of 27 killed (measured).
* Default path read again: every new line is reached only under `cfg.keepAhead` or after a `drop`, which only
  `uncached` calls; the build review's timing tie stands (no re-run).
* Gate `--quick` **OK in 525 s** on the merged tree. One earlier run failed once in the browser rig's worker-exit check
  (793/793 checks passed); an interleaved split, 12 runs each, tip against PR: 0 failures on both. Read as a flake.
* Nits only: `stats().cached.ahead` counts the one frame that stopped the keep part; a non-quota disk failure keeps
  the keep part fetching frames once each that are then lost (bounded).
* Fixtures and limits: node stand-ins; no browser run of keep-ahead past its window, no DBT, link, phone or Firefox;
  one 4-vCPU cloud container.

*For the owner:* the bug where "download ahead" re-downloaded one slice forever is fixed: I reproduced it (20 downloads
in 30 rounds before, 1 after). With the switch off nothing changed. The switch is now in the release, off; whether it
becomes the release's default is WINDOW-V0-SWAP's call by the pre-written timing rule.
