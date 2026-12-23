| arm | visits | slow (F0 >= 350 ms) | F0 median fast | F0 median slow |
| --- | --- | --- | --- | --- |
| WT | 20 | 13 | 216.9 | 493.9 |
| WTs | 20 | 0 | 277.7 | None |

| arm | traced | ProbeRtt before F0 | ProbeBw before F0 | mode at F0 | plain F median |
| --- | --- | --- | --- | --- | --- |
| WT | 20 | 20 | 12 | ProbeBw 12, ProbeRtt 7, Startup 1 | 846.3 |
| WTs | 20 | 0 | 0 | Startup 20 | 585.1 |

traced visits 40: fast 27, slow 13

| step, ms from the client's creation | fast median | slow median | slow − fast |
| --- | --- | --- | --- |
| first packet in | None | None | None |
| server's connection | 50.5 | 50.7 | 0.2 |
| ready | None | None | None |
| ask sent | None | None | None |
| first media in | None | None | None |
| frame 0 (F0, from the dial) | 276.4 | 493.9 | 217.5 |

| theory | fast with its mark | slow with its mark | shown (§3) |
| --- | --- | --- | --- |
| (a) | 0 of 27 | 0 of 13 | no |
| (b) | 0 of 27 | 1 of 13 | no |
| (c) | 0 of 27 | 0 of 13 | no |
| (d) | 2 of 27 | 0 of 13 | no |
| (e) | 0 of 27 | 13 of 13 | yes |

| round | arm | kind | mode | F0 | first in | server conn | first ack sample | ready | ask | first media | resent | largest sample to F0 | small window ms | client socket drops |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | WT | plain | slow | 641 | None | 200.218 | 51.345 | None | None | None | 0 | 51.422 | 325.836 | 0 |
| 0 | WT | jump | fast | 186 | None | 51.36 | 40.695 | None | None | None | 0 | 44.486 | 4.456 | 0 |
| 0 | WTs | plain | fast | 276 | None | 50.26 | 40.65 | None | None | None | 0 | 40.86 | 98.07 | 0 |
| 0 | WTs | jump | fast | 279 | None | 53.613 | 40.846 | None | None | None | 0 | 40.92 | 95.939 | 0 |
| 1 | WT | jump | slow | 481 | None | 49.448 | 40.706 | None | None | None | 0 | 50.192 | 335.22 | 0 |
| 1 | WT | plain | slow | 494 | None | 49.743 | 40.821 | None | None | None | 0 | 43.402 | 352.685 | 0 |
| 1 | WTs | jump | fast | 280 | None | 49.211 | 41.296 | None | None | None | 0 | 41.509 | 100.51 | 0 |
| 1 | WTs | plain | fast | 276 | None | 48.778 | 40.744 | None | None | None | 0 | 40.982 | 99.142 | 0 |
| 2 | WT | plain | fast | 205 | None | 74.719 | 40.682 | None | None | None | 0 | 45.801 | 5.629 | 0 |
| 2 | WT | jump | slow | 469 | None | 50.917 | 40.805 | None | None | None | 0 | 40.987 | 345.018 | 0 |
| 2 | WTs | plain | fast | 277 | None | 48.356 | 40.706 | None | None | None | 0 | 40.903 | 99.28 | 0 |
| 2 | WTs | jump | fast | 272 | None | 46.862 | 40.9 | None | None | None | 0 | 42.016 | 97.019 | 0 |
| 3 | WT | jump | fast | 230 | None | 65.944 | 40.709 | None | None | None | 0 | 41.077 | 5.787 | 0 |
| 3 | WT | plain | slow | 468 | None | 50.729 | 40.763 | None | None | None | 0 | 50.329 | 317.754 | 0 |
| 3 | WTs | jump | fast | 277 | None | 50.619 | 40.711 | None | None | None | 0 | 40.956 | 98.035 | 0 |
| 3 | WTs | plain | fast | 281 | None | 50.701 | 40.935 | None | None | None | 0 | 40.95 | 99.413 | 0 |
| 4 | WT | plain | slow | 355 | None | 54.298 | 41.139 | None | None | None | 0 | 50.196 | 176.177 | 0 |
| 4 | WT | jump | fast | 217 | None | 49.885 | 40.837 | None | None | None | 0 | 41.081 | 7.915 | 0 |
| 4 | WTs | plain | fast | 283 | None | 55.769 | 40.847 | None | None | None | 0 | 41.253 | 96.849 | 0 |
| 4 | WTs | jump | fast | 280 | None | 53.906 | 40.805 | None | None | None | 0 | 41.25 | 98.86 | 0 |
| 5 | WTs | jump | fast | 284 | None | 53.071 | 40.926 | None | None | None | 0 | 40.976 | 102.129 | 0 |
| 5 | WTs | plain | fast | 280 | None | 47.454 | 41.676 | None | None | None | 0 | 41.676 | 100.657 | 0 |
| 5 | WT | jump | slow | 476 | None | 69.44 | 41.114 | None | None | None | 0 | 50.204 | 329.062 | 0 |
| 5 | WT | plain | fast | 205 | None | 50.259 | 40.696 | None | None | None | 0 | 40.928 | 4.295 | 0 |
| 6 | WT | plain | slow | 542 | None | 51.768 | 40.683 | None | None | None | 0 | 48.218 | 403.213 | 0 |
| 6 | WT | jump | slow | 479 | None | 50.451 | 40.754 | None | None | None | 0 | 49.235 | 330.211 | 0 |
| 6 | WTs | plain | fast | 275 | None | 49.987 | 40.69 | None | None | None | 0 | 40.936 | 97.094 | 0 |
| 6 | WTs | jump | fast | 278 | None | 51.391 | 41.69 | None | None | None | 0 | 41.69 | 94.579 | 0 |
| 7 | WT | jump | fast | 221 | None | 51.033 | 40.84 | None | None | None | 0 | 40.961 | 9.488 | 0 |
| 7 | WT | plain | slow | 516 | None | 51.78 | 40.741 | None | None | None | 0 | 50.439 | 374.138 | 0 |
| 7 | WTs | jump | fast | 277 | None | 48.092 | 40.71 | None | None | None | 0 | 41.163 | 97.887 | 0 |
| 7 | WTs | plain | fast | 273 | None | 48.116 | 40.673 | None | None | None | 0 | 41.746 | 96.599 | 0 |
| 8 | WT | plain | slow | 505 | None | 50.17 | 40.73 | None | None | None | 0 | 50.383 | 374.841 | 0 |
| 8 | WT | jump | slow | 526 | None | 47.083 | 40.75 | None | None | None | 0 | 41.261 | 387.531 | 0 |
| 8 | WTs | plain | fast | 272 | None | 46.986 | 41.661 | None | None | None | 0 | 41.661 | 97.571 | 0 |
| 8 | WTs | jump | fast | 294 | None | 63.196 | 41.412 | None | None | None | 0 | 43.327 | 105.235 | 0 |
| 9 | WT | jump | fast | 221 | None | 49.267 | 40.888 | None | None | None | 0 | 41.065 | 9.715 | 0 |
| 9 | WT | plain | slow | 506 | None | 50.612 | 40.716 | None | None | None | 0 | 48.212 | 371.955 | 0 |
| 9 | WTs | jump | fast | 282 | None | 50.545 | 40.899 | None | None | None | 0 | 41.178 | 100.849 | 0 |
| 9 | WTs | plain | fast | 273 | None | 51.024 | 40.729 | None | None | None | 0 | 41.05 | 95.455 | 0 |
