import sys
p=sys.argv[1]+'/lab/switch-client/src/run.rs'
s=open(p).read()
old='''        assert_eq!(count(&rows, "change", "silence"), 1, "{}", log(&rows));'''
new='''        let up = the(&rows, "handshake", "conn=1");
        let t: Vec<u128> = rows[up..].iter().filter(|r| ["first_byte", "half", "last_byte"].contains(&&r.event[..])).map(|r| r.t).collect();
        eprintln!("GAP {}", t.windows(2).map(|w| w[1].saturating_sub(w[0])).max().unwrap_or(0));
''' + old
assert old in s; open(p,'w').write(s.replace(old,new))
