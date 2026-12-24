# BY-HAND-NO-INNER-REVIEW (2026-12-24)

Blind (§Reviews, code): the reviewing session wrote none of BY-HAND-NO-INNER (its `by:` is another session's).
Read: `claude/host-by-hand` 3911c6233..f5435574f (PR 758, draft into `claude/deploy-from-zero`), the brief and its plan,
the raw rows `docs/queue/BY-HAND-NO-INNER/`, the CI runs by the API.

## The brief, item by item

| brief | at f5435574f |
| --- | --- |
| starts only once `claude/release-v0` holds PR 772 and `image.yml` published at that commit | 8d8f81d40 is in `claude/release-v0` (its first parent holds 0017a976d "PR 772, visit reports with no hop"); `image.yml` run 51487382791 at 8d8f81d40 success |
| `INNER` and its setting line go | gone from `deploy/`, `.github/`; remains only in the dated 12-23 section of `server-alone.md` (m4) |
| `page()`: `HTTP_LISTEN="$LISTEN ssl"`, `TLS_LISTEN` the `$H2` and certificate lines alone, no `INNER` sed | as written |
| step 1: port 4433 alone; names add `visit_report_body` | `ss … ":4433\s"`; `upstream +visit_report_body\b` added, and "`upstream`" in *Worked if* |
| step 6 and §What the proof ran say one listen | step 6 "one `listen` line is `LISTEN ssl`"; §What the proof ran names the host's 8765 a report must never reach |
| §A host whose nginx another program manages | "no port and no hop", `H2` empty without the module (m2) |
| `by-hand.yml`: `NEW` 8d8f81d40, `inner` out, ARM64 keeps the host's `127.0.0.1:8765` | as written, with an access log there counted by `hops()`; `unkept()` added for the way back to `OLD` |

Nothing outside the brief changed: four files (the page, the workflow, `server-alone.md`'s new section, one word of `docs/lines/release.md`).

## The claims, rerun from the rows

* Runs read by the API: 51508124300 at fe4a9c5ea red on the three x86-64 jobs (as the result says, the proof's own count);
  51508537986 at 58a49f944 and 51509238668 at f5435574f, all four jobs success each.
* From the raw rows of 51508537986, *recomputed*: back on `OLD`, a team's report answered 404 (reports 0), 502, 200 (ARM64,
  "the host's 8765 answered 1 hop(s)"), 502; every other report 204 (404 with reports 0), 0 hops; the rendered site's
  only `listen` is `443 ssl`; `docker stop` to `healthy` 4.2, 4.2, 4.2, 4.2, 4.2, 4.2, 4.2, 4.3 s (two updates × four runners);
  Chromium "every frame complete, exact and drawn" over WT and WS on the two browser runners; `before.txt` = `after.txt`.
* Mutants, each one commit on fe4a9c5ea plus the same `hops()` fix: `-listen` (3dc3ece7f) sets `HTTP_LISTEN=127.0.0.1:8765`
  and the old `TLS_LISTEN`, ARM64 only: green (run 51508562333); `-receiver` (ed175bd53) `NEW` = f893d7743, whose
  `visit-report.conf` still has `proxy_pass http://127.0.0.1:8765/visit-report-kept`, x86-64 1.24.0 only: red at the first
  team's report's `grep -x 204` (run 51508566901, log line 1093). Both as claimed. The `hops()` counter is shown alive by the
  ARM64 way back's 1 hop; no run has a hop under `NEW`, as the change predicts.
* On the merge of f5435574f onto `claude/deploy-from-zero` (scratch, 653c318a2): `scripts/comment_budget.sh` ok, every line
  doc under 12 288 bytes, the page's `session` block parses (`bash -n`), the workflow parses as YAML. `scripts/gate.sh --quick
  --no-browser` stops at its prerequisites here (no `transport_wasm_bg.wasm`; not built, per the procedure's step 6), log
  `gate.log` beside this file; `gate.yml` does not run on this branch.

The simpler form: none found. The page is now shorter than before (one setting, one listen, one sed fewer); `hops()` and
`unkept()` are the least the brief's checks need.

## Findings

No blocker, no major. Minors, wording only, for the gathering row:

* **m1** `deploy/BY-HAND.md` §Update: "A `NEW` or a way back before 8d8f81d40 keeps no report: its receiver hops to
  `127.0.0.1:8765`, which this page no longer listens on." True only where nothing else listens there: on the ARM64 runner the
  host's own 8765 answered 200 and received the report (*measured*, 1 hop). Say the report goes to whatever listens on the
  host's `127.0.0.1:8765`, or none. Reached only against the settings line's "8d8f81d40 or later".
* **m2** §A host whose nginx another program manages: `H2` stays empty also on nginx before 1.25.1 with the module (the page's
  own line 100, and the 1.24.0 runners), not only "where that program's nginx has no HTTP/2 module".
* **m3** The proof installs `OLD` d38be878b, which the settings line now rules out for `COMMIT`; the evidence's *Limits* say so
  ("the proof's `OLD`, installed by this page"). Nothing to change unless the page wants the sentence too.
* **m4** `server-alone.md` §The series' metadata, a log reopen and the inner port (2026-12-23) still describes `INNER` as the
  page's setting with no pointer to §The reports with no hop (2026-12-24); the model is a corrected-in-place line.

Ready to merge: `claude/host-by-hand`, f5435574f (into `claude/deploy-from-zero`, PR 758). Not merged here (the row's output).
