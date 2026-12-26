state: done
started: 2026-12-26 05:44 UTC
heartbeat: 2026-12-26 05:51 UTC
by: F7aKxNKS
outputs: claude/ring-fewer-notices, 496798dc1, PR 940

## Resume

2026-12-26 05:49 UTC: c0bc22468: page, ring-fewer-notices, design corrected; rows recomputed. Next: m1 workflow default bbr, lines/native.md, gate, PR comment
2026-12-26 05:47 UTC: b5637b92b: losses.py sums + reads timed by the next stamp, android.sh stamps after cat, tests+3 mutants. Next: regenerate committed losses rows (scratchpad recompute.sh), correct page tables, m1 workflow
2026-12-26 05:45 UTC: claimed; on claude/ring-fewer-notices from cd1853763: next losses.py sums + read stamped after cat (android.sh, parser), tests+mutants, regenerate committed losses rows, correct page tables in place
2026-12-26 05:44 UTC: claimed. Next: the brief.

## Result

Done on `claude/ring-fewer-notices` at 496798dc1 (PR 940, draft, into `claude/app-docs-gather`); no run counted.
B1: `losses.py` quotes bytes sent for each byte needed as the asks' sums (b5637b92b; test: a stepped ask sent twice gives 1.33 where the median says 1.00; median mutant caught). Every committed run's losses rows recomputed from its `visits.tar.gz`/`path.jsonl.gz`; every table of `asked-frame-steps.md` corrected in place with the median's figure kept; S2 now refuted by the sums (Rust-client arms 1.16–1.21 decode off); Verdict 1.51→1.20× (1.47→1.17× on the second runner); plain words 13–21 % extra instead of 35–51 %; `ring-fewer-notices.md` §Rerun 2 (1.35–1.46 against 1.04–1.05), `docs/native/design.md`'s line (1.13–1.21×), `docs/lines/native.md`.
B2: each device read is timed by a stamp written after it (`android.sh` stamps after the `cat`; the parser times each read by the next stamp, which for the committed files is also after the read). Test: a read straddling a post is the later ask's (old parser and a 30 ms-early stamp both caught). Carrier vs device counts now agree in all 2 520 carrier asks (were 21 of 120 in setup run 1, 36–58 in the counted runs); per-arm drop sums move by at most 53 (drops at a visit's edges missed before); no verdict moves.
m1: the workflow runs the server's default `bbr`, the bound only for a commit marked `[bbr-bound]` (8ea56f9d3, pushed [skip ci]).
Measured: none. Derived: all corrected figures, from committed rows of one Android emulator (WebView 162, `rmem_max` 256 KiB, two runners, loopback): no phone, no Wi-Fi.
Not run here: `scripts/gate.sh` stops at a missing prerequisite (`client/transport/wasm/pkg/transport_wasm_bg.wasm`), as for the review; `losses_test.py` 4 passed, comment budget ok; CI did not run on the PR. The merge onto `claude/app-docs-gather` is clean, line docs within 12 288 bytes.
A side effect: my first push (lab code) started a full ring-fewer-notices run (51904941649); I cancelled it, unread, as the brief asks no run.
Left for the coordinator: the RUST-CLIENT-DRAIN brief quotes the old median figures.
In plain words: the "extra sent" numbers were figures for a typical ask and hid the asks that were sent twice; in total the server's slower-on-loss mode still sends about 13–21 % extra, not 4–9 %, so one prediction failed, though the mode still cuts the waits by two thirds. The phone-wide count of dropped packets was read a moment late; it is now timed correctly, matches the app's own count in every ask, and changes no conclusion.
