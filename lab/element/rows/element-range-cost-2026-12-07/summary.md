## chromium 158.0.8127.88, 6 rounds, ms a frame: median of the rounds' means (min-max of the rounds)
| unit | format | bytes a frame | decode | copy | upload | paint | draw |
| --- | --- | --- | --- | --- | --- | --- | --- |
| y8-full | I420 | 348864 | 2.525 (2.462-2.704) | 0.231 (0.220-0.267) | 0.073 (0.068-0.091) | 3.123 (2.954-3.567) | 0.781 (0.725-0.902) |
| y8-full-again | I420 | 348864 | 2.570 (2.447-3.025) | 0.244 (0.226-0.301) | 0.072 (0.071-0.092) | 3.086 (2.934-3.713) | 0.819 (0.737-1.025) |
| y8-limited | I420 | 348864 | 2.738 (2.275-2.894) | 0.269 (0.209-0.332) | 0.085 (0.064-0.114) | 3.799 (2.969-4.621) | 0.938 (0.685-1.174) |
| y10-limited | I420P10 | 697728 | 2.845 (2.503-3.018) | 0.434 (0.417-0.478) | 0.109 (0.099-0.132) | 3.218 (3.004-3.640) | 0.825 (0.775-0.963) |

rounds in which the unit took longer than y8-full: y8-full-again: decode 4/6, copy 5/6, upload 5/6, paint 3/6, draw 4/6; y8-limited: decode 3/6, copy 4/6, upload 4/6, paint 5/6, draw 4/6; y10-limited: decode 6/6, copy 6/6, upload 6/6, paint 2/6, draw 4/6

paired by round against y8-full, ms a frame; 'shown' = outside the A/A's paired range in every round:
- decode y8-full-again: -0.004 +0.160 +0.146 +0.033 -0.103 +0.343; outside 0 above, 0 below; not shown
- decode y8-limited: +0.394 -0.016 +0.432 -0.014 -0.275 +0.106; outside 2 above, 1 below; not shown
- decode y10-limited: +0.472 +0.313 +0.506 +0.003 +0.028 +0.065; outside 2 above, 0 below; not shown
- copy y8-full-again: +0.030 +0.026 +0.006 -0.022 +0.012 +0.061; outside 0 above, 0 below; not shown
- copy y8-limited: +0.110 -0.012 +0.086 +0.000 -0.014 +0.043; outside 2 above, 0 below; not shown
- copy y10-limited: +0.227 +0.209 +0.258 +0.166 +0.195 +0.179; outside 6 above, 0 below; shown
- upload y8-full-again: +0.003 +0.001 +0.003 -0.003 +0.000 +0.016; outside 0 above, 0 below; not shown
- upload y8-limited: +0.045 -0.009 +0.035 +0.002 -0.007 +0.012; outside 2 above, 2 below; not shown
- upload y10-limited: +0.045 +0.021 +0.064 +0.028 +0.028 +0.025; outside 6 above, 0 below; shown
- paint y8-full-again: -0.200 +0.146 +0.121 -0.097 -0.013 +0.083; outside 0 above, 0 below; not shown
- paint y8-limited: +0.810 +1.054 +0.826 +0.032 -0.142 +0.443; outside 4 above, 0 below; not shown
- paint y10-limited: +0.233 -0.071 +0.687 -0.109 -0.090 -0.306; outside 2 above, 1 below; not shown
- draw y8-full-again: +0.089 +0.060 -0.012 -0.008 +0.032 +0.222; outside 0 above, 0 below; not shown
- draw y8-limited: +0.449 -0.005 +0.299 +0.019 -0.073 +0.176; outside 2 above, 1 below; not shown
- draw y10-limited: +0.127 +0.023 +0.215 -0.055 +0.040 -0.007; outside 0 above, 1 below; not shown

against y8-full, median of the rounds (A/A first): y8-full-again: decode +0.045, copy +0.013, upload -0.001, paint -0.037, draw +0.038; y8-limited: decode +0.213, copy +0.038, upload +0.012, paint +0.676, draw +0.157; y10-limited: decode +0.320, copy +0.203, upload +0.035, paint +0.094, draw +0.044

| ramp form | path | round | format | distinct levels | levels off (level -> shown) |
| --- | --- | --- | --- | --- | --- |
| y10-limited-desc | draw | 0 | I420P10 | 232 | 93->92, 102->101, 109->108, 111->110, 116->115, 118->117, ... (120) |
| y10-limited-desc | draw | 1 | I420P10 | 232 | 93->92, 102->101, 109->108, 111->110, 116->115, 118->117, ... (120) |
| y10-limited-desc | element | 0 |  | 232 | 93->92, 102->101, 109->108, 111->110, 116->115, 118->117, ... (120) |
| y10-limited-desc | element | 1 |  | 232 | 93->92, 102->101, 109->108, 111->110, 116->115, 118->117, ... (120) |
| y10-limited-desc | planes | 0 | I420P10 | 256 | none |
| y10-limited-desc | planes | 1 | I420P10 | 256 | none |
| y10-limited-desc | rgba | 0 | I420P10 | 232 | 93->92, 102->101, 109->108, 111->110, 116->115, 118->117, ... (120) |
| y10-limited-desc | rgba | 1 | I420P10 | 232 | 93->92, 102->101, 109->108, 111->110, 116->115, 118->117, ... (120) |
| y8-full-desc | draw | 0 | I420 | 256 | none |
| y8-full-desc | draw | 1 | I420 | 256 | none |
| y8-full-desc | element | 0 |  | 256 | none |
| y8-full-desc | element | 1 |  | 256 | none |
| y8-full-desc | planes | 0 | I420 | 256 | none |
| y8-full-desc | planes | 1 | I420 | 256 | none |
| y8-full-desc | rgba | 0 | I420 | 256 | none |
| y8-full-desc | rgba | 1 | I420 | 256 | none |
| y8-limited-desc | draw | 0 | I420 | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |
| y8-limited-desc | draw | 1 | I420 | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |
| y8-limited-desc | element | 0 |  | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |
| y8-limited-desc | element | 1 |  | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |
| y8-limited-desc | planes | 0 | I420 | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |
| y8-limited-desc | planes | 1 | I420 | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |
| y8-limited-desc | rgba | 0 | I420 | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |
| y8-limited-desc | rgba | 1 | I420 | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |

## firefox 155.0, 6 rounds, ms a frame: median of the rounds' means (min-max of the rounds)
| unit | format | bytes a frame | decode | copy | upload | paint | draw |
| --- | --- | --- | --- | --- | --- | --- | --- |
| y8-full | BGRX | 929568 | 2.375 (2.334-2.797) | 1.961 (1.841-2.340) | 0.000 (0.000-0.000) | 0.000 (0.000-0.000) | 0.954 (0.889-1.267) |
| y8-full-again | BGRX | 929568 | 2.400 (2.316-2.606) | 1.881 (1.811-2.185) | 0.000 (0.000-0.000) | 0.000 (0.000-0.000) | 0.930 (0.874-1.096) |
| y8-limited | BGRX | 929568 | 2.225 (1.983-2.421) | 1.967 (1.759-2.491) | 0.000 (0.000-0.000) | 0.000 (0.000-0.000) | 0.990 (0.875-1.105) |
| y10-limited | BGRX | 929568 | 2.674 (2.554-3.292) | 2.111 (1.875-2.853) | 0.000 (0.000-0.000) | 0.000 (0.000-0.000) | 1.053 (0.986-1.279) |

rounds in which the unit took longer than y8-full: y8-full-again: decode 3/6, copy 2/6, upload 0/6, paint 0/6, draw 2/6; y8-limited: decode 0/6, copy 3/6, upload 0/6, paint 0/6, draw 2/6; y10-limited: decode 4/6, copy 4/6, upload 0/6, paint 0/6, draw 4/6

paired by round against y8-full, ms a frame; 'shown' = outside the A/A's paired range in every round:
- decode y8-full-again: -0.191 -0.031 +0.054 +0.004 +0.073 -0.263; outside 0 above, 0 below; not shown
- decode y8-limited: -0.638 -0.157 -0.036 -0.143 -0.351 -0.208; outside 0 above, 2 below; not shown
- decode y10-limited: -0.106 +0.944 +0.317 +0.193 +0.493 -0.075; outside 4 above, 0 below; not shown
- copy y8-full-again: -0.155 +0.224 +0.036 -0.165 -0.028 -0.233; outside 0 above, 0 below; not shown
- copy y8-limited: +0.151 -0.101 +0.155 -0.111 -0.044 +0.103; outside 0 above, 0 below; not shown
- copy y10-limited: +0.227 +0.993 +0.159 -0.174 +0.345 -0.048; outside 3 above, 0 below; not shown
- upload y8-full-again: +0.000 +0.000 +0.000 +0.000 +0.000 +0.000; outside 0 above, 0 below; not shown
- upload y8-limited: +0.000 +0.000 +0.000 +0.000 +0.000 +0.000; outside 0 above, 0 below; not shown
- upload y10-limited: +0.000 +0.000 +0.000 +0.000 +0.000 +0.000; outside 0 above, 0 below; not shown
- paint y8-full-again: +0.000 +0.000 +0.000 +0.000 +0.000 +0.000; outside 0 above, 0 below; not shown
- paint y8-limited: +0.000 +0.000 +0.000 +0.000 +0.000 +0.000; outside 0 above, 0 below; not shown
- paint y10-limited: +0.000 +0.000 +0.000 +0.000 +0.000 +0.000; outside 0 above, 0 below; not shown
- draw y8-full-again: -0.171 +0.037 -0.001 -0.033 +0.003 -0.122; outside 0 above, 0 below; not shown
- draw y8-limited: -0.264 -0.034 +0.105 -0.030 -0.030 +0.110; outside 2 above, 1 below; not shown
- draw y10-limited: -0.244 +0.370 +0.111 -0.031 +0.196 +0.087; outside 4 above, 1 below; not shown

against y8-full, median of the rounds (A/A first): y8-full-again: decode +0.025, copy -0.080, upload +0.000, paint +0.000, draw -0.024; y8-limited: decode -0.150, copy +0.006, upload +0.000, paint +0.000, draw +0.037; y10-limited: decode +0.299, copy +0.150, upload +0.000, paint +0.000, draw +0.099

| ramp form | path | round | format | distinct levels | levels off (level -> shown) |
| --- | --- | --- | --- | --- | --- |
| y10-limited-desc | draw | 0 | BGRX | 220 | 1->0, 2->1, 3->2, 4->3, 8->7, 9->8, ... (124) |
| y10-limited-desc | draw | 1 | BGRX | 220 | 1->0, 2->1, 3->2, 4->3, 8->7, 9->8, ... (124) |
| y10-limited-desc | element | 0 |  | 220 | 1->0, 2->1, 3->2, 4->3, 8->7, 9->8, ... (124) |
| y10-limited-desc | element | 1 |  | 220 | 1->0, 2->1, 3->2, 4->3, 8->7, 9->8, ... (124) |
| y10-limited-desc | planes | 0 | BGRX | 220 | 1->0, 2->1, 3->2, 4->3, 8->7, 9->8, ... (124) |
| y10-limited-desc | planes | 1 | BGRX | 220 | 1->0, 2->1, 3->2, 4->3, 8->7, 9->8, ... (124) |
| y10-limited-desc | rgba | 0 | BGRX | 220 | 1->0, 2->1, 3->2, 4->3, 8->7, 9->8, ... (124) |
| y10-limited-desc | rgba | 1 | BGRX | 220 | 1->0, 2->1, 3->2, 4->3, 8->7, 9->8, ... (124) |
| y8-full-desc | draw | 0 | BGRX | 220 | 1->0, 2->0, 3->0, 4->0, 5->0, 6->0, ... (248) |
| y8-full-desc | draw | 1 | BGRX | 220 | 1->0, 2->0, 3->0, 4->0, 5->0, 6->0, ... (248) |
| y8-full-desc | element | 0 |  | 220 | 1->0, 2->0, 3->0, 4->0, 5->0, 6->0, ... (248) |
| y8-full-desc | element | 1 |  | 220 | 1->0, 2->0, 3->0, 4->0, 5->0, 6->0, ... (248) |
| y8-full-desc | planes | 0 | BGRX | 220 | 1->0, 2->0, 3->0, 4->0, 5->0, 6->0, ... (248) |
| y8-full-desc | planes | 1 | BGRX | 220 | 1->0, 2->0, 3->0, 4->0, 5->0, 6->0, ... (248) |
| y8-full-desc | rgba | 0 | BGRX | 220 | 1->0, 2->0, 3->0, 4->0, 5->0, 6->0, ... (248) |
| y8-full-desc | rgba | 1 | BGRX | 220 | 1->0, 2->0, 3->0, 4->0, 5->0, 6->0, ... (248) |
| y8-limited-desc | draw | 0 | BGRX | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |
| y8-limited-desc | draw | 1 | BGRX | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |
| y8-limited-desc | element | 0 |  | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |
| y8-limited-desc | element | 1 |  | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |
| y8-limited-desc | planes | 0 | BGRX | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |
| y8-limited-desc | planes | 1 | BGRX | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |
| y8-limited-desc | rgba | 0 | BGRX | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |
| y8-limited-desc | rgba | 1 | BGRX | 220 | 4->3, 11->10, 18->17, 25->24, 32->31, 39->38, ... (36) |

