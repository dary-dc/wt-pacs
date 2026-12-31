"""Round trips between datacenters, from RIPE Atlas's public anchoring mesh pings (docs/transport/link-conditions.md §By where the server is).

Usage: atlas_rtt.py <out dir> <day YYYY-MM-DD> ; fetches one UTC day of the mesh ping results towards each target
anchor, from every live anchor in the reader countries, and prints per reader country and server place the median
over source anchors of each anchor's median `min` RTT (ms), its p10..p90 over anchors, and the share of pings lost.
"""
import json
import os
import statistics
import sys
import urllib.request
from datetime import datetime, timezone

API = "https://atlas.ripe.net/api/v2"
READERS = ["UY", "AR", "BR", "PY", "BO", "CL", "PE", "CO", "EC"]
PLACES = {
    "Montevideo": [3080, 4074],
    "Buenos Aires": [4784, 3816, 4327],
    "Sao Paulo": [2474, 1974, 1454, 1869],
    "Santiago": [3701, 4687, 2254, 1673],
    "Bogota": [2475, 4238],
    "Miami": [1519],
    "Ashburn": [3367, 1838, 4544],
    "Frankfurt": [4177, 2736, 1403],
    "Madrid": [2484, 1866],
}


def get(url, path):
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers={"User-Agent": "link-conditions"})
        with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as f:
            f.write(r.read())
    return json.load(open(path))


def anchors(out):
    found, url, page = [], f"{API}/anchors/?page_size=500", 0
    while url:
        page += 1
        d = get(url, f"{out}/anchors-{page}.json")
        found += d["results"]
        url = d["next"]
    return {a["id"]: a for a in found}


def measurement_id(out, anchor, kind):
    d = get(f"{API}/measurements/?target_ip={anchor['ip_v4']}&type=ping&status=2&page_size=50",
            f"{out}/mesh-{anchor['id']}.json")
    ids = [m["id"] for m in d["results"] if m["description"].startswith(f"Anchoring {kind} Measurement: Ping IPv4")]
    return ids[0] if ids else None


def probe_countries(out, ids):
    found = {}
    for n in range(0, len(ids), 200):
        chunk = ",".join(str(i) for i in ids[n:n + 200])
        d = get(f"{API}/probes/?id__in={chunk}&page_size=200", f"{out}/probes-{abs(hash(chunk))}.json")
        found.update({p["id"]: p["country_code"] for p in d["results"]})
    return found


def q(v, p):
    v = sorted(v)
    return v[min(int(p * len(v)), len(v) - 1)]


def report(per, down, places, readers, tsv):
    with open(tsv, "w") as f:
        f.write("reader\tplace\tsource_probe\ttarget_anchor\tresults\tmedian_min_ms\tsent\trcvd\n")
        for (rc, p, prb, i), a in sorted(per.items(), key=lambda kv: tuple(map(str, kv[0]))):
            med = f"{statistics.median(a['min']):.2f}" if a["min"] else ""
            f.write(f"{rc}\t{p}\t{prb}\t{i}\t{len(a['min'])}\t{med}\t{a['sent']}\t{a['rcvd']}\n")
    for c in readers:
        for place in places:
            accs = [a for (rc, p, _, i), a in per.items() if rc == c and p == place and i not in down and a["min"]]
            if not accs:
                print(f"{c:7s} {place:14s} not known")
                continue
            med = [statistics.median(a["min"]) for a in accs]
            lost = 1 - sum(a["rcvd"] for a in accs) / sum(a["sent"] for a in accs)
            print(f"{c:7s} {place:14s} {len(accs):5d} {statistics.median(med):7.1f} {q(med, 0.1):5.1f} {q(med, 0.9):5.1f}"
                  f" {lost:6.4f}")


def probes_to(out, every, start, day):
    """Ordinary probes (most on home lines) towards the South American places, from the anchors' probe measurements."""
    per = {}
    for place in ("Montevideo", "Buenos Aires", "Sao Paulo", "Santiago"):
        for i in PLACES[place]:
            m = measurement_id(out, every[i], "Probes")
            rows = get(f"{API}/measurements/{m}/results/?start={start}&stop={start + 86400}",
                       f"{out}/results-{m}-{day}.json") if m else []
            country = probe_countries(out, sorted({r["prb_id"] for r in rows}))
            for r in rows:
                acc = per.setdefault((country.get(r["prb_id"]), place, r["prb_id"], i), {"min": [], "sent": 0, "rcvd": 0})
                acc["sent"] += r["sent"]
                acc["rcvd"] += r["rcvd"]
                if r["min"] > 0:
                    acc["min"].append(r["min"])
    print("\nordinary probes (access included), towards the anchors' probe measurements")
    report(per, set(), ("Montevideo", "Buenos Aires", "Sao Paulo", "Santiago"), READERS, f"{out}/pairs-probes-{day}.tsv")


def main(out, day):
    os.makedirs(out, exist_ok=True)
    every = anchors(out)
    live = [a for a in every.values() if not a["is_disabled"]]
    src = {c: [a["probe"] for a in live if a["country"] == c] for c in READERS}
    probe_country = {a["probe"]: a["country"] for a in live}
    start = int(datetime.fromisoformat(day).replace(tzinfo=timezone.utc).timestamp())
    print(f"day {day}; source anchors " + " ".join(f"{c} {len(p)}" for c, p in src.items()))
    print("reader  place          pairs    median  p10   p90   lost")
    probes = ",".join(str(p) for ps in src.values() for p in ps)
    per = {}
    for place, ids in PLACES.items():
        for i in ids:
            m = measurement_id(out, every[i], "Mesh")
            if m is None:
                continue
            rows = get(f"{API}/measurements/{m}/results/?start={start}&stop={start + 86400}&probe_ids={probes}",
                       f"{out}/results-{m}-{day}.json")
            for r in rows:
                key = (probe_country[r["prb_id"]], place, r["prb_id"], i)
                acc = per.setdefault(key, {"min": [], "sent": 0, "rcvd": 0})
                acc["sent"] += r["sent"]
                acc["rcvd"] += r["rcvd"]
                if r["min"] > 0:
                    acc["min"].append(r["min"])
    down = {i for i in {k[3] for k in per} if sum(a["rcvd"] for k, a in per.items() if k[3] == i)
            < 0.5 * sum(a["sent"] for k, a in per.items() if k[3] == i)}
    print(f"target anchors not answering half their pings, left out: {sorted(down)}")
    report(per, down, PLACES, READERS, f"{out}/pairs-mesh-{day}.tsv")
    probes_to(out, every, start, day)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
