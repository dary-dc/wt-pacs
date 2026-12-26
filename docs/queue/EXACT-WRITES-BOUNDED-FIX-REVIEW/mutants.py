import sys
p='/tmp/wt-fix/server/src/transport/link.rs'
s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1, a
    s=s.replace(a,b)
m=sys.argv[1]
room='''                while media.exact_writes.try_join_next().is_some() {}
                media.exact_writes.len() < ASKS_AHEAD'''
if m=='removed':
    r(room, '''                while media.exact_writes.try_join_next().is_some() {}
                true''')
elif m=='acks':
    r(room, '''                while media.acks.try_join_next().is_some() {}
                media.acks.len() < ASKS_AHEAD''')
    r('let writes = if idx >= n { &mut self.exact_writes } else { &mut self.acks };','let writes = &mut self.acks; let _ = n;')
    r("Self::Quic { media, .. } if !media.exact_writes.is_empty() => {\n                media.exact_writes.join_next().await;",
      "Self::Quic { media, .. } if !media.acks.is_empty() => {\n                media.acks.join_next().await;")
elif m=='insend':
    r(room, '''                while media.exact_writes.try_join_next().is_some() {}
                true''')
    r('            let writes = if idx >= n {','            while idx >= n && self.exact_writes.len() >= ASKS_AHEAD {\n                self.exact_writes.join_next().await;\n            }\n            let writes = if idx >= n {')
open(p,'w').write(s)
