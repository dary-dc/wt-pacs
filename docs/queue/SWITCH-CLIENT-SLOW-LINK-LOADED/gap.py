"""Patches lab/switch-client to print, for the slow-link test only (the one with a 2 s pace), for each silence change, SGAP: the silence's length (quiet_us), the main loop's
wait since its previous 10 ms tick (tick_gap_us) and the read rows queued unprocessed (pending); and, for the slow-link
relay, RELAYGAP: each wait over 250 ms between its datagrams to the client while more were queued, with the queue it then held. In us.
SGAP also prints the relay's datagrams sent to the client and still queued (sent, queued) and the client's datagrams
received (udp_rx, quinn's count): sent minus udp_rx were lost between the relay and the client, at the change.
SGAP and, at the slow-link test's end, FARDROPS also print the kernel's drops on the relay's socket from the server.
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
sub('''    async fn relay(server: SocketAddr, dark: Arc<AtomicBool>, slow: bool) -> SocketAddr {''', '''    pub static SENT: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0);
    pub static QUEUED: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0);
    async fn relay(server: SocketAddr, dark: Arc<AtomicBool>, slow: bool) -> SocketAddr {''')
sub('''                            sent = (!queue.is_empty()).then(Instant::now);''', '''                            sent = (!queue.is_empty()).then(Instant::now);
                            if slow { SENT.fetch_add(1, Ordering::Relaxed); QUEUED.store(queue.len() as u64, Ordering::Relaxed); }''')
sub('''                        if slow {
                            queue.push_back(datagram);''', '''                        if slow {
                            queue.push_back(datagram);
                            QUEUED.store(queue.len() as u64, Ordering::Relaxed);''')
sub('''events.len()); }''', '''events.len());
                        let st = run.session.connection.stats();
                        eprintln!("SLOSS sent={} queued={} udp_rx={}", tests::SENT.load(std::sync::atomic::Ordering::Relaxed), tests::QUEUED.load(std::sync::atomic::Ordering::Relaxed), st.udp_rx.datagrams); }''')
sub('''    async fn relay(server: SocketAddr, dark: Arc<AtomicBool>, slow: bool) -> SocketAddr {''', '''    pub static FAR_PORT: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0);
    pub fn far_drops() -> String {
        let port = format!("0100007F:{:04X} ", FAR_PORT.load(Ordering::Relaxed));
        std::fs::read_to_string("/proc/net/udp").unwrap().lines().find(|l| l.contains(&port)).map_or("?".into(), |l| l.split_whitespace().last().unwrap().to_string())
    }
    async fn relay(server: SocketAddr, dark: Arc<AtomicBool>, slow: bool) -> SocketAddr {''')
sub('''        far.connect(server).unwrap();
        let (to_relay''', '''        far.connect(server).unwrap();
        if slow { FAR_PORT.store(far.local_addr().unwrap().port() as u64, Ordering::Relaxed); }
        let (to_relay''')
sub('''st.udp_rx.datagrams); }''', '''st.udp_rx.datagrams);
                        eprintln!("SFAR far_drops={}", tests::far_drops()); }''')
sub('''        let rows = rows_of(2, 1 << 20, &flags, Then::Slow).await;
''', '''        let rows = rows_of(2, 1 << 20, &flags, Then::Slow).await;
        eprintln!("FARDROPS {}", far_drops());
''')
open(p, 'w').write(s)
