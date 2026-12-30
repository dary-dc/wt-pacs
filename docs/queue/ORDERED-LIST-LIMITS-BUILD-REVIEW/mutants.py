import subprocess, sys
W='/tmp/claude-0/wt.Ebdh'
L=W+'/server/src/transport/link.rs'; T=W+'/server/src/transport/tuning.rs'; M=W+'/server/src/transport/list_model.rs'
muts=[
 ('M1 body whole under shallow', L, 'let piece = if shallow { PIECE } else { body.len().max(1) };', 'let piece = body.len().max(1);'),
 ('M2 no window under shallow', T, 'self.send_window.or(self.shallow_send_buffer.then_some(UNDER_WAY))', 'self.send_window'),
 ('M3 1 MiB pieces', T, 'pub const PIECE: usize = 64 * 1024;', 'pub const PIECE: usize = 1024 * 1024;'),
 ('M4 window 8 MiB', T, 'pub const UNDER_WAY: u64 = 2 * 1024 * 1024;', 'pub const UNDER_WAY: u64 = 8 * 1024 * 1024;'),
 ('M5 last partial piece dropped', L, 'body.slice(at..body.len().min(at + piece))', 'body.slice(at..(at + piece).min(body.len() / piece * piece).max(at))'),
 ('M6 pieces off the switch too', L, 'let piece = if shallow { PIECE } else { body.len().max(1) };', 'let piece = PIECE;'),
 ('M7 model: links past the window', M, '.min((send_window - PIECE as f64) / rtt)', ''),
 ('M8 model: window ignored on take', M, 'let take = left.min(self.window - self.under_way);', 'let take = *left;'),
]
only=sys.argv[1:] 
for name,f,a,b in muts:
    if only and name.split()[0] not in only: continue
    s=open(f).read(); assert s.count(a)==1,(name,s.count(a))
    open(f,'w').write(s.replace(a,b))
    try:
        r=subprocess.run(['timeout','900','cargo','test','-q','-p','series-server','--lib','--','transport::'],cwd=W,capture_output=True,text=True)
        out=r.stdout+r.stderr
        fails=[l for l in out.splitlines() if l.startswith('    transport::') or 'test result' in l or l.startswith('error')]
        print(name,'| exit',r.returncode,'|',' ; '.join(fails[:6]),flush=True)
    finally:
        open(f,'w').write(s)
