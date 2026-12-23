| arm | visits | slow (F0 >= 350 ms) | F0 median fast | F0 median slow |
| --- | --- | --- | --- | --- |
| WT | 20 | 13 | 235.8 | 503.2 |
| WTf | 20 | 0 | 278.1 | None |
| WTs | 20 | 1 | 278.8 | 497.1 |

| arm | traced | ProbeRtt before F0 | ProbeBw before F0 | mode at F0 | plain F median | held | lost bytes: visits, median |
| --- | --- | --- | --- | --- | --- | --- | --- |
| WT | 20 | 20 | 13 | ProbeBw 13, ProbeRtt 7 | 1348.3 | 0 | 20, 10318219.5 |
| WTf | 20 | 0 | 0 | Startup 20 | 1183.9 | 0 | 20, 11542669.5 |
| WTs | 20 | 0 | 0 | Startup 20 | 1182.4 | 5 | 19, 10767795 |

| arm | F0 median − WT's, ms | 95 % interval |
| --- | --- | --- |
| WTf | -206.9 | -228.7 to 9.5 |
| WTs | -206.2 | -227.3 to 10.2 |

traced visits 60: fast 46, slow 14

| step, ms from the client's creation | fast median | slow median | slow − fast |
| --- | --- | --- | --- |
| first packet in | None | None | None |
| server's connection | 51.2 | 50.5 | -0.7 |
| ready | None | None | None |
| ask sent | None | None | None |
| first media in | None | None | None |
| frame 0 (F0, from the dial) | 277.8 | 502.9 | 225.1 |

| theory | fast with its mark | slow with its mark | shown (§3) |
| --- | --- | --- | --- |
| (a) | 0 of 46 | 0 of 14 | no |
| (b) | 0 of 46 | 1 of 14 | no |
| (c) | 0 of 46 | 0 of 14 | no |
| (d) | 45 of 46 | 14 of 14 | no |
| (e) | 0 of 46 | 13 of 14 | yes |

| round | arm | kind | mode | F0 | first in | server conn | first ack sample | ready | ask | first media | resent | largest sample to F0 | small window ms | client socket drops |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | WTs | plain | slow | 497 | None | 249.15 | 58.529 | None | None | None | 0 | 58.74 | 102.464 | 0 |
| 0 | WTs | jump | fast | 280 | None | 52.802 | 40.617 | None | None | None | 0 | 40.933 | 99.27 | 0 |
| 0 | WTf | plain | fast | 274 | None | 47.915 | 40.896 | None | None | None | 0 | 40.977 | 96.401 | 0 |
| 0 | WTf | jump | fast | 279 | None | 52.371 | 40.788 | None | None | None | 0 | 40.805 | 100.041 | 0 |
| 0 | WT | plain | slow | 487 | None | 49.245 | 41.32 | None | None | None | 0 | 49.183 | 355.124 | 0 |
| 0 | WT | jump | fast | 211 | None | 49.616 | 40.695 | None | None | None | 0 | 61.58 | 4.682 | 0 |
| 1 | WTf | jump | fast | 280 | None | 54.333 | 40.594 | None | None | None | 0 | 40.846 | 97.089 | 0 |
| 1 | WTf | plain | fast | 275 | None | 49.796 | 40.762 | None | None | None | 0 | 40.947 | 94.765 | 0 |
| 1 | WTs | jump | fast | 294 | None | 68.698 | 40.771 | None | None | None | 0 | 40.941 | 97.797 | 0 |
| 1 | WTs | plain | fast | 278 | None | 50.311 | 40.721 | None | None | None | 0 | 40.864 | 100.735 | 0 |
| 1 | WT | jump | slow | 517 | None | 50.351 | 41.39 | None | None | None | 0 | 51.192 | 373.551 | 0 |
| 1 | WT | plain | fast | 220 | None | 50.711 | 40.652 | None | None | None | 0 | 44.237 | 6.755 | 0 |
| 2 | WTf | plain | fast | 283 | None | 52.786 | 40.971 | None | None | None | 0 | 40.996 | 100.554 | 0 |
| 2 | WTf | jump | fast | 276 | None | 51.971 | 40.794 | None | None | None | 0 | 41.998 | 95.238 | 0 |
| 2 | WT | plain | fast | 239 | None | 62.056 | 40.657 | None | None | None | 0 | 43.268 | 11.632 | 0 |
| 2 | WT | jump | slow | 421 | None | 48.6 | 40.609 | None | None | None | 0 | 40.637 | 295.799 | 0 |
| 2 | WTs | plain | fast | 279 | None | 49.189 | 40.779 | None | None | None | 0 | 40.899 | 101.73 | 0 |
| 2 | WTs | jump | fast | 276 | None | 49.955 | 40.659 | None | None | None | 0 | 40.659 | 97.484 | 0 |
| 3 | WTf | jump | fast | 279 | None | 54.587 | 40.759 | None | None | None | 0 | 41.374 | 97.107 | 0 |
| 3 | WTf | plain | fast | 278 | None | 53.066 | 40.769 | None | None | None | 0 | 41.924 | 96.15 | 0 |
| 3 | WT | jump | fast | 283 | None | 49.804 | 40.604 | None | None | None | 0 | 41.211 | 121.718 | 0 |
| 3 | WT | plain | fast | 255 | None | 62.383 | 40.624 | None | None | None | 0 | 49.495 | 55.824 | 0 |
| 3 | WTs | jump | fast | 282 | None | 70.54 | 40.713 | None | None | None | 0 | 40.875 | 98.3 | 0 |
| 3 | WTs | plain | fast | 280 | None | 52.219 | 40.732 | None | None | None | 0 | 40.871 | 99.366 | 0 |
| 4 | WTf | plain | fast | 277 | None | 50.505 | 40.644 | None | None | None | 0 | 40.932 | 98.753 | 0 |
| 4 | WTf | jump | fast | 287 | None | 62.858 | 41.477 | None | None | None | 0 | 41.533 | 97.058 | 0 |
| 4 | WT | plain | slow | 512 | None | 51.033 | 40.698 | None | None | None | 0 | 49.226 | 363.263 | 0 |
| 4 | WT | jump | slow | 509 | None | 51.248 | 41.258 | None | None | None | 0 | 49.222 | 362.903 | 0 |
| 4 | WTs | plain | fast | 274 | None | 49.222 | 40.679 | None | None | None | 0 | 41.49 | 94.847 | 0 |
| 4 | WTs | jump | fast | 277 | None | 50.871 | 40.617 | None | None | None | 0 | 40.645 | 97.263 | 0 |
| 5 | WTs | jump | fast | 282 | None | 50.175 | 40.91 | None | None | None | 0 | 40.919 | 104.214 | 0 |
| 5 | WTs | plain | fast | 273 | None | 48.627 | 40.921 | None | None | None | 0 | 40.921 | 97.582 | 0 |
| 5 | WTf | jump | fast | 274 | None | 49.292 | 40.764 | None | None | None | 0 | 41.445 | 95.369 | 0 |
| 5 | WTf | plain | fast | 291 | None | 67.628 | 40.814 | None | None | None | 0 | 41.112 | 97.264 | 0 |
| 5 | WT | jump | slow | 468 | None | 47.838 | 40.573 | None | None | None | 0 | 50.171 | 325.115 | 0 |
| 5 | WT | plain | slow | 519 | None | 57.778 | 40.849 | None | None | None | 0 | 50.276 | 367.601 | 0 |
| 6 | WTs | plain | fast | 288 | None | 65.917 | 40.802 | None | None | None | 0 | 40.954 | 95.608 | 0 |
| 6 | WTs | jump | fast | 279 | None | 51.123 | 40.851 | None | None | None | 0 | 41.018 | 99.045 | 0 |
| 6 | WT | plain | slow | 503 | None | 50.653 | 40.625 | None | None | None | 0 | 50.273 | 357.939 | 0 |
| 6 | WT | jump | fast | 228 | None | 63.01 | 40.646 | None | None | None | 0 | 54.833 | 6.588 | 0 |
| 6 | WTf | plain | fast | 275 | None | 49.355 | 40.727 | None | None | None | 0 | 40.928 | 96.925 | 0 |
| 6 | WTf | jump | fast | 286 | None | 58.089 | 40.636 | None | None | None | 0 | 41.184 | 96.529 | 0 |
| 7 | WTs | jump | fast | 273 | None | 47.239 | 40.611 | None | None | None | 0 | 40.987 | 99.585 | 0 |
| 7 | WTs | plain | fast | 279 | None | 52.788 | 40.838 | None | None | None | 0 | 40.888 | 97.74 | 0 |
| 7 | WT | jump | slow | 541 | None | 50.985 | 40.777 | None | None | None | 0 | 50.381 | 399.872 | 0 |
| 7 | WT | plain | slow | 521 | None | 49.933 | 40.595 | None | None | None | 0 | 51.19 | 383.582 | 0 |
| 7 | WTf | jump | fast | 277 | None | 48.639 | 40.883 | None | None | None | 0 | 41.018 | 101.501 | 0 |
| 7 | WTf | plain | fast | 275 | None | 48.928 | 40.662 | None | None | None | 0 | 42.284 | 98.504 | 0 |
| 8 | WTf | plain | fast | 283 | None | 49.353 | 40.601 | None | None | None | 0 | 41.047 | 101.483 | 0 |
| 8 | WTf | jump | fast | 293 | None | 67.525 | 40.68 | None | None | None | 0 | 41.31 | 95.238 | 0 |
| 8 | WTs | plain | fast | 276 | None | 48.711 | 42.057 | None | None | None | 0 | 42.057 | 97.862 | 0 |
| 8 | WTs | jump | fast | 280 | None | 51.244 | 40.809 | None | None | None | 0 | 41.058 | 99.507 | 0 |
| 8 | WT | plain | fast | 236 | None | 60.37 | 40.761 | None | None | None | 0 | 46.371 | 8.271 | 0 |
| 8 | WT | jump | slow | 489 | None | 49.264 | 40.653 | None | None | None | 0 | 50.276 | 333.699 | 0 |
| 9 | WTf | jump | fast | 273 | None | 46.388 | 40.728 | None | None | None | 0 | 41.454 | 99.97 | 0 |
| 9 | WTf | plain | fast | 280 | None | 57.472 | 40.882 | None | None | None | 0 | 41.309 | 92.57 | 0 |
| 9 | WT | jump | slow | 483 | None | 48.535 | 41.885 | None | None | None | 0 | 49.136 | 329.282 | 0 |
| 9 | WT | plain | slow | 503 | None | 51.765 | 41.03 | None | None | None | 0 | 41.064 | 360.309 | 0 |
| 9 | WTs | jump | fast | 274 | None | 49.112 | 40.615 | None | None | None | 0 | 40.857 | 96.167 | 0 |
| 9 | WTs | plain | fast | 293 | None | 66.531 | 40.778 | None | None | None | 0 | 40.847 | 99.611 | 0 |
