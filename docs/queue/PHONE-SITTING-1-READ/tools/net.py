import json, sys
rs = [json.loads(l) for l in open(sys.argv[1])]
ev = [(r["host_ms"] / 1000, r["line"]) for r in rs if r["source"] != "clock"]
ev.sort()
cycles = [t for t, l in ev if l == "Deleted wlan0 inet <address>"]
print(len(cycles), "Wi-Fi IPv4 removals")
out = []
for i, t0 in enumerate(cycles):
    end = cycles[i + 1] if i + 1 < len(cycles) else t0 + 200
    seg = [(round(t - t0, 2), l) for t, l in ev if t0 - 1 <= t < end - 1]
    first = lambda pat, after=-9: next((t for t, l in seg if pat in l and t >= after), None)
    rm_up = first("rmnet_data") if not None else None
    rm_up = next((t for t, l in seg if l.startswith("rmnet_data") and " inet " in l and t >= 0), None)
    wl_up = next((t for t, l in seg if l == "wlan0 inet <address>" and t > 0), None)
    rm_dn = next((t for t, l in seg if l.startswith("Deleted rmnet") and " inet " in l and t > 0), None)
    lostw = first("CALLBACK_LOST [", 0) 
    lost = [(t, l[-14:]) for t, l in seg if "CALLBACK_LOST" in l]
    sw = [t for t, l in seg if "Switching to new default" in l]
    print(f"{i:2d} at {t0:.1f} rmnet_v4_up {rm_up} wlan_v4_up {wl_up} rmnet_v4_down {rm_dn} back->rmdown {round(rm_dn-wl_up,2) if rm_dn and wl_up else None} lost {lost} default-switches {sw}")
print("summary over cycles (s from Wi-Fi's IPv4 removed)")
A = {"rm_up": [], "loss_default_last": [], "wl_up": [], "back_default_first": [], "rm_dn": [], "default_to_rmdn": [], "wlup_to_rmdn": []}
for i, t0 in enumerate(cycles):
    end = cycles[i + 1] if i + 1 < len(cycles) else t0 + 200
    seg = [(t - t0, l) for t, l in ev if t0 - 1 <= t < end - 1]
    rm_up = next(t for t, l in seg if l.startswith("rmnet_data") and " inet " in l and t >= 0)
    wl_up = next(t for t, l in seg if l == "wlan0 inet <address>" and t > 0)
    rm_dn = next(t for t, l in seg if l.startswith("Deleted rmnet") and " inet " in l and t > 0)
    sw = [t for t, l in seg if "Switching to new default" in l]
    A["rm_up"].append(rm_up); A["wl_up"].append(wl_up); A["rm_dn"].append(rm_dn)
    A["loss_default_last"].append(max(t for t in sw if t < 5)); b = min(t for t in sw if t > wl_up)
    A["back_default_first"].append(b); A["default_to_rmdn"].append(rm_dn - b); A["wlup_to_rmdn"].append(rm_dn - wl_up)
for k, v in A.items():
    print(k, "all", f"{min(v):.2f}-{max(v):.2f}", "cellS(1-20)", f"{min(v[1:]):.2f}-{max(v[1:]):.2f}", "step2", f"{v[0]:.2f}")
