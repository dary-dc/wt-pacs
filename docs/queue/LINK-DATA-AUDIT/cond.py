"""Conditional figures: the idle and loaded RTT of the slowest tiles, the rate of the farthest (test-weighted)."""
import sys
import numpy as np
import pyarrow.parquet as pq
def wq(v, w, q):
    ok = ~np.isnan(v); v, w = v[ok], w[ok]; o = np.argsort(v); cum = np.cumsum(w[o]) / w.sum()
    return v[o][min(np.searchsorted(cum, q), len(v) - 1)]
for path in sys.argv[1:]:
    t = pq.read_table(path, columns=["avg_d_kbps", "avg_lat_ms", "avg_lat_down_ms", "tests"])
    d, i, l, w = (t.column(k).to_numpy(zero_copy_only=False).astype(float) for k in t.column_names)
    d /= 1000
    p10r, p90r, p90i = wq(d, w, .1), wq(d, w, .9), wq(i, w, .9)
    for label, m in (("rate <= p10 (%.1f)" % p10r, d <= p10r), ("rate >= p90 (%.1f)" % p90r, d >= p90r), ("idle >= p90 (%.0f)" % p90i, i >= p90i)):
        print(path.rsplit("/", 1)[-1][19:25], label, "| idle p50 %.0f p90 %.0f ms | loaded p50 %.0f ms | rate p50 %.1f Mbit/s" % (
            wq(i[m], w[m], .5), wq(i[m], w[m], .9), wq(l[m], w[m], .5), wq(d[m], w[m], .5)))
