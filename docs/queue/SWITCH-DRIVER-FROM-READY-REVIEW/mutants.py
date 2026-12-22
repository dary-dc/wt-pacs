import subprocess, shutil, sys
p='lab/session-survival/switches.py'
orig=open(p).read()
M={
 'time from tab': ('time.sleep(max(0, ready + from_ready_s', 'time.sleep(max(0, opened + from_ready_s'),
 'time from seen': ('return seen - max(0, row["ready_seen_at"] - row["ready_at"]) / 1000','return seen'),
 'one offset all rounds': ('row.update(one_round(device, a, url, nonce, offsets[r]))','row.update(one_round(device, a, url, nonce, offsets[0]))'),
 'same draw every round': ('return [draw.randrange(pace_ms) for _ in range(rounds)]','return [random.Random(seed).randrange(pace_ms) for _ in range(rounds)]'),
 'offset dropped': ('from_ready_s = at_s + offset_ms / 1000','from_ready_s = at_s'),
 'setting never written': ('    device.set_always_on(value)\n','    pass\n'),
 'no read-back stop': ('    if got != value:\n','    if False:\n'),
 'no read per try': ('row[ALWAYS_ON] = device.always_on()','row[ALWAYS_ON] = a.mobile_data_always_on'),
 'stamp sign flipped': ('row["ready_seen_at"] - row["ready_at"]','row["ready_at"] - row["ready_seen_at"]'),
 'offset in s not ms': ('offset_ms / 1000','offset_ms / 100'),
 'row offset wrong': ('"offset_ms": offsets[r]}','"offset_ms": offsets[0]}'),
 'draw upper bound pace+1': ('draw.randrange(pace_ms)','draw.randrange(pace_ms + 1)'),
 'ready_from always page': ('row["ready_from"] = "seen"','row["ready_from"] = "page"'),
 'no clamp': ('max(0, row["ready_seen_at"] - row["ready_at"])','(row["ready_seen_at"] - row["ready_at"])'),
}
try:
  for k,(a,b) in M.items():
    assert orig.count(a)==1,(k,orig.count(a))
    open(p,'w').write(orig.replace(a,b))
    r=subprocess.run(['python3','-m','pytest','-q','-x','switches_test.py'],cwd='lab/session-survival',capture_output=True,text=True)
    print(('KILLED ' if r.returncode else 'SURVIVED ')+k)
finally:
  open(p,'w').write(orig)
