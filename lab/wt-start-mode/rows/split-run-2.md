| arm | visits | slow (F0 >= 350 ms) | F0 median fast | F0 median slow |
| --- | --- | --- | --- | --- |
| WT | 20 | 16 | 196.9 | 499.6 |
| WTu | 20 | 11 | 195.7 | 514.9 |

traced visits 20: fast 4, slow 16

| step, ms from the client's creation | fast median | slow median | slow − fast |
| --- | --- | --- | --- |
| first packet in | None | None | None |
| server's connection | 43.2 | 43.0 | -0.2 |
| ready | None | None | None |
| ask sent | None | None | None |
| first media in | None | None | None |
| frame 0 (F0, from the dial) | 196.9 | 499.6 | 302.7 |

| theory | fast with its mark | slow with its mark | shown (§3) |
| --- | --- | --- | --- |
| (a) | 0 of 4 | 0 of 16 | no |
| (b) | 0 of 4 | 1 of 16 | no |
| (c) | 0 of 4 | 0 of 16 | no |
| (d) | 0 of 4 | 0 of 16 | no |
| (e) | 0 of 4 | 15 of 16 | yes |

| round | arm | kind | mode | F0 | first in | server conn | first ack sample | ready | ask | first media | resent | largest sample to F0 | small window ms | client socket drops |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | WT | plain | slow | 846 | None | 571.986 | 138.492 | None | None | None | 0 | 138.657 | 0.26 | 0 |
| 0 | WT | jump | slow | 471 | None | 45.467 | 40.711 | None | None | None | 0 | 50.148 | 333.687 | 0 |
| 1 | WT | jump | slow | 511 | None | 46.434 | 40.769 | None | None | None | 0 | 50.272 | 377.862 | 0 |
| 1 | WT | plain | slow | 524 | None | 43.831 | 40.576 | None | None | None | 0 | 46.217 | 390.453 | 0 |
| 2 | WT | plain | fast | 195 | None | 43.422 | 40.733 | None | None | None | 0 | 40.84 | 4.138 | 0 |
| 2 | WT | jump | fast | 190 | None | 42.102 | 41.6 | None | None | None | 0 | 41.6 | 3.017 | 0 |
| 3 | WT | jump | fast | 212 | None | 54.895 | 40.617 | None | None | None | 0 | 40.91 | 3.621 | 0 |
| 3 | WT | plain | fast | 199 | None | 42.92 | 40.598 | None | None | None | 0 | 41.389 | 4.168 | 0 |
| 4 | WT | plain | slow | 553 | None | 47.878 | 40.556 | None | None | None | 0 | 49.153 | 422.927 | 0 |
| 4 | WT | jump | slow | 487 | None | 43.172 | 40.573 | None | None | None | 0 | 40.784 | 357.085 | 0 |
| 5 | WT | jump | slow | 500 | None | 41 | 40.564 | None | None | None | 0 | 49.171 | 364.517 | 0 |
| 5 | WT | plain | slow | 499 | None | 45.926 | 40.551 | None | None | None | 0 | 50.271 | 360.307 | 0 |
| 6 | WT | plain | slow | 493 | None | 39.815 | 40.546 | None | None | None | 0 | 49.164 | 372.166 | 0 |
| 6 | WT | jump | slow | 523 | None | 42.524 | 40.576 | None | None | None | 0 | 49.165 | 394.145 | 0 |
| 7 | WT | jump | slow | 497 | None | 42.258 | 40.735 | None | None | None | 0 | 51.156 | 372.596 | 0 |
| 7 | WT | plain | slow | 499 | None | 41.48 | 40.76 | None | None | None | 0 | 50.249 | 376.046 | 0 |
| 8 | WT | plain | slow | 534 | None | 41.741 | 40.714 | None | None | None | 0 | 49.168 | 399.607 | 0 |
| 8 | WT | jump | slow | 521 | None | 41.782 | 40.548 | None | None | None | 0 | 49.15 | 384.841 | 0 |
| 9 | WT | jump | slow | 488 | None | 45.832 | 40.679 | None | None | None | 0 | 40.876 | 354.273 | 0 |
| 9 | WT | plain | slow | 484 | None | 42.737 | 40.577 | None | None | None | 0 | 50.227 | 356.235 | 0 |
