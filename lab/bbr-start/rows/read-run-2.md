
### 1000-40-q10

| arm | visits | void | late (F0 ≥ 350 ms) | F0 median (range) | plain F median (range) | J median | sent ÷ needed, median (range) | shaper drops, median (queue) | quinn lost packets, median | ProbeRtt | held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| REL | 20 | 0 | 8 of 10 | 499 (207–550) | 855 (536–901) | 114 | 1.302× (1.171–1.634) | 278 (278) | 5586.0 | 20 | 0 |
| FIX | 20 | 0 | 0 of 10 | 277 (272–295) | 626 (596–697) | 115 | 1.424× (1.201–1.678) | 334 (334) | 7398.5 | 0 | 0 |
| REL-B | 20 | 0 | 5 of 10 | 342 (181–685) | 771 (549–1042) | 112 | 1.139× (1.072–1.425) | 132 (132) | 2742.0 | 20 | 0 |
| FIX-B | 20 | 0 | 0 of 10 | 276 (271–287) | 635 (597–715) | 115 | 1.165× (1.085–1.437) | 142 (142) | 2775.0 | 0 | 0 |

§4: FIX against REL

| test | reading | pass |
| --- | --- | --- |
| first image: first − second median F0, 95 % interval wholly below 0 | -222 ms (-254 to -71) | pass |
| fill: the first's median F no more than 10 % above the second's | 626 against 855 ms | pass |
| bytes: the first's median sent ÷ needed no more than 0.02 above the second's | 1.424× against 1.302× | **fail** |
| drops: the first's median shaper drops within 25 % or 10 packets of the second's | 334 against 278 | pass |
| no visit of the first held | 0 of 20 | pass |
| no ProbeRtt in any visit of the first | 0 of 20 | pass |

A: FIX-B against REL-B

| test | reading | pass |
| --- | --- | --- |
| first image: first − second median F0, 95 % interval wholly below 0 | -66 ms (-256 to +60) | **fail** |
| fill: the first's median F no more than 10 % above the second's | 635 against 771 ms | pass |
| bytes: the first's median sent ÷ needed no more than 0.02 above the second's | 1.165× against 1.139× | **fail** |
| drops: the first's median shaper drops within 25 % or 10 packets of the second's | 142 against 132 | pass |
| no visit of the first held | 0 of 20 | reported: pass |
| no ProbeRtt in any visit of the first | 0 of 20 | pass |

B: FIX-B against REL

| test | reading | pass |
| --- | --- | --- |
| first image: first − second median F0, 95 % interval wholly below 0 | -223 ms (-255 to -72) | pass |
| fill: the first's median F no more than 10 % above the second's | 635 against 855 ms | pass |
| bytes: the first's median sent ÷ needed no more than 0.02 above the second's | 1.165× against 1.302× | pass |
| drops: the first's median shaper drops within 25 % or 10 packets of the second's | 142 against 278 | pass |
| no visit of the first held | 0 of 20 | reported: pass |
| no ProbeRtt in any visit of the first | 0 of 20 | pass |

reported: REL-B against REL

| test | reading | pass |
| --- | --- | --- |
| first image: first − second median F0, 95 % interval wholly below 0 | -157 ms (-303 to +79) | **fail** |
| fill: the first's median F no more than 10 % above the second's | 771 against 855 ms | pass |
| bytes: the first's median sent ÷ needed no more than 0.02 above the second's | 1.139× against 1.302× | pass |
| drops: the first's median shaper drops within 25 % or 10 packets of the second's | 132 against 278 | pass |
| no visit of the first held | 0 of 20 | reported: pass |
| no ProbeRtt in any visit of the first | 20 of 20 | **fail** |

### 300-40-l1

| arm | visits | void | late (F0 ≥ 350 ms) | F0 median (range) | plain F median (range) | J median | sent ÷ needed, median (range) | shaper drops, median (queue) | quinn lost packets, median | ProbeRtt | held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| REL | 20 | 0 | 8 of 10 | 482 (263–524) | 1390 (1180–1449) | 345 | 1.398× (1.145–1.681) | 274 (255) | 5730.5 | 20 | 0 |
| FIX | 20 | 0 | 0 of 10 | 276 (269–320) | 1211 (1171–1359) | 340 | 1.424× (1.213–1.784) | 356 (334) | 7348.0 | 0 | 0 |
| REL-B | 20 | 0 | 7 of 10 | 580 (210–765) | 1584 (1133–3699) | 302 | 1.181× (1.025–1.405) | 90 (62) | 1450.0 | 20 | 11 |
| FIX-B | 20 | 0 | 3 of 10 | 326 (271–592) | 1633 (1180–3704) | 250 | 1.122× (1.029–1.400) | 51 (26) | 787.0 | 1 | 7 |

§4: FIX against REL

| test | reading | pass |
| --- | --- | --- |
| first image: first − second median F0, 95 % interval wholly below 0 | -206 ms (-232 to -98) | pass |
| fill: the first's median F no more than 10 % above the second's | 1211 against 1390 ms | pass |
| bytes: the first's median sent ÷ needed no more than 0.02 above the second's | 1.424× against 1.398× | **fail** |
| drops: the first's median shaper drops within 25 % or 10 packets of the second's | 356 against 274 | **fail** |
| no visit of the first held | 0 of 20 | pass |
| no ProbeRtt in any visit of the first | 0 of 20 | pass |

A: FIX-B against REL-B

| test | reading | pass |
| --- | --- | --- |
| first image: first − second median F0, 95 % interval wholly below 0 | -254 ms (-311 to +28) | **fail** |
| fill: the first's median F no more than 10 % above the second's | 1633 against 1584 ms | pass |
| bytes: the first's median sent ÷ needed no more than 0.02 above the second's | 1.122× against 1.181× | pass |
| drops: the first's median shaper drops within 25 % or 10 packets of the second's | 51 against 90 | pass |
| no visit of the first held | 7 of 20 | reported: **fail** |
| no ProbeRtt in any visit of the first | 1 of 20 | **fail** |

B: FIX-B against REL

| test | reading | pass |
| --- | --- | --- |
| first image: first − second median F0, 95 % interval wholly below 0 | -156 ms (-196 to -26) | pass |
| fill: the first's median F no more than 10 % above the second's | 1633 against 1390 ms | **fail** |
| bytes: the first's median sent ÷ needed no more than 0.02 above the second's | 1.122× against 1.398× | pass |
| drops: the first's median shaper drops within 25 % or 10 packets of the second's | 51 against 274 | pass |
| no visit of the first held | 7 of 20 | reported: **fail** |
| no ProbeRtt in any visit of the first | 1 of 20 | **fail** |

reported: REL-B against REL

| test | reading | pass |
| --- | --- | --- |
| first image: first − second median F0, 95 % interval wholly below 0 | +98 ms (-167 to +155) | **fail** |
| fill: the first's median F no more than 10 % above the second's | 1584 against 1390 ms | **fail** |
| bytes: the first's median sent ÷ needed no more than 0.02 above the second's | 1.181× against 1.398× | pass |
| drops: the first's median shaper drops within 25 % or 10 packets of the second's | 90 against 274 | pass |
| no visit of the first held | 11 of 20 | reported: **fail** |
| no ProbeRtt in any visit of the first | 20 of 20 | **fail** |
