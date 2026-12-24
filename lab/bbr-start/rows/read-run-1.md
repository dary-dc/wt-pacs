
### 1000-40-q10

| arm | visits | void | late (F0 ≥ 350 ms) | F0 median (range) | plain F median (range) | J median | sent ÷ needed, median (range) | shaper drops, median (queue) | quinn lost packets, median | ProbeRtt | held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| REL | 20 | 0 | 7 of 10 | 468 (191–534) | 816 (520–933) | 111 | 1.275× (1.140–1.567) | 285 (285) | 5599.5 | 20 | 0 |
| FIX | 20 | 0 | 1 of 10 | 271 (266–452) | 636 (605–838) | 114 | 1.387× (1.220–1.734) | 327 (327) | 6943.5 | 0 | 0 |

| test | reading | pass |
| --- | --- | --- |
| first image: FIX − REL median F0, 95 % interval wholly below 0 | -197 ms (-239 to +48) | **fail** |
| fill: FIX's median F no more than 10 % above REL's | 636 against 816 ms | pass |
| bytes: FIX's median sent ÷ needed no more than 0.02 above REL's | 1.387× against 1.275× | **fail** |
| drops: FIX's median shaper drops within 25 % or 10 packets of REL's | 327 against 285 | pass |
| no FIX visit held | 0 of 20 | pass |
| no ProbeRtt in any FIX visit | 0 of 20 | pass |

### 300-40-l1

| arm | visits | void | late (F0 ≥ 350 ms) | F0 median (range) | plain F median (range) | J median | sent ÷ needed, median (range) | shaper drops, median (queue) | quinn lost packets, median | ProbeRtt | held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| REL | 20 | 0 | 9 of 10 | 517 (321–682) | 1479 (1217–1617) | 362 | 1.369× (1.084–1.742) | 304 (280) | 6086.0 | 20 | 0 |
| FIX | 20 | 0 | 0 of 10 | 291 (270–320) | 1184 (1164–1210) | 306 | 1.398× (1.246–1.699) | 346 (328) | 7011.5 | 0 | 0 |

| test | reading | pass |
| --- | --- | --- |
| first image: FIX − REL median F0, 95 % interval wholly below 0 | -226 ms (-265 to -188) | pass |
| fill: FIX's median F no more than 10 % above REL's | 1184 against 1479 ms | pass |
| bytes: FIX's median sent ÷ needed no more than 0.02 above REL's | 1.398× against 1.369× | **fail** |
| drops: FIX's median shaper drops within 25 % or 10 packets of REL's | 346 against 304 | pass |
| no FIX visit held | 0 of 20 | pass |
| no ProbeRtt in any FIX visit | 0 of 20 | pass |
