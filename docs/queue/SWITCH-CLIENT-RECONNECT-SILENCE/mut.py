"""Mutants of client/native/src/redial.rs against the native reconnect test. usage: mut.py REPO WHICH
twice: a forced change dials twice; up: an opened session does not restart the silence (SWITCH-CLIENT-LOADED-SILENCE's)."""
import sys
p, which = sys.argv[1] + '/client/native/src/redial.rs', sys.argv[2]
s = open(p).read()
subs = {
 "twice": ('''        if let Ok(path) = route(self.dialer.server, None) {
            self.dial(path, why);''', '''        if let Ok(path) = route(self.dialer.server, None) {
            self.dial(path.clone(), why);
            self.dial(path, why);'''),
 "up": ('''                *self.heard.lock().expect("heard") = Instant::now();
                self.unsent = re_asks(&self.owed, self.fill).into();
                let now = Instant::now();
                self.owed.iter_mut().for_each(|(_, at)| *at = now);''', '''                self.unsent = re_asks(&self.owed, self.fill).into();'''),
}
a, b = subs[which]; assert s.count(a) == 1, which
open(p, 'w').write(s.replace(a, b))
