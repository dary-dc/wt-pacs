| pass | android snapshot own-fallback | android snapshot own-wt | android stock own-fallback | android stock own-wt | ios iOS-26-2 own-fallback | ios iOS-26-2 own-wt | ios iOS-26-4 own-fallback | ios iOS-26-4 own-wt | ios iOS-26-5 own-fallback | ios iOS-26-5 own-wt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| first frame | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| fill, painted = decoded | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| jump | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| scroll | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| second visit from the cache | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| back from the background, a frame asked | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| across a network change | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 | 0 of 0 |

| system | runtime | arm | visit | visits | QUIC: dialled, carried | TCP direct: dialled, carried | TCP via the forwarder: dialled, carried | QUIC unanswered |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| android | snapshot | own-fallback | again | 3 | 0, 0 | 0, 0 | 3, 0 | 3 |
| android | snapshot | own-fallback | change | 3 | 0, 0 | 0, 0 | 6, 3 | 3 |
| android | snapshot | own-fallback | first | 3 | 0, 0 | 0, 0 | 3, 3 | 6 |
| android | snapshot | own-fallback | return | 3 | 0, 0 | 0, 0 | 6, 6 | 6 |
| android | snapshot | own-wt | again | 3 | 3, 0 | 0, 0 | 0, 0 | 0 |
| android | snapshot | own-wt | change | 3 | 6, 3 | 0, 0 | 0, 0 | 0 |
| android | snapshot | own-wt | first | 3 | 3, 3 | 3, 3 | 0, 0 | 0 |
| android | snapshot | own-wt | return | 3 | 6, 6 | 0, 0 | 0, 0 | 0 |
| android | stock | own-fallback | again | 3 | 0, 0 | 0, 0 | 3, 0 | 3 |
| android | stock | own-fallback | change | 3 | 0, 0 | 0, 0 | 6, 3 | 2 |
| android | stock | own-fallback | first | 3 | 0, 0 | 0, 0 | 3, 3 | 6 |
| android | stock | own-fallback | return | 3 | 0, 0 | 0, 0 | 6, 6 | 6 |
| android | stock | own-wt | again | 3 | 3, 0 | 0, 0 | 0, 0 | 0 |
| android | stock | own-wt | change | 3 | 6, 3 | 0, 0 | 0, 0 | 0 |
| android | stock | own-wt | first | 3 | 3, 3 | 1, 1 | 0, 0 | 0 |
| android | stock | own-wt | return | 3 | 6, 6 | 0, 0 | 0, 0 | 0 |

| ios | iOS-26-2 | own-fallback | again | 3 | 0, 0 | 0, 0 | 3, 0 | 0 |
| ios | iOS-26-2 | own-fallback | first | 3 | 0, 0 | 0, 0 | 3, 3 | 0 |
| ios | iOS-26-2 | own-fallback | return | 3 | 0, 0 | 0, 0 | 3, 3 | 0 |
| ios | iOS-26-2 | own-wt | again | 3 | 0, 0 | 3, 0 | 0, 0 | 0 |
| ios | iOS-26-2 | own-wt | first | 3 | 0, 0 | 3, 3 | 0, 0 | 0 |
| ios | iOS-26-2 | own-wt | return | 3 | 0, 0 | 3, 3 | 0, 0 | 0 |
| ios | iOS-26-4 | own-fallback | again | 3 | 0, 0 | 0, 0 | 6, 0 | 3 |
| ios | iOS-26-4 | own-fallback | first | 3 | 0, 0 | 0, 0 | 9, 3 | 6 |
| ios | iOS-26-4 | own-fallback | return | 3 | 0, 0 | 0, 0 | 9, 3 | 6 |
| ios | iOS-26-4 | own-wt | again | 3 | 3, 0 | 3, 0 | 0, 0 | 0 |
| ios | iOS-26-4 | own-wt | first | 3 | 3, 3 | 3, 0 | 0, 0 | 0 |
| ios | iOS-26-4 | own-wt | return | 3 | 4, 4 | 4, 0 | 0, 0 | 0 |
| ios | iOS-26-5 | own-fallback | again | 3 | 0, 0 | 0, 0 | 6, 0 | 3 |
| ios | iOS-26-5 | own-fallback | first | 3 | 0, 0 | 0, 0 | 9, 3 | 6 |
| ios | iOS-26-5 | own-fallback | return | 3 | 0, 0 | 0, 0 | 9, 3 | 6 |
| ios | iOS-26-5 | own-wt | again | 3 | 3, 0 | 3, 0 | 0, 0 | 0 |
| ios | iOS-26-5 | own-wt | first | 3 | 3, 3 | 3, 0 | 0, 0 | 0 |
| ios | iOS-26-5 | own-wt | return | 3 | 3, 3 | 4, 1 | 0, 0 | 0 |
