### counted

| arm | plain F, median s | switch: carried · recovered · failed · void | A, median (range) s | G at switch, median s | wire at switch | bytes | does as well |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HE2 | 14.86 | 0 · 10 · 0 · 0 | 0.66 (0.33–1.15) | 2.04 | tcp:2 4, tcp:3 6 | exact | no |
| HE3 | 15.48 | 5 · 5 · 0 · 0 | 0.38 (-0.29–0.78) | 2.01 | moved 5, redialled 5 | exact | yes |
| HE3-off | 15.32 | 0 · 10 · 0 · 0 | 0.38 (-0.12–14.65) | 1.71 | redialled 10 | exact | — |
| NQM | 14.60 | 10 · 0 · 0 · 0 | -0.04 (-0.14–1.36) | 1.01 | moved 10 | exact | — |
| NQR | 14.48 | 0 · 10 · 0 · 0 | 23.85 (23.63–24.05) | 24.50 | redialled 10 | exact | — |
| OK2 | 15.03 | 0 · 10 · 0 · 0 | 0.72 (-0.21–1.18) | 2.10 | tcp:2 10 | exact | no |
| OKWS | 14.79 | 0 · 10 · 0 · 0 | 0.89 (0.39–1.39) | 2.14 | tcp:2 10 | exact | no |

Ours, the better median A: -0.041 s; bar 0.5 s. Check 3, HE3 moved: 5 of 10. Outcome: L-HE3.

### mutant

| arm | plain F, median s | switch: carried · recovered · failed · void | A, median (range) s | G at switch, median s | wire at switch | bytes | does as well |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HE3 | — | 0 · 3 · 0 · 0 | — | 1.71 | redialled 3 | exact | no |

Ours, the better median A: None s; bar 0.5 s. Check 3, HE3 moved: 0 of 3. Outcome: O.

### mutant-control

| arm | plain F, median s | switch: carried · recovered · failed · void | A, median (range) s | G at switch, median s | wire at switch | bytes | does as well |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HE3 | — | 3 · 0 · 0 · 0 | — | 2.00 | moved 3 | exact | no |

Ours, the better median A: None s; bar 0.5 s. Check 3, HE3 moved: 3 of 3. Outcome: O.

