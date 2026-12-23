| arm | visits | slow (F0 >= 350 ms) | F0 median fast | F0 median slow |
| --- | --- | --- | --- | --- |
| WT | 20 | 19 | 218.0 | 490.6 |
| WTf | 20 | 0 | 268.9 | None |
| WTs | 20 | 0 | 268.7 | None |

| arm | traced | ProbeRtt before F0 | ProbeBw before F0 | mode at F0 | plain F median | held | lost bytes: visits, median |
| --- | --- | --- | --- | --- | --- | --- | --- |
| WT | 20 | 20 | 19 | ProbeBw 19, ProbeRtt 1 | 820.4 | 0 | 1, 5808 |
| WTf | 20 | 0 | 0 | Startup 20 | 574.3 | 0 | 1, 31944 |
| WTs | 20 | 0 | 0 | Startup 20 | 574.8 | 6 | 2, 19602.0 |

| arm | F0 median − WT's, ms | 95 % interval |
| --- | --- | --- |
| WTf | -217.5 | -231.7 to -189.2 |
| WTs | -217.7 | -232.3 to -189.4 |

traced visits 60: fast 41, slow 19

| step, ms from the client's creation | fast median | slow median | slow − fast |
| --- | --- | --- | --- |
| first packet in | None | None | None |
| server's connection | 40.9 | 40.5 | -0.4 |
| ready | None | None | None |
| ask sent | None | None | None |
| first media in | None | None | None |
| frame 0 (F0, from the dial) | 268.8 | 490.6 | 221.8 |

| theory | fast with its mark | slow with its mark | shown (§3) |
| --- | --- | --- | --- |
| (a) | 0 of 41 | 0 of 19 | no |
| (b) | 0 of 41 | 0 of 19 | no |
| (c) | 0 of 41 | 0 of 19 | no |
| (d) | 0 of 41 | 0 of 19 | no |
| (e) | 0 of 41 | 19 of 19 | yes |

| round | arm | kind | mode | F0 | first in | server conn | first ack sample | ready | ask | first media | resent | largest sample to F0 | small window ms | client socket drops |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | WTs | plain | fast | 316 | None | 89.71 | 42.181 | None | None | None | 0 | 42.377 | 100.266 | 0 |
| 0 | WTs | jump | fast | 282 | None | 50.551 | 40.454 | None | None | None | 0 | 41.29 | 101.76 | 0 |
| 0 | WT | plain | slow | 447 | None | 42.114 | 40.591 | None | None | None | 0 | 41.171 | 321.278 | 0 |
| 0 | WT | jump | fast | 218 | None | 42.931 | 40.764 | None | None | None | 0 | 40.903 | 9.149 | 0 |
| 0 | WTf | plain | fast | 271 | None | 41.154 | 40.635 | None | None | None | 0 | 40.635 | 103.188 | 0 |
| 0 | WTf | jump | fast | 272 | None | 48.736 | 40.5 | None | None | None | 0 | 41.196 | 100.101 | 0 |
| 1 | WTs | jump | fast | 269 | None | 43.427 | 40.796 | None | None | None | 0 | 40.796 | 101.445 | 0 |
| 1 | WTs | plain | fast | 269 | None | 43.728 | 40.671 | None | None | None | 0 | 41.111 | 97.285 | 0 |
| 1 | WT | jump | slow | 531 | None | 55.115 | 40.739 | None | None | None | 0 | 50.689 | 389.5 | 0 |
| 1 | WT | plain | slow | 505 | None | 42.637 | 40.58 | None | None | None | 0 | 50.166 | 370.461 | 0 |
| 1 | WTf | jump | fast | 269 | None | 40.213 | 41.744 | None | None | None | 0 | 41.744 | 100.718 | 0 |
| 1 | WTf | plain | fast | 269 | None | 40.925 | 40.487 | None | None | None | 0 | 41.45 | 99.68 | 0 |
| 2 | WTf | plain | fast | 268 | None | 41.438 | 40.683 | None | None | None | 0 | 40.914 | 96.478 | 0 |
| 2 | WTf | jump | fast | 273 | None | 46.206 | 40.488 | None | None | None | 0 | 41.283 | 98.964 | 0 |
| 2 | WT | plain | slow | 497 | None | 39.756 | 40.968 | None | None | None | 0 | 51.258 | 354.821 | 0 |
| 2 | WT | jump | slow | 431 | None | 40.739 | 40.499 | None | None | None | 0 | 42.594 | 304.762 | 0 |
| 2 | WTs | plain | fast | 270 | None | 42.383 | 40.543 | None | None | None | 0 | 40.716 | 102.139 | 0 |
| 2 | WTs | jump | fast | 264 | None | 39.542 | 41.064 | None | None | None | 0 | 41.186 | 97.922 | 0 |
| 3 | WTs | jump | fast | 261 | None | 36.696 | 40.606 | None | None | None | 0 | 41.311 | 98.391 | 0 |
| 3 | WTs | plain | fast | 267 | None | 42.596 | 40.507 | None | None | None | 0 | 40.642 | 99.85 | 0 |
| 3 | WT | jump | slow | 501 | None | 39.584 | 40.685 | None | None | None | 0 | 50.632 | 364.441 | 0 |
| 3 | WT | plain | slow | 538 | None | 49.514 | 40.584 | None | None | None | 0 | 50.258 | 410.967 | 0 |
| 3 | WTf | jump | fast | 269 | None | 38.317 | 40.592 | None | None | None | 0 | 40.714 | 102.283 | 0 |
| 3 | WTf | plain | fast | 268 | None | 42.362 | 40.559 | None | None | None | 0 | 40.775 | 100.171 | 0 |
| 4 | WTs | plain | fast | 267 | None | 40.125 | 40.469 | None | None | None | 0 | 41.043 | 96.348 | 0 |
| 4 | WTs | jump | fast | 267 | None | 37.723 | 40.439 | None | None | None | 0 | 40.987 | 101.32 | 0 |
| 4 | WTf | plain | fast | 265 | None | 37.79 | 40.524 | None | None | None | 0 | 40.83 | 101.978 | 0 |
| 4 | WTf | jump | fast | 272 | None | 40.883 | 41.133 | None | None | None | 0 | 41.426 | 103.092 | 0 |
| 4 | WT | plain | slow | 479 | None | 40.821 | 40.558 | None | None | None | 0 | 46.315 | 337.231 | 0 |
| 4 | WT | jump | slow | 534 | None | 42.987 | 40.851 | None | None | None | 0 | 50.345 | 405.606 | 0 |
| 5 | WTs | jump | fast | 269 | None | 39.382 | 40.965 | None | None | None | 0 | 43.278 | 100.311 | 0 |
| 5 | WTs | plain | fast | 274 | None | 41.409 | 40.474 | None | None | None | 0 | 40.804 | 105.267 | 0 |
| 5 | WTf | jump | fast | 267 | None | 37.904 | 40.521 | None | None | None | 0 | 40.744 | 98.673 | 0 |
| 5 | WTf | plain | fast | 268 | None | 40.815 | 40.475 | None | None | None | 0 | 40.782 | 100.903 | 0 |
| 5 | WT | jump | slow | 543 | None | 52.009 | 41.473 | None | None | None | 0 | 50.168 | 403.636 | 0 |
| 5 | WT | plain | slow | 463 | None | 40.439 | 40.488 | None | None | None | 0 | 50.219 | 330.321 | 0 |
| 6 | WTs | plain | fast | 267 | None | 39.405 | 40.479 | None | None | None | 0 | 41.031 | 99.039 | 0 |
| 6 | WTs | jump | fast | 271 | None | 42.38 | 40.533 | None | None | None | 0 | 41.134 | 100.564 | 0 |
| 6 | WTf | plain | fast | 273 | None | 43.109 | 40.573 | None | None | None | 0 | 41.319 | 99.453 | 0 |
| 6 | WTf | jump | fast | 273 | None | 45.221 | 40.628 | None | None | None | 0 | 40.796 | 99.677 | 0 |
| 6 | WT | plain | slow | 482 | None | 40.543 | 40.726 | None | None | None | 0 | 50.315 | 353.9 | 0 |
| 6 | WT | jump | slow | 429 | None | 42.793 | 40.562 | None | None | None | 0 | 41.013 | 299.883 | 0 |
| 7 | WTs | jump | fast | 271 | None | 37.704 | 40.49 | None | None | None | 0 | 44.184 | 104.103 | 0 |
| 7 | WTs | plain | fast | 268 | None | 39.724 | 40.604 | None | None | None | 0 | 41.928 | 97.021 | 0 |
| 7 | WTf | jump | fast | 269 | None | 38.982 | 40.63 | None | None | None | 0 | 41.022 | 102.838 | 0 |
| 7 | WTf | plain | fast | 269 | None | 41.397 | 40.496 | None | None | None | 0 | 40.956 | 98.825 | 0 |
| 7 | WT | jump | slow | 454 | None | 40.413 | 40.707 | None | None | None | 0 | 40.954 | 325.504 | 0 |
| 7 | WT | plain | slow | 500 | None | 39.593 | 40.63 | None | None | None | 0 | 48.15 | 371.622 | 0 |
| 8 | WT | plain | slow | 479 | None | 38.313 | 40.57 | None | None | None | 0 | 50.216 | 343.396 | 0 |
| 8 | WT | jump | slow | 444 | None | 38.932 | 40.586 | None | None | None | 0 | 41.244 | 304.196 | 0 |
| 8 | WTf | plain | fast | 269 | None | 39.907 | 40.462 | None | None | None | 0 | 41.479 | 99.435 | 0 |
| 8 | WTf | jump | fast | 273 | None | 43.165 | 40.489 | None | None | None | 0 | 41.074 | 102.803 | 0 |
| 8 | WTs | plain | fast | 272 | None | 39.508 | 40.588 | None | None | None | 0 | 41.886 | 104.202 | 0 |
| 8 | WTs | jump | fast | 277 | None | 40.976 | 40.656 | None | None | None | 0 | 40.888 | 108.187 | 0 |
| 9 | WTf | jump | fast | 269 | None | 38.33 | 40.488 | None | None | None | 0 | 40.795 | 100.553 | 0 |
| 9 | WTf | plain | fast | 266 | None | 37.526 | 40.702 | None | None | None | 0 | 40.968 | 102.463 | 0 |
| 9 | WT | jump | slow | 491 | None | 39.517 | 40.489 | None | None | None | 0 | 49.228 | 356.737 | 0 |
| 9 | WT | plain | slow | 496 | None | 39.79 | 40.526 | None | None | None | 0 | 50.179 | 372.144 | 0 |
| 9 | WTs | jump | fast | 266 | None | 39.576 | 40.459 | None | None | None | 0 | 40.467 | 100.654 | 0 |
| 9 | WTs | plain | fast | 266 | None | 38.789 | 40.641 | None | None | None | 0 | 40.921 | 100.621 | 0 |
