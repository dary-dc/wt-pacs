state: done
started: 2026-12-03 08:27 UTC
heartbeat: 2026-12-03 08:30 UTC
by: iNLgWGnt
outputs: docs/queue/LARGE-PREVIEW-THEORY/notes.md, model.py, model.out on claude/work-ledger; docs/lines/client.md §Open 2
## Resume
Done. No PR and no review row: the brief allows findings in the status file, nothing is built, and Amendment 8 holds
merges into claude/eval-release while RELEASE-REVIEW runs. A later page in docs/design/ may lift notes.md.
## Result
1. One mechanism (theory): the preview of the whole is the window's keep part reaching the end, share x B <= G x T
   (T ~30 s); decoding follows the reader. Every single DBT volume previews whole at every profile's middle goodput.
2. Multi-gigabyte, once coded: the largest open DBT volume (1.44 GB as stored) is ~182 MB exact, ~39 MB view (derived
   at dbts_b1's ratios); multi-gigabyte means a study (8.45 GB study: ~807 MB exact) or a long clip.
3. Which preview, by the reader's pace (9.4 slices/s, bursts 25): below ~35 Mbit/s nothing keeps pace, V (fewest
   bytes); above ~116 (186 on 13.6 Mpx frames) R meets bursts and V's phone decode does not (21, 13 slices/s,
   derived/theory); between, both meet 9.4/s. Where R does not apply, V. Frame size, not length, moves the answer.
4. Waste (derived): a single volume's preview is 23-49 MB, whole or window. 4 GB: 864 MB of V on open, 109 MB under
   the window at LTE, ~825 at 218 Mbit/s. R as built fetches the rest of every frame: 4 000 MB against 1 100 if the
   rest follows the 10 frames rested on. A study: preview the opened series only (~175 MB of V saved for 8 volumes).
5. Fixtures and limits: one measured series (dbts_b1: shares, decode on one phone and a 4-core stand-in); the large
   volume, study, 1 and 4 GB derived or assumed; level decode theory; goodputs from published capacity; a fluid model.
For the owner: a very large series needs no new machinery: the window we have sends the preview ahead of the reader,
all of it when the link carries it in about half a minute. The AV1 view suits slower links, the resolution preview fast
ones when the image is at least twice the screen. One change matters: the resolution preview fetches the rest of every
slice to make it exact, about 3 GB of a 4 GB series whether looked at or not; it should come only for slices the
reader stops on. All arithmetic on one measured series; the large public volumes test it next week.
Owner decisions (next week, none for Friday): R's rest follows the reader (rec. yes); a reach cap on the keep part
(rec. not yet); fetch and code LARGE-SERIES-FIND's top three (rec. yes).
