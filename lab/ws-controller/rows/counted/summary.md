### b1-40 · runs 1, 2

120 visits; busiest core over a visit: median 0.13, max 0.20

| pair | F | G | B | J | JF |
| --- | --- | --- | --- | --- | --- |
| WS-host-cubic' : WS-host-cubic | 0.999 / 1.000 tie | 0.998 / 1.013 tie | 1.000 / 1.000 tie | 0.993 / 0.999 tie | 1.002 / 1.001 tie |
| WS-asked-cubic : WS-host-cubic | 2.822 / 2.787 worse | 5.151 / 3.847 worse | 0.597 / 0.998 better | 3.198 / 2.809 worse | 2.818 / 2.934 worse |

| arm | F s | G s | J s | B | server CPU ms | sockets | VOID | TIMEOUT | visits re-dialled | re-dials | the close before each | quiet before a live close, s | F s, re-dialled · not |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WS-host-cubic | 14.84 | 1.14 | 1.78 | 1.05 | 160 | bbr | 0 | 0 | 1 of 40 | 1 | silence 1 | 3.0–3.0 | — · 14.84 |
| WS-host-cubic' | 14.85 | 1.14 | 1.79 | 1.05 | 160 | bbr | 0 | 0 | 1 of 40 | 1 | silence 1 | 3.0–3.0 | — · 14.85 |
| WS-asked-cubic | 41.61 | 4.52 | 5.29 | 1.05 | 170 | cubic | 0 | 0 | 18 of 40 | 19 | silence 19 | 3.0–6.0 | 44.33 · 38.23 |

### r1-40 · runs 1, 2

120 visits; busiest core over a visit: median 0.08, max 0.18

| pair | F | G | B | J | JF |
| --- | --- | --- | --- | --- | --- |
| WS-host-cubic' : WS-host-cubic | 0.998 / 1.002 tie | 1.004 / 0.982 not conclusive | 1.000 / 1.000 tie | 0.994 / 0.996 tie | 0.999 / 0.999 tie |
| WS-asked-cubic : WS-host-cubic | 6.365 / 6.272 worse | 6.788 / 6.854 worse | 1.000 / 1.001 tie | 6.888 / 6.979 worse | 6.145 / 6.350 worse |

| arm | F s | G s | J s | B | server CPU ms | sockets | VOID | TIMEOUT | visits re-dialled | re-dials | the close before each | quiet before a live close, s | F s, re-dialled · not |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WS-host-cubic | 14.83 | 1.14 | 1.77 | 1.05 | 135 | bbr | 0 | 0 | 0 of 40 | 0 | — | — | — · 14.83 |
| WS-host-cubic' | 14.82 | 1.14 | 1.77 | 1.05 | 140 | bbr | 0 | 0 | 0 of 40 | 0 | — | — | — · 14.82 |
| WS-asked-cubic | 93.96 | 7.77 | 12.07 | 1.05 | 180 | cubic | 0 | 0 | 0 of 40 | 0 | — | — | — · 93.96 |

