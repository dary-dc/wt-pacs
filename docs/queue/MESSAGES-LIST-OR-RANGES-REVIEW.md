state: done
started: 2026-12-24 22:37 UTC
heartbeat: 2026-12-24 22:41 UTC
by: Hv1fthG3
outputs: docs/queue/MESSAGES-LIST-OR-RANGES-REVIEW/findings.md on claude/work-ledger f4b937107; PR 826 reviewed at b0c3e5535, not merged

## Resume

2026-12-24 22:40 UTC: 22:55 read §7 at b0c3e5535; forms.mjs tables and --check reproduce; 7.2/7.4 arithmetic, quinn quote, rows recomputed; minors only so far (A+ 8 visits not 16, R bytes > I). next: gate --quick on PR 826 merged tree, findings.md, done
2026-12-24 22:37 UTC: claimed. Next: the brief.

## Result

Blind review of `docs/design/protocol-metrics.md` §7 and `lab/want-message/forms.mjs` at `claude/messages-by-metrics` `b0c3e5535` (PR 826). No blocker; not merged.
Rerun: every cell of §7.1's and §7.3's tables is the script's output; `--check` gives 27, and the rows hold the measured 27 and 20. §7.2's 0.8 %, 4.9 %, 0.6 % and 10.8 MB recomputed (derived), with their rates and the loaded RTT p50 825 ms taken from link-conditions.md. §7.4's fours recomputed from the rows (measured): 16 visits, 58 slow steps of 1.5–3.4 s followed by three steps, the longest of those three a median 314 ms. The quinn-proto 0.11.19 quote is verbatim. The code claims are as read. Two mutants change no number, which is expected: the merge's direction cannot matter on these inputs, and the check counts window changes, as the page says. Nothing outside the brief changed. Every line doc is within its size on the merged tree.
Minors, no fix row: m1, A+ has 8 visits, not 16, and its steps run 0.34–1.32 s; m2, "never longer" holds for entries but not bytes, since a two-frame range costs 2 B more; m3, "one for each group" fails in the cell groups 8, window 15, s 20; m4, §7.4 does not name the stand-in rig's limits; n1, a lead for PACE-IN-FOURS. All in `docs/queue/MESSAGES-LIST-OR-RANGES-REVIEW/findings.md`.
Fixtures: theory over `wantOrder`, plus the trial's rows (`dbts_b1`'s sizes as padded codestreams, netem r40/r150, headless Chromium). Not run here: the gate stops at its prerequisites, because the WASM package is not built in this container. There is no CI run on `b0c3e5535`.
In plain words: the page's counts, sums and quotes check out. Its conclusion stands: one message form, ranges, plus the page's rule "screen frames exact, then two ranges" under a keep part. The four slips are wording or a miscount and change no conclusion.
