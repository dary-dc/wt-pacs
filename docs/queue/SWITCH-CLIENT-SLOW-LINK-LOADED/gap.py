"""Patches lab/switch-client to print, for the slow-link test only (the one with a 2 s pace), for each silence change, SGAP: the silence's length (quiet_us), the main loop's
wait since its previous 10 ms tick (tick_gap_us) and the read rows queued unprocessed (pending); and, for the slow-link
relay, RELAYGAP: each wait over 250 ms between its datagrams to the client while more were queued, with the queue it then held. In us.
usage: gap.py REPO"""
import sys
p = sys.argv[1] + '/lab/switch-client/src/run.rs'
s = open(p).read()
def sub(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)
sub('''    tokio::pin!(deadline);
    loop {''', '''    tokio::pin!(deadline);
    let mut last_tick = Instant::now();
    loop {''')
sub('''            _ = tick.tick() => {
                let since = run.rows.start.elapsed();''', '''            _ = tick.tick() => {
                let tick_gap = last_tick.elapsed();
                last_tick = Instant::now();
                let since = run.rows.start.elapsed();''')
sub('''                if args.trigger == Trigger::Stall && run.owed() && silent {
''', '''                if args.trigger == Trigger::Stall && run.owed() && silent {
                    if args.pace_ms == 2000 { eprintln!("SGAP quiet_us={} tick_gap_us={} pending={}", run.quiet_since.elapsed().as_micros(), tick_gap.as_micros(), events.len()); }
''')
sub('''            let mut pace = tokio::time::interval(Duration::from_millis(1));''', '''            let mut pace = tokio::time::interval(Duration::from_millis(1));
            let mut sent: Option<Instant> = None;''')
sub('''                        if let (Some(to), Some(datagram)) = (client, queue.pop_front()) {
                            let _ = near.send_to(&datagram, to).await;''', '''                        if let (Some(to), Some(datagram)) = (client, queue.pop_front()) {
                            if let Some(g) = sent.map(|s| s.elapsed()).filter(|g| slow && *g > Duration::from_millis(250)) {
                                eprintln!("RELAYGAP {} queue={}", g.as_micros(), queue.len());
                            }
                            sent = (!queue.is_empty()).then(Instant::now);
                            let _ = near.send_to(&datagram, to).await;''')
open(p, 'w').write(s)
