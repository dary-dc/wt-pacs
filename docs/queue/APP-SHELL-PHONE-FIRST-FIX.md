state: done
started: 2026-12-24 21:26 UTC
heartbeat: 2026-12-24 21:28 UTC
by: DMNcJ5og
outputs: claude/work-ledger 9dddac821 (page corrected); no PR

## Resume

2026-12-24 21:28 UTC: page corrected at ledger 9dddac821 (B1, m1, m2; Q1, Q2, P9 checked at source); next: line doc, then ledger.py done
2026-12-24 21:26 UTC: claimed. Next: the brief.

## Result

Page: docs/queue/APP-SHELL-PHONE-FIRST/page.md, corrected in place at ledger 9dddac821. Each correction is marked and dated next to the text it replaced, in the form of disk-access.md §2. Nothing was built or run.
Sources: Q1 (tauri-plugin-localhost 2.4.0, the on_request hook) and Q2 (tauri 2.13.1, register_uri_scheme_protocol) were found verbatim on docs.rs on 2026-12-24. m1's Capacitor line was found at BridgeWebViewClient.java line 23 on main and added as P9.
B1 closed: the answer, the Result's verdict and §2's Android line now say that, on reading, the plain WebViews and Tauri 2 are level for phones and Capacitor is third. The order between the first two is left to APP-SHELL-TAURI-ARM and to quic.md §5 item 1. In §1 the Android isolation and serving cells for Tauri quote Q1 and Q2. P3's caution is now named for both loopback servers.
§3: the header now comes from Q1's hook, with no protocol of ours. The refutation "set without code of ours" is gone, because it is already met on reading. A refutation by failure took its place.
m1: Capacitor serves by interception, which is Tauri's default path. Its third place is unchanged.
m2: the measured isolation was of the probe's appassets origin. Isolation of the loopback origin is marked not measured.
No line still says Tauri's documented mechanisms miss an Android step, apart from the two quotes marked "Before". No product branch was edited, so no line doc changed.
Scope: Tauri docs of 2026-11/12, wry 0.58.2, tauri 2.13.1, plugin 2.4.0, Capacitor v9 and main. Nothing ran on a phone.
In plain words: the first reading said Tauri could not do two steps Android needs. A review found the Tauri plugin that does both. On paper, Tauri and the plain web view are now tied for phones. The Tauri build row will settle which one leads, together with your choice of language for the network part on iPhones.
Owner's decision: none new.
