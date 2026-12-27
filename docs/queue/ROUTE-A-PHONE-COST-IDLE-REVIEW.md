state: done
started: 2026-12-27 18:38 UTC
heartbeat: 2026-12-27 18:42 UTC
by: 2SeaYL3T
outputs: claude/work-ledger fc6f14bbf1 (findings, tools); reviewed claude/route-a-phone-cost-idle 5b33cfccf4, PR 1070: ready to merge

## Resume

2026-12-27 18:41 UTC: 18:55 UTC: by-sample table recomputed with own script (/tmp scratch), every figure reproduces; one minor ("4.3-4.4 s from the launch" is from the first sample; 6.1-6.6 s from t0). Next: scratch merge onto app-docs-gather, gate's doc steps, findings, done.
2026-12-27 18:38 UTC: claimed. Next: the brief.

## Result

Blind review; recomputation only, nothing run on a phone or the lab host. The by-sample table was recomputed from `visits.tar.gz` with this review's own script (`ROUTE-A-PHONE-COST-IDLE-REVIEW/tools/`, output `recomputed.txt`, findings `findings.md`).
* *Measured*: every figure reproduces to the hundredth, for all four arms at both moments. (a) ÷ (c) is 1.05 (0.98–1.09) at the fill's end and 0.93 (0.88–0.99) at the visit's end. In the 13 s between, Chrome adds 0.97 s, nearly all in its browser-side processes. The last sample's sum equals `cpu_ticks` in 28 of 28 visits.
* Robust: at the sample before, −1.2 to +0.8 s around the fill's end, (a) ÷ (c) is 1.07 (0.99–1.11).
* Nothing outside the brief changed. No other page in docs/app, docs/native or docs/client repeats the ratio.
* Scratch merge onto claude/app-docs-gather: no conflict; the line doc is 12 278 of 12 288 bytes; links show the base's same 3 unresolved. The full gate was not run here and CI did not run. No line doc was changed: a review has no branch of its own.
* m1 (minor, no fix row): "4.3–4.4 s from the launch" is counted from the first, empty sample. From the launch it is 6.1–6.6 s. The offset after the fill's end is right.
* No blocker. ready to merge: claude/route-a-phone-cost-idle, 5b33cfccf4 (it carries PR 1069's 602b2245ec).
* Fixtures: one S23, one series, one day, seven rounds, cold visits, samples about 2.2 s apart.
For the owner, in plain words: I checked the corrected numbers myself from the raw recordings and they are right. Up to the moment the pictures are in, route A uses about 5 % more processor than Chrome. Chrome ends higher only because it keeps working on its own afterwards. One small wording slip about when the sample was taken changes nothing.
