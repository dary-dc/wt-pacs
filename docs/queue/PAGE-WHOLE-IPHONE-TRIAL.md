state: started
started: 2026-12-26 07:16 UTC
heartbeat: 2026-12-26 08:04 UTC
by: ArATyjHw
outputs: claude/page-whole-iphone 611e3e8e1, draft PR 974

## Plan

Decided: whether `lab/loopback-relay` serves iOS as it is, and how many Swift lines the shell takes (estimate ~70,
page-kept-whole.md §4). Lab code only, on `claude/page-whole-iphone` from `claude/page-whole-android`.
Simplest first: (1) a C entry in the relay (`ios.rs`, `#[cfg(target_os = "ios")]`, start/network_changed/stop, the
same three calls as `android.rs`), built as a staticlib for the simulator; (2) a new `lab/page-whole/ios` Swift shell:
`WKURLSchemeHandler` serving the page from the bundle with the product's headers, the per-launch key in the relay's
query, `NWPathMonitor` calling network_changed; (3) a macOS workflow `page-whole-iphone.yml` (push to this branch
only, contents: read) building it for the simulator and running visits: fill exact, on-demand exact, UDP dropped
(the deadline then the server's WebSocket), the key-less mutant at the relay's door (403). Ruled out: the page
served on a loopback port (iOS serves in-process, §1). The simulator cannot show a real network change, suspension
or memory: listed as owed. Checked by the visits' exact flags and the mutant; the count table, estimate beside built.

## Resume

2026-12-26 08:04 UTC: counted run 51917097087 re-run: series ok, ios job running; line doc edited locally (not pushed); next: rows, results + counts, line doc, ledger done
2026-12-26 07:53 UTC: counted run 51917097087: series job failed (runner's clone of dav1d 403), failed jobs re-run; gate --quick --no-browser --parts lab,native OK (ledger gate.log); next: wait run, rows into lab/page-whole/rows/ios-51917097087, results + counts, line doc
2026-12-26 07:43 UTC: draft PR 974 into claude/page-whole-android; counted run 51917097087 at 611e3e8e1 running; gate lab,native running locally; next: wait run, rows, results + counts, line doc
2026-12-26 07:43 UTC: 611e3e8e1 pushed: setup rows lab/page-whole/rows/ios-setup-51914819378 (all checks pass, key mutant 403); counted run at 611e3e8e1 (3 rounds) running; found: return after 60 s pays a re-dial (QUIC timed out while suspended), same as Android's PAGE-WHOLE-RETURN-FIX; next: wait the counted run, rows into lab/page-whole/rows/ios-<run>, results + counts into the page, line doc, draft PR into claude/page-whole-android
2026-12-26 07:32 UTC: waiting on setup run 51914819378 at 53bf637f0; next: read it, fix, counted push
2026-12-26 07:22 UTC: 1cd548f7f pushed: protocol page docs/app/evidence/page-whole-iphone.md (before any counted run); setup run 51914819378 at 53bf637f0 running; next: read its jobs/logs, fix, then a counted push (no [setup]), rows into lab/page-whole/rows/ios-<run>, results + counts
2026-12-26 07:21 UTC: 53bf637f0 pushed: relay ios.rs C entry, lab/page-whole/ios (App.swift shell, Lab.swift visits, run.sh), workflow page-whole-iphone.yml; setup run on CI; next: read it (gh api actions/runs?branch=claude/page-whole-iphone), fix, write docs/app/evidence/page-whole-iphone.md protocol, push before the counted run
2026-12-26 07:16 UTC: claimed. Next: the brief.

## Result
