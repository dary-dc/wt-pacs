"""The verdicts of PRs opened or updated since 12-25 07:00 UTC, by hand from cmp.json and the status files; class, why, next (whose)."""
G13 = 'inside gather 13'
APP = 'app'
V = {}
for n in (844, 883, 890, 898, 902, 903, 905, 911, 913, 914, 915, 916, 917, 918, 919, 921, 922, 924, 927, 930, 932, 935,
          939, 941, 946, 950, 955, 958, 960, 962, 963, 964, 965, 969, 972, 973, 975, 979, 985, 986, 987, 988, 991, 992, 994):
    V[n] = (G13, 'head an ancestor of f85ee6319', 'closes once 999 is merged')
V[999] = ('waiting', 'gather 13 itself; ready to merge f85ee6319 (RELEASE-GATHER-13-FIX-REVIEW)', "the owner's merge, after 972, 975, 994")
GATHER_14 = 'inside gather 14 (1044, ready c955fdc5c, RELEASE-GATHER-14-REVIEW)'
for n in (998, 1020, 1025, 1026, 1029, 1030, 1032, 1034, 1035, 1036, 1037):
    V[n] = ('waiting', f'{GATHER_14}; head an ancestor of c955fdc5c', 'close once 1044 is merged (by hand: 998 alone is into release-v0)')
V[1044] = ('waiting', 'gather 14 itself, on gather 13; ready c955fdc5c (RELEASE-GATHER-14-REVIEW)', "the owner's merge, after 999")
V[1019] = ('waiting', 'theory page `cubic-on-a-deep-queue.md`, into gather 13; ready a5ae4a590 (CUBIC-ON-A-DEEP-QUEUE-FIX-REVIEW); 1045 stacks on it', 'a gather row (the coordinator; none names it yet)')
V[1043] = ('waiting', 'a switch during a resume dial, into gather 13; ready e1729cad9 (CHANGE-DURING-RESUME-DIAL-REVIEW); 1048 stacks on it', 'with 1048, then a gather row (the coordinator; none names it yet)')
V[1048] = ('waiting', 'an overtaken dial changes nothing (F1 of CHANGE-DURING-RESUME-DIAL-REVIEW); review queued', 'OVERTAKEN-DIAL-NO-EFFECTS-REVIEW')
V[1045] = ('waiting', 'the capped cubic-restart trial, protocol pushed; stacked on 1019', 'CUBIC-QUEUE-CAP-BUILD (running), then its run')
V[1046] = ('waiting', 'seven tests (TEST-GAPS-2); review running', 'TEST-GAPS-2-REVIEW')
V[1047] = ('waiting', 'three study pages (524, 794, 876), twelve left out; ready e1958e29d (STUDY-PAGES-GATHER-REVIEW)', "the owner's merge, after 999")
V[1021] = ('waiting', 'the deploy candidate `release-next` 1a5f52324 + wording; ready to deploy (DEPLOY-CANDIDATE-REVIEW); holds 959', 'DEPLOY-READY, then the owner')
V[1028] = ('waiting', 'into `release-next`: BY-HAND.md fixes; no review row', 'a review row; with 1021')
V[1039] = ('waiting', 'the list in the product, off; fix done, its review queued', 'LIST-IN-THE-PRODUCT-BRANCH-FIX-REVIEW, DEPLOY-WITH-LIST')
V[1041] = ('waiting', 'lab: the list under cubic-restart; fix ready 25ae007c3, set 2 on the fixed tip landing', 'LIST-UNDER-CUBIC-ON-FIXED-TIP and its review')
V[959] = ('waiting', 'cubic-restart the default; ready 50aacdd88; carried in 1021', 'RELEASE-NEXT-WHOLE, then the owner')
V[1042] = ('waiting', 'native client: a redialled session asks only what is owed; review queued', 'NATIVE-REDIAL-ASKS-OWED-FIX-REVIEW')
V[1033] = ('lab only, kept', 'deploy-browsers: no new fault; no review row', 'none; close when DEPLOY-READY has read it')
V[936] = ('forgotten', 'ask-order tests and page, ready 65e9177d2; left out of gathers while under fix; page not cited', 'a gather row (the coordinator; RELEASE-GATHER-14 did not name it, none names it yet)')
V[886] = ('forgotten', 'lab: the switch test bound, no blocker, lab gate green; no gather names it; no reader gain', 'a gather row (the coordinator; RELEASE-GATHER-14 did not name it, none names it yet)')
V[876] = ('study the release cites not', 'what-the-tests-reach.md (cited by what-the-page-shows-on-failure.md) and five tests; no blocker', 'its tests: a gather row (the coordinator; none names them yet)')
ARM_Q = "the owner: ARM-DECODE-SIMD-FIX-REVIEW's question (Arm fast paths in the app routes' price); then the coordinator's gather row or archive on its branch, close"
CUT_Q = "the owner: NATIVE-CHANGE-ON-APPLE-SEND-ERROR-REVIEW's question (a cell that cuts mid-frame); then the coordinator's gather row"
STUDY_NEXT = {879: ARM_Q, 884: ARM_Q, 907: CUT_Q, 934: CUT_Q}
for n, page in ((879, 'arm-native-simd.md'), (884, 'arm-native-simd.md, its review fix'), (880, 'plan-parity.md'),
                (882, 'plan-parity.md, its review fix'), (897, 'the WKWebView paint steps'), (900, 'native-transport-arms.md'),
                (925, 'native-transport-arms.md §12 (B1 went to SWITCH-CLIENT-KEEP-ON-LOST)'), (907, 'native-change-on-apple.md'),
                (934, 'native-change-on-apple.md, its fix'), (967, 'rust-client-drain.md'), (982, 'asked-frame-under-cubic.md')):
    V[n] = ('study, kept on its branch', f'{page}; reviewed; not cited by the release', STUDY_NEXT.get(n, 'a gather row for reviewed studies the release does not cite (the coordinator; none names it yet)'))
for n in (891, 937, 951, 993, 1027, 1031, 1038):
    V[n] = ('study, kept on its branch', 'the list studies (list-bounded stack); reviewed', 'with the list: DEPLOY-WITH-LIST')
for n in (942, 980):
    V[n] = ('waiting', 'disk readers, stacked on 648; reviewed', 'with 648 (its runs)')
V[949] = ('replaced', 'by 945: RECONNECT-KEEPS-DEAD-WIFI-REVIEW kept 945 and superseded this branch', 'close')
for n in (945, 968, 976, 978):
    V[n] = ('waiting', 'switch-client reconnect stack (native first version); reviewed', "the native stack's route (owner, D10)")
V[1015] = ('waiting', 'Safari hold "not ours", fix done; stacked on 796', 'its fix review; with 796 (D2)')
V[1023] = ('waiting', 'Safari documented ways: one blocker left (SAFARI-PAINT-DOCUMENTED-WAYS-FIX-REVIEW); stacked on 796', 'SAFARI-PAINT-DOCUMENTED-WAYS-FIX-2 (running) and its review')
V[857] = ('study, kept on its branch', 'zero-rtt-server-cost.md, ready 6b0f1524d; code "not to be merged by itself"; page not cited', "the owner: 0-RTT in or out (ZERO-RTT-GATED's Result); out: archive on its branch, close")
V[870] = ('in the release', 'head an ancestor of release-v0 (via 877)', 'close')
for n in (871, 875, 878, 881, 885, 888, 889, 896, 901, 906, 909, 920, 923, 928, 929, 931, 938, 943, 947, 948, 952, 953, 956,
          957, 961, 966, 970, 971, 974, 977, 981, 983, 984, 989, 995, 996, 1000, 1001, 1002, 1003, 1004, 1005, 1006, 1007,
          1008, 1009, 1010, 1011, 1012, 1013, 1014, 1016, 1017, 1018, 1022, 1024, 1040):
    V[n] = (APP, 'for the app routes session', 'the app routes session')
PAGES = {397: 'docs/decode/mobile/ (the phone decode pages)', 420: 'docs/av1/vl-criterion.md', 497: 'docs/client/evidence/one-mode.md',
         519: 'docs/transport/link-ceiling.md', 524: 'docs/design/exact-behind-fill.md', 646: 'docs/client/evidence/idle-decoders.md',
         658: 'docs/transport/evidence/a-jump-during-a-fill.md, the-window-from-the-delivered-rate.md',
         753: 'docs/native/evidence/first-version.md', 777: 'docs/server/evidence/load-by-transport.md (777 holds 755)',
         762: 'docs/native/evidence/switch-cases.md, switches-how-often.md', 785: 'docs/transport/evidence/bbr-clock-at-start.md',
         794: 'docs/proposals/next-simplifications.md', 826: 'docs/design/protocol-metrics.md',
         876: 'docs/what-the-tests-reach.md', 945: 'docs/native/evidence/reconnect-after-a-loss.md'}
CARRIED_NEXT = {694: ('replaced', 'by #861, merged since (gather 8)', 'close'),
    405: ('carried', 'study kept on its branch; `codecs.md` cites `claude/reviews-2026-11-28:docs/decisions/exact-frame-layout.md`', 'the owner: archive on its branch (codecs.md cites it there), close'),
    408: ('carried', 'study kept on its branch (`codecs.md` §PRs)', 'the owner: archive on its branch, close'),
    409: ('carried', 'kept on its branch, carried by `claude/phone-run-2`', 'the owner: archive on its branch (its rows are on claude/phone-run-2), close'),
    436: ('carried', 'kept on its branch: merged into `claude/phone-run-2` by PHONE-ROUND-2-PREP', 'the owner: archive on its branch (merged into claude/phone-run-2), close'),
    526: ('carried', 'not adopted: element playback shelved (the owner, 12-15), kept on its branch (`codecs.md`)', 'the owner: archive on its branch, close')}
MERGED = {854, 861}  # closed and merged, by the REST API 2026-12-27 02:20 UTC
PAGES_CARRIED = {524, 794, 876}
# Carried keeps whose step names no one: who takes it.
STEP_OWNER = {388: 'the coordinator', 389: 'the coordinator', 505: "the coordinator, after the owner's D2", 513: 'the coordinator',
              522: 'the coordinator', 648: 'the coordinator', 702: 'the owner', 732: 'the owner', 754: 'the owner',
              764: 'the coordinator', 767: 'the coordinator', 809: 'the coordinator', 856: 'the coordinator'}
