90 visits, 9 void; relay p99 late max 4.59 ms

| cell | read | v0 | g13 | next | g13−v0 (worse) | next−v0 (worse) | next−g13 (worse) |
|---|---|---|---|---|---|---|---|
| open | firstMs | 250 | 354 (1 none) | 312 (1 none) | +106 (3/4) | +40 (3/4) | -61 (1/4) |
| open | fill | 2410 | 2566 (1 none) | 2456 (1 none) | +159 (3/4) | +39 (3/4) | -114 (0/4) |
| jump | jumpMs | 123 (2 none) | 129 | 170 | +28 (3/3) | +68 (3/3) | +35 (5/5) |
| jump | fill | 2510 (2 none) | 2504 | 2602 | +46 (2/3) | +41 (2/3) | +98 (3/5) |
| scroll | onTime | 63 (1 none) | 63 | 63 (1 none) | +0 (0/4) | +0 (0/4) | +0 (0/4) |
| scroll | stopMs | 3 (1 none) | 3 | 3 (1 none) | -0 (2/4) | +0 (3/4) | +0 (4/4) |
| pause | askMs | 75 | 73 (1 none) | 70 | -12 (1/4) | -9 (2/5) | -4 (1/4) |
| restart | afterRestartMs | 3367 (1 none) | 2259 | 1822 | -1263 (0/4) | -1781 (0/4) | -423 (1/5) |
| restart | dials | 2 (1 none) | 2 | 2 | +0 (0/4) | +0 (0/4) | +0 (0/5) |
| refused | afterCloseMs | — (5 none) | — (5 none) | — (5 none) | — | — | — |
| refused | dials | 7 | 7 (1 none) | 7 | +0 (0/4) | +0 (0/5) | +0 (0/4) |

| cell | arm | not exact | errors shown | bytes sent ÷ needed (median) | dials (median) |
|---|---|---|---|---|---|
| open | v0 | 0 | — | 1.02 | 1 |
| open | g13 | 0 | — | 1.02 | 1 |
| open | next | 0 | — | 1.02 | 1 |
| jump | v0 | 0 | — | 1.08 | 1 |
| jump | g13 | 0 | — | 1.07 | 1 |
| jump | next | 0 | — | 1.11 | 1 |
| scroll | v0 | 0 | — | 1.02 | 1 |
| scroll | g13 | 0 | — | 1.02 | 1 |
| scroll | next | 0 | — | 1.02 | 1 |
| pause | v0 | 0 | — | 1.02 | 1 |
| pause | g13 | 0 | — | 1.02 | 1 |
| pause | next | 0 | — | 1.02 | 1 |
| restart | v0 | 0 | — | 1.03 | 2 |
| restart | g13 | 0 | — | 1.03 | 2 |
| restart | next | 0 | — | 1.03 | 2 |
| refused | v0 | 0 | connect: the downloader failed to start: Opening handshake failed. | 1.02 | 7 |
| refused | g13 | 0 | connect: the downloader failed to start: Opening handshake failed. | 1.02 | 7 |
| refused | next | 0 | connect: the downloader failed to start: Opening handshake failed. | 1.02 | 7 |
