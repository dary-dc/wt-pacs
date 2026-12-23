### b1-40 · runs 1, 2

240 visits, 0 VOID; busiest core over a visit: median 0.07, max 0.30

| pair | F | G | B | J | JF |
| --- | --- | --- | --- | --- | --- |
| WT' : WT | 0.993 / 0.996 tie | 1.040 / 1.127 not conclusive | 1.067 / 1.010 not conclusive | 0.973 / 0.851 not conclusive | 0.999 / 1.002 tie |
| WT-cubic : WT | 3.232 / 3.446 worse | 4.137 / 4.901 worse | 1.004 / 0.902 not conclusive | 2.638 / 2.385 worse | 3.109 / 3.288 worse |
| WT-delivered : WT | 0.994 / 0.999 tie | 0.844 / 0.876 not conclusive | 0.991 / 0.878 better | 0.972 / 0.812 not conclusive | 0.999 / 1.040 tie |
| WS-cubic : WS | 2.741 / 2.615 worse | 3.569 / 3.521 worse | 0.998 / 0.996 not conclusive | 2.876 / 3.805 worse | 2.942 / 3.007 worse |
| WS : WT | 1.020 / 1.023 worse | 0.986 / 0.957 not conclusive | 0.991 / 0.877 better | 0.958 / 0.806 not conclusive | 0.792 / 0.813 better |
| WS-cubic : WT-cubic | 0.843 / 0.807 tie | 0.687 / 0.769 better | 0.979 / 0.943 not conclusive | 1.034 / 1.287 not conclusive | 0.759 / 0.742 better |
| WS : WT-delivered | 1.029 / 1.027 worse | 1.147 / 1.155 not conclusive | 0.999 / 0.999 not conclusive | 0.981 / 0.984 not conclusive | 0.793 / 0.795 better |

| arm | F s | G s | G99 s | J s | J90 s | B | resent B | drops to client | server CPU ms | VOID | TIMEOUT | re-dialled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WT | 14.54 | 1.16 | 1.40 | 1.92 | 2.93 | 1.06 | 768284 | 530 | 410 | 0 | 0 | — |
| WT' | 14.42 | 1.32 | 1.56 | 1.87 | 2.53 | 1.15 | 3742676 | 2578 | 605 | 0 | 0 | — |
| WT-cubic | 48.83 | 5.17 | 11.16 | 5.02 | 6.01 | 1.06 | 514622 | 354 | 470 | 0 | 0 | — |
| WT-delivered | 14.42 | 0.99 | 1.02 | 1.81 | 1.88 | 1.05 | 360032 | 248 | 360 | 0 | 0 | — |
| WS | 14.82 | 1.14 | 1.17 | 1.78 | 1.80 | 1.05 | 326524 | 226 | 135 | 0 | 0 | 0 |
| WS-cubic | 40.68 | 4.00 | 7.16 | 5.57 | 8.27 | 1.04 | 266432 | 222 | 155 | 0 | 0 | 17 |

### c40-police · runs 1, 2

240 visits, 0 VOID; busiest core over a visit: median 0.09, max 0.15

| pair | F | G | B | J | JF |
| --- | --- | --- | --- | --- | --- |
| WT' : WT | 0.997 / 0.999 tie | 0.942 / 1.021 not conclusive | 0.960 / 1.002 not conclusive | 0.996 / 0.988 not conclusive | 1.000 / 1.003 tie |
| WT-cubic : WT | 1.112 / 1.112 worse | 1.024 / 1.027 not conclusive | 0.459 / 0.462 better | 0.950 / 0.984 not conclusive | 1.114 / 1.112 worse |
| WT-delivered : WT | 0.994 / 0.991 tie | 0.842 / 0.844 better | 0.748 / 0.750 better | 0.975 / 0.958 not conclusive | 0.996 / 0.994 better |
| WS-cubic : WS | 1.008 / 1.008 worse | 0.837 / 0.839 better | 0.978 / 0.978 not conclusive | 1.017 / 1.018 not conclusive | 1.007 / 1.006 worse |
| WS : WT | 1.025 / 1.021 worse | 1.002 / 1.026 not conclusive | 0.468 / 0.472 better | 0.911 / 0.926 better | 0.793 / 0.794 better |
| WS-cubic : WT-cubic | 0.929 / 0.929 better | 0.819 / 0.843 better | 0.998 / 0.998 not conclusive | 1.001 / 0.973 not conclusive | 0.720 / 0.724 better |
| WS : WT-delivered | 1.033 / 1.030 worse | 1.193 / 1.219 worse | 0.627 / 0.630 better | 0.939 / 0.963 better | 0.798 / 0.797 better |

| arm | F s | G s | G99 s | J s | J90 s | B | resent B | drops to client | server CPU ms | VOID | TIMEOUT | re-dialled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WT | 14.52 | 1.12 | 1.32 | 1.93 | 2.02 | 2.27 | 41038204 | 33132 | 840 | 0 | 0 | — |
| WT' | 14.47 | 1.12 | 1.24 | 1.93 | 2.02 | 2.23 | 39967222 | 31382 | 840 | 0 | 0 | — |
| WT-cubic | 16.12 | 1.14 | 1.16 | 1.82 | 1.98 | 1.04 | 158946 | 110 | 240 | 0 | 0 | — |
| WT-delivered | 14.42 | 0.95 | 0.99 | 1.86 | 1.96 | 1.69 | 21797528 | 15621 | 645 | 0 | 0 | — |
| WS | 14.87 | 1.14 | 1.14 | 1.79 | 1.79 | 1.06 | 806536 | 557 | 90 | 0 | 0 | 0 |
| WS-cubic | 14.98 | 0.95 | 0.95 | 1.82 | 1.82 | 1.04 | 42716 | 30 | 90 | 0 | 0 | 0 |

### c40-q400 · runs 1, 2

240 visits, 0 VOID; busiest core over a visit: median 0.11, max 0.28

| pair | F | G | B | J | JF |
| --- | --- | --- | --- | --- | --- |
| WT' : WT | 1.000 / 1.001 tie | 0.999 / 1.015 tie | 1.000 / 1.000 tie | 1.036 / 0.981 not conclusive | 0.999 / 1.004 tie |
| WT-cubic : WT | 1.002 / 1.001 tie | 1.287 / 1.279 worse | 1.046 / 1.046 worse | 1.089 / 1.059 worse | 0.957 / 0.956 better |
| WT-delivered : WT | 0.997 / 0.998 tie | 0.950 / 0.966 better | 1.000 / 1.000 tie | 0.982 / 0.955 not conclusive | 0.997 / 0.999 tie |
| WS-cubic : WS | 0.985 / 0.984 better | 1.045 / 1.046 worse | 1.002 / 1.002 worse | 1.000 / 1.000 not conclusive | 0.985 / 0.985 better |
| WS : WT | 1.020 / 1.019 worse | 1.184 / 1.180 worse | 1.000 / 1.000 worse | 0.979 / 0.952 not conclusive | 0.790 / 0.790 better |
| WS-cubic : WT-cubic | 1.003 / 1.002 tie | 0.960 / 0.963 better | 0.958 / 0.958 better | 0.899 / 0.899 better | 0.813 / 0.813 better |
| WS : WT-delivered | 1.024 / 1.023 worse | 1.240 / 1.234 worse | 1.000 / 1.000 worse | 0.997 / 0.996 not conclusive | 0.792 / 0.791 better |

| arm | F s | G s | G99 s | J s | J90 s | B | resent B | drops to client | server CPU ms | VOID | TIMEOUT | re-dialled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WT | 14.41 | 0.95 | 1.32 | 1.83 | 1.90 | 1.04 | 0 | 0 | 360 | 0 | 0 | — |
| WT' | 14.41 | 0.95 | 0.99 | 1.81 | 1.91 | 1.04 | 0 | 0 | 360 | 0 | 0 | — |
| WT-cubic | 14.44 | 1.23 | 1.23 | 1.97 | 1.97 | 1.09 | 1616070 | 1113 | 410 | 0 | 0 | — |
| WT-delivered | 14.37 | 0.91 | 0.95 | 1.77 | 1.78 | 1.04 | 0 | 0 | 340 | 0 | 0 | — |
| WS | 14.70 | 1.13 | 1.13 | 1.77 | 1.77 | 1.04 | 0 | 0 | 155 | 0 | 0 | 0 |
| WS-cubic | 14.47 | 1.18 | 1.31 | 1.77 | 1.77 | 1.04 | 68056 | 47 | 160 | 0 | 0 | 0 |

### c40 · runs 1, 2

240 visits, 0 VOID; busiest core over a visit: median 0.04, max 0.21

| pair | F | G | B | J | JF |
| --- | --- | --- | --- | --- | --- |
| WT' : WT | 0.999 / 0.999 tie | 1.002 / 1.006 tie | 1.000 / 1.000 tie | 0.997 / 0.997 tie | 1.001 / 0.999 tie |
| WT-cubic : WT | 0.993 / 0.994 tie | 0.966 / 0.985 tie | 1.015 / 1.015 tie | 1.044 / 1.049 worse | 0.997 / 0.995 tie |
| WT-delivered : WT | 1.000 / 1.000 tie | 0.991 / 0.997 tie | 1.000 / 1.000 better | 0.981 / 0.985 better | 1.001 / 1.000 tie |
| WS-cubic : WS | 0.984 / 0.984 better | 0.801 / 0.801 better | 1.001 / 1.001 worse | 1.000 / 1.000 tie | 0.985 / 0.985 better |
| WS : WT | 1.011 / 1.012 worse | 1.127 / 1.134 worse | 1.000 / 1.000 tie | 0.978 / 0.983 better | 0.786 / 0.785 better |
| WS-cubic : WT-cubic | 1.002 / 1.002 worse | 0.932 / 0.927 better | 0.986 / 0.986 better | 0.939 / 0.937 better | 0.776 / 0.776 better |
| WS : WT-delivered | 1.012 / 1.012 worse | 1.138 / 1.139 worse | 1.000 / 1.000 worse | 0.998 / 0.997 tie | 0.785 / 0.785 better |

| arm | F s | G s | G99 s | J s | J90 s | B | resent B | drops to client | server CPU ms | VOID | TIMEOUT | re-dialled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WT | 14.52 | 1.00 | 1.26 | 1.80 | 1.97 | 1.04 | 0 | 0 | 180 | 0 | 0 | — |
| WT' | 14.51 | 1.00 | 1.29 | 1.80 | 1.88 | 1.04 | 0 | 0 | 180 | 0 | 0 | — |
| WT-cubic | 14.43 | 0.97 | 0.99 | 1.88 | 1.89 | 1.05 | 529254 | 364 | 175 | 0 | 0 | — |
| WT-delivered | 14.52 | 0.99 | 1.00 | 1.77 | 1.78 | 1.04 | 0 | 0 | 165 | 0 | 0 | — |
| WS | 14.69 | 1.13 | 1.13 | 1.77 | 1.77 | 1.04 | 0 | 0 | 70 | 0 | 0 | 0 |
| WS-cubic | 14.45 | 0.90 | 0.91 | 1.77 | 1.77 | 1.04 | 21720 | 15 | 70 | 0 | 0 | 0 |

### r1-40 · runs 1, 2

240 visits, 0 VOID; busiest core over a visit: median 0.04, max 0.17

| pair | F | G | B | J | JF |
| --- | --- | --- | --- | --- | --- |
| WT' : WT | 0.997 / 1.001 tie | 0.986 / 0.997 not conclusive | 1.002 / 1.001 not conclusive | 1.004 / 0.988 tie | 1.000 / 1.000 tie |
| WT-cubic : WT | 6.207 / 6.100 worse | 6.671 / 7.063 worse | 0.999 / 1.000 not conclusive | 4.991 / 4.705 worse | 6.082 / 5.973 worse |
| WT-delivered : WT | 0.996 / 0.999 tie | 0.926 / 0.951 better | 0.999 / 1.001 not conclusive | 0.987 / 0.958 tie | 1.000 / 1.000 tie |
| WS-cubic : WS | 6.163 / 6.275 worse | 6.283 / 6.771 worse | 1.000 / 1.000 not conclusive | 6.992 / 6.756 worse | 6.374 / 6.343 worse |
| WS : WT | 1.020 / 1.019 worse | 1.074 / 1.131 not conclusive | 0.999 / 1.001 not conclusive | 0.934 / 0.936 better | 0.794 / 0.794 better |
| WS-cubic : WT-cubic | 1.042 / 1.021 worse | 1.035 / 1.083 not conclusive | 1.001 / 1.000 not conclusive | 1.269 / 1.298 worse | 0.839 / 0.831 better |
| WS : WT-delivered | 1.030 / 1.024 worse | 1.157 / 1.181 worse | 1.000 / 1.000 not conclusive | 0.972 / 0.965 tie | 0.792 / 0.793 better |

| arm | F s | G s | G99 s | J s | J90 s | B | resent B | drops to client | server CPU ms | VOID | TIMEOUT | re-dialled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WT | 14.51 | 1.02 | 1.12 | 1.90 | 2.11 | 1.05 | 358944 | 248 | 335 | 0 | 0 | — |
| WT' | 14.51 | 1.02 | 1.15 | 1.91 | 2.06 | 1.05 | 485297 | 335 | 340 | 0 | 0 | — |
| WT-cubic | 88.75 | 7.01 | 7.42 | 9.37 | 10.33 | 1.05 | 371314 | 256 | 560 | 0 | 0 | — |
| WT-delivered | 14.46 | 0.96 | 0.98 | 1.84 | 1.93 | 1.05 | 351859 | 243 | 300 | 0 | 0 | — |
| WS | 14.80 | 1.13 | 1.16 | 1.78 | 1.81 | 1.05 | 346080 | 240 | 105 | 0 | 0 | 0 |
| WS-cubic | 91.90 | 7.28 | 8.04 | 12.14 | 13.39 | 1.05 | 347520 | 240 | 135 | 0 | 0 | 0 |

### r1-60-50 · runs 1, 2

240 visits, 0 VOID; busiest core over a visit: median 0.12, max 0.57

| pair | F | G | B | J | JF |
| --- | --- | --- | --- | --- | --- |
| WT' : WT | 1.004 / 1.003 tie | 1.309 / 1.043 not conclusive | 0.979 / 1.040 not conclusive | 0.841 / 1.164 not conclusive | 1.002 / 1.000 not conclusive |
| WT-cubic : WT | 20.822 / 20.549 worse | 10.852 / 10.716 worse | 0.505 / 0.491 better | 7.333 / 8.066 worse | 22.381 / 21.165 worse |
| WT-delivered : WT | 0.999 / 0.997 tie | 0.503 / 0.473 better | 0.505 / 0.491 better | 0.525 / 0.551 better | 1.064 / 0.989 not conclusive |
| WS-cubic : WS | 20.533 / 20.513 worse | 21.045 / 18.473 worse | 0.981 / 0.980 not conclusive | 23.069 / 23.540 worse | 20.718 / 21.105 worse |
| WS : WT | 1.065 / 1.058 worse | 0.546 / 0.599 better | 0.516 / 0.502 better | 0.388 / 0.432 better | 0.858 / 0.840 better |
| WS-cubic : WT-cubic | 1.063 / 1.059 worse | 1.132 / 1.032 not conclusive | 1.001 / 1.000 not conclusive | 1.226 / 1.297 not conclusive | 0.823 / 0.816 better |
| WS : WT-delivered | 1.073 / 1.054 worse | 1.226 / 1.279 not conclusive | 1.019 / 1.019 not conclusive | 0.775 / 0.756 not conclusive | 0.857 / 0.864 better |

| arm | F s | G s | G99 s | J s | J90 s | B | resent B | drops to client | server CPU ms | VOID | TIMEOUT | re-dialled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WT | 6.02 | 0.92 | 1.36 | 1.81 | 2.25 | 2.11 | 36066320 | 26805 | 1100 | 0 | 0 | — |
| WT' | 6.04 | 1.05 | 1.46 | 1.89 | 2.59 | 2.14 | 37078256 | 27022 | 1095 | 0 | 0 | — |
| WT-cubic | 125.21 | 9.77 | 10.23 | 13.80 | 15.28 | 1.05 | 348417 | 240 | 590 | 0 | 0 | — |
| WT-delivered | 6.00 | 0.45 | 0.48 | 0.94 | 1.05 | 1.05 | 355190 | 245 | 320 | 0 | 0 | — |
| WS | 6.39 | 0.56 | 0.62 | 0.72 | 0.76 | 1.07 | 1020116 | 704 | 135 | 0 | 0 | 0 |
| WS-cubic | 131.41 | 10.62 | 11.19 | 16.80 | 18.94 | 1.05 | 339556 | 235 | 180 | 0 | 0 | 0 |

