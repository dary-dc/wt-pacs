import subprocess,sys
F='/tmp/wt-cand/server/src/transport/bounded_classify.rs'
orig=open(F).read()
M=[
("bound > to >=","self.round_lost as f64 > self.round_in_flight","self.round_lost as f64 >= self.round_in_flight"),
("no bound","&& !self.round_over_bound()",""),
("bound 3 %","LOSS_THRESH: f64 = 0.02","LOSS_THRESH: f64 = 0.03"),
("count not reset","            self.round_lost = 0;\n        }\n    }\n\n    fn met","        }\n    }\n\n    fn met"),
("any ack ends round","self.round_start.is_none_or(|start| sent >= start)","true"),
("fixed 10 ms q*","(min_rtt / 8).max(Duration::from_millis(4))","Duration::from_millis(10)"),
("<= at q*","self.rtt_latest < self.min_rtt","self.rtt_latest <= self.min_rtt"),
("persistent may skip","if !persistent && lost_bytes","if lost_bytes"),
("CE may skip","!persistent && lost_bytes > 0 &&","!persistent &&"),
("skip before sample","!self.min_rtt.is_zero() && ",""),
("losses not counted","self.round_lost += lost_bytes;",""),
("never skip","            return;\n        }\n        self.inner.on_congestion","        }\n        self.inner.on_congestion"),
("NEW: no 4 ms floor","(min_rtt / 8).max(Duration::from_millis(4))","min_rtt / 8"),
("NEW: q* = min/4","(min_rtt / 8)","(min_rtt / 4)"),
("NEW: count after the decision","        self.round_lost += lost_bytes;\n        if !persistent && lost_bytes > 0 && self.met_no_queue() && !self.round_over_bound() {\n            return;\n        }","        if !persistent && lost_bytes > 0 && self.met_no_queue() && !self.round_over_bound() {\n            self.round_lost += lost_bytes;\n            return;\n        }\n        self.round_lost += lost_bytes;"),
("NEW: in-flight not taken at round start","            self.round_in_flight = in_flight;\n",""),
("NEW: sent > start","sent >= start","sent > start"),
("NEW: on_ack not noted","        self.note_ack(now, sent, rtt.min());\n",""),
("NEW: on_end_acks not noted","        self.note_end_acks(now, in_flight);\n",""),
("NEW: on_ack not forwarded","        self.inner.on_ack(now, sent, bytes, app_limited, rtt);\n",""),
("NEW: clone_box resets round_lost","            round_lost: self.round_lost,\n        })","            round_lost: 0,\n        })"),
]
try:
  for name,a,b in M:
    assert orig.count(a)==1,(name,orig.count(a))
    open(F,'w').write(orig.replace(a,b))
    r=subprocess.run(['cargo','test','--features','lab-levers','-q','--lib','--','bounded_classify','tuning::'],cwd='/tmp/wt-cand/server',capture_output=True,text=True)
    out=r.stdout+r.stderr
    fails=sorted({l.strip().split('::')[-1] for l in out.splitlines() if l.startswith('    ') and '::tests::' in l and ' ' not in l.strip()})
    st='caught' if r.returncode!=0 else 'SURVIVED'
    if r.returncode!=0 and not fails: st='build error' if 'error[' in out else 'caught?'
    print(f"{name} | {st} | {' '.join(fails)}",flush=True)
finally:
  open(F,'w').write(orig)
