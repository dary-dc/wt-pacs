import sys
src=open(sys.argv[2]).read()
m=sys.argv[1]
def rep(a,b):
    global src
    assert src.count(a)==1,(m,a); src=src.replace(a,b)
if m=="rebind":
    rep('println!("connected from {}", endpoint.local_addr()?);',
        'println!("connected from {}", endpoint.local_addr()?);\n    let e2 = endpoint.clone();\n    tokio::spawn(async move { tokio::time::sleep(Duration::from_millis(2500)).await; e2.rebind(std::net::UdpSocket::bind("0.0.0.0:0").unwrap()).unwrap(); });')
elif m=="bound":
    rep('matches!(self, Case::Stays | Case::Reconnects)','matches!(self, Case::Stays | Case::Reconnects | Case::Moves | Case::SilentKeepAlive)')
elif m=="nokeepalive":
    rep('transport(case == Case::SilentKeepAlive)','transport(false)')
elif m=="nopause":
    rep('Duration::from_secs(1)..Duration::from_secs(3)','Duration::from_secs(0)..Duration::from_secs(0)')
elif m=="keepaliveall":
    rep('transport(case == Case::SilentKeepAlive)','transport(case.client_silent())')
open(sys.argv[2],'w').write(src)
