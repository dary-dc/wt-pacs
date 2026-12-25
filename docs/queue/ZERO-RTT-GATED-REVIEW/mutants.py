import sys,re
m=sys.argv[1]; p='server/src/transport/server.rs'; s=open(p).read()
R={
 '1':[('    tls.max_early_data_size = u32::MAX;\n','')],
 '2':[('    let (send, mut recv) = connection.accept_bi().await.context("accept control bidi")?;\n    let session = QuicSession::Raw',
       '    let handshake = { let mut h = handshake.fuse(); (&mut h).await; h };\n    let (send, mut recv) = connection.accept_bi().await.context("accept control bidi")?;\n    let session = QuicSession::Raw')],
 '3':[('        Some(FodMsg::RequestFrame { .. } | FodMsg::StreamFrames { .. }) | None => Ok(msg),','        _ => Ok(msg),')],
 '4':[('                Some(_) => msg = msg.and_then(only_a_read),','                Some(_) => { msg = msg.and_then(only_a_read); handshake = None }')],
 '6':[('                Some(Some(_)) if connection.close_reason().is_none() => handshake = None,','                Some(Some(true)) => handshake = None,')],
}
if m=='5':
    c='server/Cargo.toml'; t=open(c).read(); t2=t.replace(', features = ["bloom"]',''); assert t2!=t; open(c,'w').write(t2); sys.exit()
for a,b in R[m]:
    assert s.count(a)==1,(m,a); s=s.replace(a,b)
open(p,'w').write(s)
