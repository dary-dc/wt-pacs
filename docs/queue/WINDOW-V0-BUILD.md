state: done
started: 
heartbeat: 2026-12-02 08:10 UTC
by: j2nngHjf
outputs: claude/window-v0-build dd17e31d8, draft PR 468 into claude/eval-release; lab/window-v0/ (mut.sh, timing rows);
  ask-model.md §12.13; glossary keep-ahead; lines/client.md; review row WINDOW-V0-BUILD-REVIEW appended
## Resume
Done. Nothing left. Next: WINDOW-V0-BUILD-REVIEW, then WINDOW-V0-TIMED.
## Result
* **Built behind `?window=v0`, off** (*keep-ahead*): the whole series ranked (moving: own group, ahead, behind);
  decode part as today; keep part fetched one group a run up to G x 10 s once the decode part owes nothing, kept coded
  in PR 458's cache on arrival, read (never re-asked) when reached; writes during it; a failed first decode asked once
  (rule 4, provisional); R1 `stats().cached.waitingPeak`, R2 `cache.room()`. Page view and ?fill=0 refuse it by name.
* Departures (§12.13): rule 1 by a frame's own place; a passed decode-part frame still decoded; inexact kept decode
  stays cached; fill mode not removed (the swap's).
* Tests: controller 2, downloader K1-K6, cache 2; 21 mutants, each killed (lab/window-v0/mut.sh). One line untested:
  the downloader's room check (needs 256 MiB in memory).
* Gate --quick green on fbc38d872 (PR 453 merged in; nginx and decoder rebuild skipped).
* Default vs parent, interleaved, 12 rounds (measured): vs 1d341e10f fill 0.98/1.01, first 0.97/1.01 (page/worker);
  vs d15ef333c fill 0.94/1.00, first 0.93/1.04. No slowdown past 30 ms/5 %; no A/A arm run.
* Fixtures/limits: 200 x contract 160x160 16-bit HTJ2K, loopback, headless Chromium SwiftShader, one 4-vCPU
  container, CPU-bound; this series fits its window, so keep-ahead ran only in node; no DBT, link, Firefox or phone.
* Owner (provisional rule 4, gates only the swap): keep a slice fetched ahead before its first decode? Rec. yes.

*For the owner:* the "download ahead without decoding" behaviour now exists as a switch (?window=v0); without it the
viewer is unchanged, and timing shows no difference. With it, on studies too big for memory, the viewer keeps
downloading about ten seconds of the link past what it decodes, stores those slices compressed, and reads them from
storage when you scroll there, never downloading them twice. Tests broken on purpose all caught it. How it behaves on
real DBT studies over slow links is the next row's measurement.
