### 300-40

100 visits, 0 VOID

| arm | F ms | F ÷ WT | predicted F ms | bound by | receive ms/MB | IO thread | G ms | J ms | aa_rule F / G / J | VOID | TIMEOUT |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| WT | 1514 | 1.000 | 1144–1164 | link | 3.91 | 0.09 | 169 | 480 | reference / reference / reference | 0 | 0 |
| WT' | 1482 | 0.979 | 1144–1164 | link | 3.71 | 0.09 | 170 | 477 | A/A / A/A / A/A | 0 | 0 |
| H3 | 1521 | 1.004 | 1144–1144 | link | 4.04 | 0.09 | 151 | 225 | tie / better / better | 0 | 0 |
| H2 | 1339 | 0.884 | 1321–1321 | link | 6.50 | 0.17 | 63 | 190 | better / better / better | 0 | 0 |
| WS | 1339 | 0.884 | 1361–1361 | link | 4.32 | 0.11 | 64 | 238 | better / better / better | 0 | 0 |

Starts, split at F0 300 ms (plain visits; drops are the shaper's, skbs not packets):

| arm | start | n | F ms median (range) | F ÷ WS's median | F0 ms | F − F0 ms | shaper drops |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| WT | fast | 1 | 1101 (1101–1101) | 0.82 | 204 | 898 | 284 |
| WT | slow | 9 | 1532 (1445–1634) | 1.14 | 534 | 991 | 364 |
| WT' | fast | 1 | 1132 (1132–1132) | 0.85 | 234 | 898 | 284 |
| WT' | slow | 9 | 1484 (1440–1564) | 1.11 | 487 | 993 | 361 |
| H3 | slow | 10 | 1521 (1441–1553) | 1.14 | 517 | 1003 | 69 |
| H2 | slow | 10 | 1339 (1335–1350) | 1.00 | 442 | 897 | 0 |
| WS | slow | 10 | 1339 (1336–1363) | 1.00 | 442 | 897 | 0 |

* **P1** refuted: F ÷ WT's WT' 0.979, H3 1.004, H2 0.884, WS 0.884; IO thread at most 0.17 of a core
* **P5** refuted: G − WT's WT' 0 ms, H3 18 ms, H2 106 ms, WS 105 ms

### 1000-5

100 visits, 0 VOID

| arm | F ms | F ÷ WT | predicted F ms | bound by | receive ms/MB | IO thread | G ms | J ms | aa_rule F / G / J | VOID | TIMEOUT |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| WT | 352 | 1.000 | 312–314 | link | 4.20 | 0.41 | 21 | 43 | reference / reference / reference | 0 | 0 |
| WT' | 332 | 0.944 | 312–314 | link | 4.21 | 0.43 | 19 | 41 | A/A / A/A / A/A | 0 | 0 |
| H3 | 347 | 0.987 | 312–312 | link | 3.80 | 0.38 | 21 | 31 | not conclusive / not conclusive / better | 0 | 0 |
| H2 | 351 | 0.997 | 329–329 | link | 2.04 | 0.20 | 19 | 41 | not conclusive / not conclusive / not conclusive | 0 | 0 |
| WS | 354 | 1.006 | 334–334 | link | 1.31 | 0.13 | 23 | 55 | not conclusive / not conclusive / worse | 0 | 0 |

* **P2** holds: WT 352 ms against 312–314 (link, IO 0.41); WT' 332 ms against 312–314 (link, IO 0.43); H3 347 ms against 312–312 (link, IO 0.38); H2 351 ms against 329–329 (link, IO 0.20); WS 354 ms against 334–334 (link, IO 0.13)
* **P5** holds: G − WT's WT' 2 ms, H3 0 ms, H2 2 ms, WS 2 ms
* **P2 as registered** (QUIC from 12000 B) holds: WT 352 ms against 331–334 (link, IO 0.41); WT' 332 ms against 331–334 (link, IO 0.43); H3 347 ms against 331–331 (link, IO 0.38); H2 351 ms against 329–329 (link, IO 0.20); WS 354 ms against 334–334 (link, IO 0.13)

### 1000-40

100 visits, 0 VOID

| arm | F ms | F ÷ WT | predicted F ms | bound by | receive ms/MB | IO thread | G ms | J ms | aa_rule F / G / J | VOID | TIMEOUT |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| WT | 664 | 1.000 | 513–533 | link | 4.47 | 0.24 | 50 | 107 | reference / reference / reference | 0 | 0 |
| WT' | 660 | 0.993 | 513–533 | link | 4.50 | 0.24 | 43 | 107 | A/A / A/A / A/A | 0 | 0 |
| H3 | 751 | 1.131 | 513–513 | link | 5.20 | 0.23 | 59 | 77 | not conclusive / not conclusive / better | 0 | 0 |
| H2 | 858 | 1.291 | 709–709 | link | 2.71 | 0.11 | 39 | 76 | worse / not conclusive / better | 0 | 0 |
| WS | 843 | 1.269 | 749–749 | link | 2.14 | 0.09 | 40 | 196 | not conclusive / not conclusive / worse | 0 | 0 |

Starts, split at F0 300 ms (plain visits; drops are the shaper's, skbs not packets):

| arm | start | n | F ms median (range) | F ÷ WS's median | F0 ms | F − F0 ms | shaper drops |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| WT | fast | 5 | 468 (445–539) | 0.55 | 182 | 280 | 0 |
| WT | slow | 5 | 849 (790–902) | 1.01 | 514 | 332 | 0 |
| WT' | fast | 5 | 486 (453–498) | 0.58 | 211 | 280 | 0 |
| WT' | slow | 5 | 844 (821–903) | 1.00 | 509 | 332 | 0 |
| H3 | fast | 5 | 631 (623–684) | 0.75 | 207 | 425 | 0 |
| H3 | slow | 5 | 959 (819–998) | 1.14 | 515 | 447 | 0 |
| H2 | slow | 10 | 858 (856–878) | 1.02 | 449 | 408 | 0 |
| WS | slow | 10 | 843 (827–908) | 1.00 | 447 | 396 | 0 |

* **P2** refuted: WT 664 ms against 513–533 (link, IO 0.24) MISS; WT' 660 ms against 513–533 (link, IO 0.24) MISS; H3 751 ms against 513–513 (link, IO 0.23) MISS; H2 858 ms against 709–709 (link, IO 0.11) MISS; WS 843 ms against 749–749 (link, IO 0.09)
* **P5** holds: G − WT's WT' 7 ms, H3 9 ms, H2 11 ms, WS 10 ms
* **P2 as registered** (QUIC from 12000 B) refuted: WT 664 ms against 685–705 (link, IO 0.24); WT' 660 ms against 685–705 (link, IO 0.24); H3 751 ms against 685–685 (link, IO 0.23); H2 858 ms against 709–709 (link, IO 0.11) MISS; WS 843 ms against 749–749 (link, IO 0.09)

### 1000-150

100 visits, 0 VOID

| arm | F ms | F ÷ WT | predicted F ms | bound by | receive ms/MB | IO thread | G ms | J ms | aa_rule F / G / J | VOID | TIMEOUT |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| WT | 2184 | 1.000 | 1489–1564 | window 10.0 MB | 3.65 | 0.06 | 225 | 237 | reference / reference / reference | 0 | 0 |
| WT' | 2133 | 0.977 | 1489–1564 | window 10.0 MB | 3.40 | 0.05 | 212 | 236 | A/A / A/A / A/A | 0 | 0 |
| H3 | 2841 | 1.301 | 1692–1692 | window 6.3 MB | 4.13 | 0.05 | 224 | 184 | worse / not conclusive / better | 0 | 0 |
| H2 | 3039 | 1.391 | 2443–2443 | window 6.3 MB | 2.42 | 0.03 | 146 | 180 | worse / better / better | 0 | 0 |
| WS | 2194 | 1.004 | 2290–2290 | link | 2.51 | 0.04 | 150 | 192 | worse / better / better | 0 | 0 |

* **P3** refuted: WT 2184 ms against 1489–1564 (window 10.0 MB, IO 0.06) MISS; WT' 2133 ms against 1489–1564 (window 10.0 MB, IO 0.05) MISS; H3 2841 ms against 1692–1692 (window 6.3 MB, IO 0.05) MISS; H2 3039 ms against 2443–2443 (window 6.3 MB, IO 0.03) MISS; WS 2194 ms against 2290–2290 (link, IO 0.04); H3 ÷ WT 1.301 (reported)
* **P5** refuted: G − WT's WT' 13 ms, H3 2 ms, H2 80 ms, WS 76 ms
* **P3 as registered** (QUIC from 12000 B) refuted: WT 2184 ms against 2131–2206 (window 10.0 MB, IO 0.06); WT' 2133 ms against 2131–2206 (window 10.0 MB, IO 0.05); H3 2841 ms against 2327–2327 (window 6.3 MB, IO 0.05) MISS; H2 3039 ms against 2443–2443 (window 6.3 MB, IO 0.03) MISS; WS 2194 ms against 2290–2290 (link, IO 0.04); H3 ÷ WT 1.301 (reported)

