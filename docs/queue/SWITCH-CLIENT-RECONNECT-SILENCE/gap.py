"""Patches lab/switch-client's tests to print, for the native reconnect test, RGAP: its longest wait in us between
media rows (first_byte, half, last_byte) after conn=1's handshake, as the silence test's gap.py prints GAP."""
import sys
p = sys.argv[1] + '/lab/switch-client/src/run.rs'
s = open(p).read()
old = '''        assert_eq!(count(&rows, "dial", "conn=1"), 1, "{}", log(&rows));'''
new = '''        let t: Vec<u128> = rows[handshake..].iter().filter(|r| ["first_byte", "half", "last_byte"].contains(&&r.event[..])).map(|r| r.t).collect();
        eprintln!("RGAP {}", t.windows(2).map(|w| w[1].saturating_sub(w[0])).max().unwrap_or(0));
''' + old
assert s.count(old) == 1
open(p, 'w').write(s.replace(old, new))
