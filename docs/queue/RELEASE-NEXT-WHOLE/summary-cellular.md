90 visits, 1 void; relay p99 late max 2.41 ms

| cell | read | v0 | g13 | next | g13−v0 (worse) | next−v0 (worse) | next−g13 (worse) |
|---|---|---|---|---|---|---|---|
| open | firstMs | 452 | 486 | 638 | -3 (2/5) | +190 (4/5) **loss** | +136 (5/5) **loss** |
| open | fill | 5215 | 5266 | 5324 | +56 (3/5) | +109 (3/5) | +49 (5/5) |
| jump | jumpMs | 626 | 635 | 298 | -46 (2/5) | -309 (2/5) | -338 (2/5) |
| jump | fill | 5689 | 5840 | 5489 | +134 (3/5) | -196 (1/5) | -330 (0/5) |
| scroll | onTime | 44 (1 none) | 44 | 63 | -3 (3/4) | +19 (1/4) | +18 (1/5) |
| scroll | stopMs | 3 (1 none) | 3 | 3 | -0 (2/4) | +1 (3/4) | +0 (5/5) |
| pause | askMs | 245 | 199 | 155 | -45 (2/5) | -90 (0/5) | -45 (0/5) |
| restart | afterRestartMs | 6554 | 4919 | 4423 | -1578 (0/5) | -2129 (0/5) | -496 (0/5) |
| restart | dials | 2 | 2 | 2 | +0 (0/5) | +0 (0/5) | +0 (0/5) |
| refused | afterCloseMs | — (5 none) | — (5 none) | — (5 none) | — | — | — |
| refused | dials | 7 | 7 | 7 | +0 (0/5) | +0 (0/5) | +0 (0/5) |

| cell | arm | not exact | errors shown | bytes sent ÷ needed (median) | dials (median) |
|---|---|---|---|---|---|
| open | v0 | 0 | — | 1.02 | 1 |
| open | g13 | 0 | — | 1.02 | 1 |
| open | next | 0 | — | 1.02 | 1 |
| jump | v0 | 0 | — | 1.09 | 1 |
| jump | g13 | 0 | — | 1.13 | 1 |
| jump | next | 0 | — | 1.09 | 1 |
| scroll | v0 | 0 | — | 1.19 | 1 |
| scroll | g13 | 0 | — | 1.18 | 1 |
| scroll | next | 0 | — | 1.02 | 1 |
| pause | v0 | 0 | — | 1.02 | 1 |
| pause | g13 | 0 | — | 1.02 | 1 |
| pause | next | 0 | — | 1.02 | 1 |
| restart | v0 | 0 | — | 1.12 | 2 |
| restart | g13 | 0 | — | 1.08 | 2 |
| restart | next | 0 | — | 1.03 | 2 |
| refused | v0 | 0 | connect: the downloader failed to start: Opening handshake failed. | 1.02 | 7 |
| refused | g13 | 0 | connect: the downloader failed to start: Opening handshake failed. | 1.02 | 7 |
| refused | next | 0 | connect: the downloader failed to start: Opening handshake failed. | 1.02 | 7 |
