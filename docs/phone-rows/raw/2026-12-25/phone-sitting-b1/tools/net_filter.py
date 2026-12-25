"""phone_net.py's rows with nothing but what callback_times.py reads: no address, name or other app. net_filter.py IN > OUT"""
import json, re, sys
for l in open(sys.argv[1]):
    r = json.loads(l); line = r.get("line", "")
    if "NetworkCallbacks: {" in line or r.get("source") == "clock": pass
    elif "Switching to new default network" in line:
        used = line.split(" using ", 1)[-1]; n = re.search(r"network\{\d+\}", used) or re.search(r"network\{\d+\}", line)
        own = "default request" if "callbackRequest: 1 [" in line else "other request"
        r["line"] = f"{line[:line.index('Switching')]}Switching to new default network ({own}) using " + ("null" if used.strip().startswith("null") else n.group(0) if n else "?")
    elif r.get("source") == "ip" and line.startswith("Timestamp:"): pass
    elif r.get("source") == "ip" and re.match(r"Deleted \d+: wlan\S*\s+inet ", line): r["line"] = re.match(r"Deleted \d+: wlan\S*\s+inet ", line).group(0) + "removed"
    else: continue
    print(json.dumps(r))
