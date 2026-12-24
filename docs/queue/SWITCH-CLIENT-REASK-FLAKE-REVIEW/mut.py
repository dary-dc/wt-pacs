import sys
p,which=sys.argv[1],sys.argv[2]; s=open(p).read()
subs={
 'errprint':[("while let Ok(n) = down.recv(&mut buf).await {\n","loop { let r = down.recv(&mut buf).await; if let Err(e) = &r { eprintln!(\"DOWN ERR {e:?}\"); break; } let n = r.unwrap();\n")],
 'm1':[("if self.args.mode == Mode::Reconnect && old_stays {","if self.args.mode == Mode::Reconnect && old_stays && false {")],
 'm2':[("""        tokio::spawn(async move {
            let session = wire::open(connecting, zero_rtt, conn, net).await;
            let _ = dialled.send(Dialled { conn, session });
        });""","""        {
            let session = wire::open(connecting, zero_rtt, conn, net).await;
            let _ = dialled.send(Dialled { conn, session });
        }""")],
 'm3':[("if i == 0 || first.elapsed() >= hold {","if true {")],
}[which]
for a,b in subs:
    assert s.count(a)==1,(which,a); s=s.replace(a,b)
open(p,'w').write(s)
