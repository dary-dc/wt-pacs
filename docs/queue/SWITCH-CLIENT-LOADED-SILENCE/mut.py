import sys
p, which = sys.argv[1], sys.argv[2]
s = open(p).read()
subs = {
 "dialling": ('self.quiet_since().filter(|_| self.session.is_some()).map(', 'self.quiet_since().map('),
 "up": ('''                *self.heard.lock().expect("heard") = Instant::now();
                self.unsent = re_asks(&self.owed, self.fill).into();
                let now = Instant::now();
                self.owed.iter_mut().for_each(|(_, at)| *at = now);''', '''                self.unsent = re_asks(&self.owed, self.fill).into();'''),
 "never": ('                    self.redial("silence");\n', ''),
}
a, b = subs[which]; assert s.count(a) == 1, which
open(p, 'w').write(s.replace(a, b))
