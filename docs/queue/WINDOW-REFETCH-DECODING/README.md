# WINDOW-REFETCH-DECODING: rows

* `cells.jsonl`: `docs/queue/WINDOW-REFETCH-DIAGNOSIS/run.sh` and `cell.mjs` unchanged, parent `8c72c59d5` against
  branch `2394ce25b`, ABBA, a fresh node per visit, SPECS `300 74 60 19:2|100 74 60 19:4|50 74 60 19:4|50 74 150 19:4`
  (dwell, ms per frame on the wire, decode ms, one-way ms : rounds), in that order; the row carries no decode ms, so
  the last 16 dwell-50 rows are the 150 ms decode.
* `cellv.mjs`: `cell.mjs` with each waited step, the backward pass's wire and the store at its start printed (the
  backward +0.11 s trace).
* `probe-m3.mjs`: the m3 probe (copy into `client/view/`), run on the tip and on the branch.
