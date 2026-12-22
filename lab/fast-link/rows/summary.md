### 300-40

100 visits, 0 VOID

| arm | F ms | F ÷ WT | predicted F ms | bound by | receive ms/MB | IO thread | G ms | J ms | aa_rule F / G / J | VOID | TIMEOUT |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| WT | 1514 | 1.000 | 1309–1329 | link | 3.91 | 0.09 | 169 | 480 | reference / reference / reference | 0 | 0 |
| WT' | 1482 | 0.979 | 1309–1329 | link | 3.71 | 0.09 | 170 | 477 | A/A / A/A / A/A | 0 | 0 |
| H3 | 1521 | 1.004 | 1309–1309 | link | 4.04 | 0.09 | 151 | 225 | tie / better / better | 0 | 0 |
| H2 | 1339 | 0.884 | 1321–1321 | link | 6.50 | 0.17 | 63 | 190 | better / better / better | 0 | 0 |
| WS | 1339 | 0.884 | 1361–1361 | link | 4.32 | 0.11 | 64 | 238 | better / better / better | 0 | 0 |

* **P1** refuted: F ÷ WT's WT' 0.979, H3 1.004, H2 0.884, WS 0.884; IO thread at most 0.17 of a core
* **P5** refuted: G − WT's WT' 0 ms, H3 18 ms, H2 106 ms, WS 105 ms

### 1000-5

100 visits, 0 VOID

| arm | F ms | F ÷ WT | predicted F ms | bound by | receive ms/MB | IO thread | G ms | J ms | aa_rule F / G / J | VOID | TIMEOUT |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| WT | 352 | 1.000 | 331–334 | link | 4.20 | 0.41 | 21 | 43 | reference / reference / reference | 0 | 0 |
| WT' | 332 | 0.944 | 331–334 | link | 4.21 | 0.43 | 19 | 41 | A/A / A/A / A/A | 0 | 0 |
| H3 | 347 | 0.987 | 331–331 | link | 3.80 | 0.38 | 21 | 31 | not conclusive / not conclusive / better | 0 | 0 |
| H2 | 351 | 0.997 | 329–329 | link | 2.04 | 0.20 | 19 | 41 | not conclusive / not conclusive / not conclusive | 0 | 0 |
| WS | 354 | 1.006 | 334–334 | link | 1.31 | 0.13 | 23 | 55 | not conclusive / not conclusive / worse | 0 | 0 |

* **P2** holds: WT 352 ms against 331–334 (link, IO 0.41); WT' 332 ms against 331–334 (link, IO 0.43); H3 347 ms against 331–331 (link, IO 0.38); H2 351 ms against 329–329 (link, IO 0.20); WS 354 ms against 334–334 (link, IO 0.13)
* **P5** holds: G − WT's WT' 2 ms, H3 0 ms, H2 2 ms, WS 2 ms

### 1000-40

100 visits, 0 VOID

| arm | F ms | F ÷ WT | predicted F ms | bound by | receive ms/MB | IO thread | G ms | J ms | aa_rule F / G / J | VOID | TIMEOUT |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| WT | 664 | 1.000 | 685–705 | link | 4.47 | 0.24 | 50 | 107 | reference / reference / reference | 0 | 0 |
| WT' | 660 | 0.993 | 685–705 | link | 4.50 | 0.24 | 43 | 107 | A/A / A/A / A/A | 0 | 0 |
| H3 | 751 | 1.131 | 685–685 | link | 5.20 | 0.23 | 59 | 77 | not conclusive / not conclusive / better | 0 | 0 |
| H2 | 858 | 1.291 | 709–709 | link | 2.71 | 0.11 | 39 | 76 | worse / not conclusive / better | 0 | 0 |
| WS | 843 | 1.269 | 749–749 | link | 2.14 | 0.09 | 40 | 196 | not conclusive / not conclusive / worse | 0 | 0 |

* **P2** refuted: WT 664 ms against 685–705 (link, IO 0.24); WT' 660 ms against 685–705 (link, IO 0.24); H3 751 ms against 685–685 (link, IO 0.23); H2 858 ms against 709–709 (link, IO 0.11) MISS; WS 843 ms against 749–749 (link, IO 0.09)
* **P5** holds: G − WT's WT' 7 ms, H3 9 ms, H2 11 ms, WS 10 ms

### 1000-150

100 visits, 0 VOID

| arm | F ms | F ÷ WT | predicted F ms | bound by | receive ms/MB | IO thread | G ms | J ms | aa_rule F / G / J | VOID | TIMEOUT |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| WT | 2184 | 1.000 | 2131–2206 | window 10.0 MB | 3.65 | 0.06 | 225 | 237 | reference / reference / reference | 0 | 0 |
| WT' | 2133 | 0.977 | 2131–2206 | window 10.0 MB | 3.40 | 0.05 | 212 | 236 | A/A / A/A / A/A | 0 | 0 |
| H3 | 2841 | 1.301 | 2327–2327 | window 6.3 MB | 4.13 | 0.05 | 224 | 184 | worse / not conclusive / better | 0 | 0 |
| H2 | 3039 | 1.391 | 2443–2443 | window 6.3 MB | 2.42 | 0.03 | 146 | 180 | worse / better / better | 0 | 0 |
| WS | 2194 | 1.004 | 2290–2290 | link | 2.51 | 0.04 | 150 | 192 | worse / better / better | 0 | 0 |

* **P3** refuted: WT 2184 ms against 2131–2206 (window 10.0 MB, IO 0.06); WT' 2133 ms against 2131–2206 (window 10.0 MB, IO 0.05); H3 2841 ms against 2327–2327 (window 6.3 MB, IO 0.05) MISS; H2 3039 ms against 2443–2443 (window 6.3 MB, IO 0.03) MISS; WS 2194 ms against 2290–2290 (link, IO 0.04); H3 ÷ WT 1.301 (reported)
* **P5** refuted: G − WT's WT' 13 ms, H3 2 ms, H2 80 ms, WS 76 ms

