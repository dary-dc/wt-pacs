//! W and L beside quinn's own controllers: a pretend link and receiver, quinn-proto 0.11.19's Cubic and BBR,
//! its pacer, its app-limited rule (`connection/mod.rs` 947) and its loss thresholds. An order and a size, never a
//! reader's time. Run: `cargo test --release --no-default-features --lib wsim -- --nocapture`.
use super::{pacing::Pacer, paths::RttEstimator};
use crate::congestion::{BbrConfig, Controller, ControllerFactory, CubicConfig};
use std::cmp::Reverse;
use std::collections::{BTreeMap, BinaryHeap, HashMap, VecDeque};
use std::sync::Arc;
use std::time::{Duration, Instant};

const MTU: u64 = 1200;
const PIECE: u64 = 54 * MTU; // about 64 KB: quinn frees a piece once it is acknowledged whole
const NS: f64 = 1e9;

#[derive(Clone, Copy)]
struct Phase {
    until_s: f64,
    rate_mbit: f64,
    quiet: bool,
}

#[derive(Clone)]
struct Cfg {
    name: String,
    cc: &'static str,
    w: u64,
    l: u64,
    f: u64,
    m_ms: f64,
    b: u64,
    a_ms: f64,
    ack_every: u64,
    ack_batch_ms: f64,
    ack_spread_us: f64,
    sessions: usize,
    phases: Vec<Phase>,
}

enum Ev {
    Arrive { s: usize, pn: u64 },
    AckTimer { s: usize, gen: u64 },
    AckAt { s: usize, pns: Vec<u64>, delay: u64 },
    Wake { s: usize },
    Depart,
}

struct Sent {
    t: u64,
    piece: u64,
}

#[derive(Default, Clone)]
struct Stats {
    delivered: u64,
    queue_ns: Vec<u64>,
    sent: u64,
    dropped: u64,
    acks: u64,
    acks_app_limited: u64,
    cwnd_max: u64,
    cwnd_end: u64,
    under_way_sum: f64,
    under_way_n: u64,
    bbr_mode_end: String,
    bbr_full_end: bool,
    bbr_bw_end: u64,
    bbr_gain_bdp_end: u64,
    bbr_ack_height_end: u64,
    bbr_ack_height_max: u64,
}

struct Sender {
    cc: Box<dyn Controller>,
    rtt: RttEstimator,
    pacer: Pacer,
    sent: BTreeMap<u64, Sent>,
    next_pn: u64,
    largest_acked: Option<u64>,
    in_flight: u64,
    unsent: VecDeque<(u64, u64)>,
    unsent_bytes: u64,
    buffered: u64,
    piece_size: HashMap<u64, u64>,
    piece_acked: HashMap<u64, u64>,
    next_piece: u64,
    frame_left: u64,
    app_limited: bool,
    wake_at: Option<u64>,
    last_ack: u64,
    bbr_modes: Vec<(u64, String)>,
    bbr_held_at: Option<(u64, String)>,
    // receiver
    rx_pending: Vec<u64>,
    rx_count: u64,
    rx_gen: u64,
    rx_largest_at: u64,
    rx_out: u64,
    rx_out_n: u64,
    stats: Vec<Stats>,
}

struct Sim {
    cfg: Cfg,
    t0: Instant,
    now: u64,
    heap: BinaryHeap<Reverse<(u64, u64)>>,
    evs: HashMap<u64, Ev>,
    seq: u64,
    link_busy: bool,
    link_q: VecDeque<(usize, u64, u64)>,
    link_q_bytes: u64,
    senders: Vec<Sender>,
}

impl Sim {
    fn new(cfg: Cfg) -> Self {
        let t0 = Instant::now();
        let senders = (0..cfg.sessions)
            .map(|_| {
                let cc: Box<dyn Controller> = match cfg.cc {
                    "cubic" => Arc::new(CubicConfig::default()).build(t0, MTU as u16),
                    "bbr-bound" => Box::new(super::wsim_bound::LossBound::new(t0, MTU as u16, false, false)),
                    "bbr-bound-d" => Box::new(super::wsim_bound::LossBound::new(t0, MTU as u16, true, false)),
                    "bbr-bound-da" => Box::new(super::wsim_bound::LossBound::new(t0, MTU as u16, true, true)),
                    _ => Arc::new(BbrConfig::default()).build(t0, MTU as u16),
                };
                let init_rtt = Duration::from_millis(333);
                let pacer = Pacer::new(init_rtt, cc.initial_window(), MTU as u16, t0);
                Sender {
                    cc,
                    rtt: RttEstimator::new(init_rtt),
                    pacer,
                    sent: BTreeMap::new(),
                    next_pn: 0,
                    largest_acked: None,
                    in_flight: 0,
                    unsent: VecDeque::new(),
                    unsent_bytes: 0,
                    buffered: 0,
                    piece_size: HashMap::new(),
                    piece_acked: HashMap::new(),
                    next_piece: 0,
                    frame_left: 0,
                    app_limited: false,
                    wake_at: None,
                    last_ack: 0,
                    bbr_modes: Vec::new(),
                    bbr_held_at: None,
                    rx_pending: Vec::new(),
                    rx_count: 0,
                    rx_gen: 0,
                    rx_largest_at: 0,
                    rx_out: 0,
                    rx_out_n: 0,
                    stats: vec![Stats::default(); cfg.phases.len()],
                }
            })
            .collect();
        Self { cfg, t0, now: 0, heap: BinaryHeap::new(), evs: HashMap::new(), seq: 0, link_busy: false, link_q: VecDeque::new(), link_q_bytes: 0, senders }
    }

    fn at(&mut self, t: u64, ev: Ev) {
        self.seq += 1;
        self.heap.push(Reverse((t, self.seq)));
        self.evs.insert(self.seq, ev);
    }

    fn inst(&self, t: u64) -> Instant {
        self.t0 + Duration::from_nanos(t)
    }

    fn phase(&self) -> usize {
        let s = self.now as f64 / NS;
        self.cfg.phases.iter().position(|p| s < p.until_s).unwrap_or(self.cfg.phases.len() - 1)
    }

    fn half_rtt(&self) -> u64 {
        (self.cfg.m_ms * 1e6 / 2.0) as u64
    }

    fn write(&mut self, s: usize) {
        let quiet = self.cfg.phases[self.phase()].quiet;
        let (w, l, f) = (self.cfg.w, self.cfg.l, self.cfg.f);
        let x = &mut self.senders[s];
        loop {
            if x.frame_left == 0 {
                if quiet || x.unsent_bytes >= l {
                    return;
                }
                x.frame_left = f;
            }
            let size = PIECE.min(x.frame_left);
            if x.buffered + size > w {
                return;
            }
            let id = x.next_piece;
            x.next_piece += 1;
            x.piece_size.insert(id, size);
            x.unsent.push_back((id, size));
            x.unsent_bytes += size;
            x.buffered += size;
            x.frame_left -= size;
        }
    }

    fn send(&mut self, s: usize) {
        let now = self.now;
        let ni = self.inst(now);
        let ph = self.phase();
        let rate = self.cfg.phases[ph].rate_mbit * 1e6 / 8.0;
        let b = self.cfg.b;
        let mut blocked = false;
        loop {
            let x = &mut self.senders[s];
            let Some(&(piece, left)) = x.unsent.front() else { break };
            let cwnd = x.cc.window();
            if x.in_flight + MTU >= cwnd {
                blocked = true;
                break;
            }
            if let Some(t) = x.pacer.delay(x.rtt.get(), MTU, MTU as u16, cwnd, ni) {
                let tn = t.duration_since(self.t0).as_nanos() as u64;
                blocked = true;
                if x.wake_at.map_or(true, |w| w > tn || w <= now) {
                    x.wake_at = Some(tn);
                    self.at(tn.max(now + 1), Ev::Wake { s });
                }
                break;
            }
            let x = &mut self.senders[s];
            if left <= MTU {
                x.unsent.pop_front();
            } else {
                x.unsent.front_mut().unwrap().1 -= MTU;
            }
            x.unsent_bytes -= MTU.min(left);
            let pn = x.next_pn;
            x.next_pn += 1;
            x.sent.insert(pn, Sent { t: now, piece });
            x.in_flight += MTU;
            x.pacer.on_transmit(MTU as u16);
            x.cc.on_sent(ni, MTU, pn);
            x.stats[ph].sent += 1;
            if self.link_q_bytes + MTU > b {
                x.stats[ph].dropped += 1;
                continue;
            }
            self.link_q.push_back((s, pn, now));
            self.link_q_bytes += MTU;
            if !self.link_busy {
                self.link_busy = true;
                self.at(now + (MTU as f64 * NS / rate) as u64, Ev::Depart);
            }
        }
        let x = &mut self.senders[s];
        x.app_limited = !blocked;
    }

    fn depart(&mut self) {
        let (s, pn, queued) = self.link_q.pop_front().unwrap();
        self.link_q_bytes -= MTU;
        let now = self.now;
        let ph = self.phase();
        self.senders[s].stats[ph].queue_ns.push(now - queued);
        let t = now + self.half_rtt();
        self.at(t, Ev::Arrive { s, pn });
        if self.link_q.is_empty() {
            self.link_busy = false;
        } else {
            let rate = self.cfg.phases[ph].rate_mbit * 1e6 / 8.0;
            self.at(now + (MTU as f64 * NS / rate) as u64, Ev::Depart);
        }
    }

    fn arrive(&mut self, s: usize, pn: u64) {
        let ph = self.phase();
        let (every, a) = (self.cfg.ack_every, (self.cfg.a_ms * 1e6) as u64);
        let now = self.now;
        let x = &mut self.senders[s];
        x.stats[ph].delivered += MTU;
        x.rx_pending.push(pn);
        x.rx_count += 1;
        x.rx_largest_at = now;
        if x.rx_count % every == 0 {
            self.emit_ack(s);
        } else {
            x.rx_gen += 1;
            let gen = x.rx_gen;
            self.at(now + a, Ev::AckTimer { s, gen });
        }
    }

    fn emit_ack(&mut self, s: usize) {
        let now = self.now;
        let batch = (self.cfg.ack_batch_ms * 1e6) as u64;
        let out = if batch > 0 { now.div_ceil(batch) * batch } else { now };
        let spread = (self.cfg.ack_spread_us * 1e3) as u64;
        let half = self.half_rtt();
        let x = &mut self.senders[s];
        if x.rx_pending.is_empty() {
            return;
        }
        // a bunch's frames leave `spread` apart, not at one instant
        x.rx_out_n = if x.rx_out == out { x.rx_out_n + 1 } else { 0 };
        x.rx_out = out;
        let out = out + x.rx_out_n * spread;
        x.rx_gen += 1;
        let pns = std::mem::take(&mut x.rx_pending);
        let delay = out - x.rx_largest_at;
        self.at(out + half, Ev::AckAt { s, pns, delay });
    }

    fn ack(&mut self, s: usize, pns: Vec<u64>, delay: u64) {
        let now = self.now;
        let ni = self.inst(now);
        let ph = self.phase();
        let quiet = self.cfg.phases[ph].quiet;
        let x = &mut self.senders[s];
        x.last_ack = now;
        let largest = *pns.iter().max().unwrap();
        if let Some(p) = x.sent.get(&largest) {
            if x.largest_acked.map_or(true, |l| largest > l) {
                x.rtt.update(Duration::from_nanos(delay), Duration::from_nanos(now - p.t));
            }
        }
        x.largest_acked = Some(x.largest_acked.map_or(largest, |l| l.max(largest)));
        for pn in pns {
            let Some(p) = x.sent.remove(&pn) else { continue };
            x.in_flight -= MTU;
            x.cc.on_ack(ni, self.t0 + Duration::from_nanos(p.t), MTU, x.app_limited, &x.rtt);
            x.stats[ph].acks += 1;
            x.stats[ph].acks_app_limited += x.app_limited as u64;
            let acked = x.piece_acked.entry(p.piece).or_insert(0);
            *acked += MTU;
            if *acked >= x.piece_size[&p.piece] {
                x.buffered -= x.piece_size[&p.piece];
                x.piece_acked.remove(&p.piece);
            }
        }
        x.cc.on_end_acks(ni, x.in_flight, x.app_limited, x.largest_acked);
        if let Some(b) = x.cc.bbr_state() {
            let mode = format!("{}{}", b.mode, if b.full { "+" } else { "" });
            if x.bbr_modes.last().map_or(true, |m| m.1 != mode) {
                x.bbr_modes.push((now, mode.clone()));
            }
            if x.bbr_held_at.is_none() && x.app_limited && !quiet {
                x.bbr_held_at = Some((now, mode.clone()));
            }
            let st = &mut x.stats[ph];
            (st.bbr_mode_end, st.bbr_full_end, st.bbr_bw_end, st.bbr_gain_bdp_end, st.bbr_ack_height_end) = (b.mode, b.full, b.bw, b.gain_bdp, b.ack_height);
            st.bbr_ack_height_max = st.bbr_ack_height_max.max(b.ack_height);
        }
        let la = x.largest_acked.unwrap();
        let thresh = (x.rtt.get().max(Duration::from_nanos(1)).as_nanos() as u64) * 9 / 8;
        let mut lost = Vec::new();
        for (&pn, p) in x.sent.range(..la) {
            if la >= pn + 3 || p.t + thresh <= now {
                lost.push((pn, p.t, p.piece));
            } else {
                break;
            }
        }
        if let Some(&(_, t_last, _)) = lost.last() {
            for &(pn, _, piece) in lost.iter().rev() {
                x.sent.remove(&pn);
                x.in_flight -= MTU;
                x.unsent.push_front((piece, MTU));
                x.unsent_bytes += MTU;
            }
            x.cc.on_congestion_event(ni, self.t0 + Duration::from_nanos(t_last), false, MTU * lost.len() as u64);
        }
        let st = &mut x.stats[ph];
        st.cwnd_max = st.cwnd_max.max(x.cc.window());
        st.cwnd_end = x.cc.window();
        st.under_way_sum += x.buffered as f64;
        st.under_way_n += 1;
        self.write(s);
        self.send(s);
    }

    fn pto(&mut self, s: usize) {
        let now = self.now;
        let x = &mut self.senders[s];
        let pto = (x.rtt.pto_base() + Duration::from_millis(25)).as_nanos() as u64 * 2;
        if x.in_flight == 0 || now < x.last_ack + pto {
            return;
        }
        let old: Vec<(u64, u64)> = x.sent.iter().filter(|(_, p)| p.t + pto <= now).map(|(&pn, p)| (pn, p.piece)).collect();
        for &(pn, piece) in old.iter().rev() {
            x.sent.remove(&pn);
            x.in_flight -= MTU;
            x.unsent.push_front((piece, MTU));
            x.unsent_bytes += MTU;
        }
        x.last_ack = now;
        self.send(s);
    }

    fn run(&mut self) {
        let end = (self.cfg.phases.last().unwrap().until_s * NS) as u64;
        let mut next_tick = 0;
        self.at(0, Ev::Wake { s: 0 });
        while let Some(Reverse((t, id))) = self.heap.pop() {
            if t > end {
                break;
            }
            self.now = t;
            if t >= next_tick {
                // the server's loop also wakes at phase changes and every millisecond
                next_tick = t + 1_000_000;
                if std::env::var("WSIM_TRACE").is_ok() && t % 250_000_000 < 1_000_000 {
                    let x = &self.senders[0];
                    let m = x.cc.metrics();
                    eprintln!("t={:.2} cwnd={} pace_bbr_mbit={:.1} srtt_ms={:.1} min_ms={:.1} inflight={} q={} buffered={} al={}", t as f64 / NS, m.congestion_window, m.pacing_rate.unwrap_or(0) as f64 / 1e6, x.rtt.get().as_secs_f64()*1e3, x.rtt.min().as_secs_f64()*1e3, x.in_flight, self.link_q_bytes, x.buffered, x.app_limited);
                }
                for s in 0..self.senders.len() {
                    self.pto(s);
                    self.write(s);
                    self.send(s);
                }
            }
            match self.evs.remove(&id).unwrap() {
                Ev::Arrive { s, pn } => self.arrive(s, pn),
                Ev::AckTimer { s, gen } => {
                    if self.senders[s].rx_gen == gen {
                        self.emit_ack(s)
                    }
                }
                Ev::AckAt { s, pns, delay } => self.ack(s, pns, delay),
                Ev::Depart => self.depart(),
                Ev::Wake { s } => {
                    self.senders[s].wake_at = None;
                    self.send(s)
                }
            }
            if self.heap.is_empty() {
                self.at(next_tick, Ev::Wake { s: 0 });
            }
        }
    }

    fn report(&self) {
        let c = &self.cfg;
        for (si, x) in self.senders.iter().enumerate() {
            let mut start = 0.0;
            for (i, p) in c.phases.iter().enumerate() {
                let st = &x.stats[i];
                let dur = p.until_s - start;
                let cap = p.rate_mbit * 1e6 / 8.0 * dur;
                let mut q = st.queue_ns.clone();
                q.sort_unstable();
                let pct = |f: f64| if q.is_empty() { 0.0 } else { q[((q.len() - 1) as f64 * f) as usize] as f64 / 1e6 };
                let mean = if q.is_empty() { 0.0 } else { q.iter().sum::<u64>() as f64 / q.len() as f64 / 1e6 };
                println!(
                    "{}\t{}\t{}\ts{}\tph{}\t{:.0}-{:.0}s\t{}\tuse={:.3}\tq_mean_ms={:.0}\tq_p90_ms={:.0}\tloss={:.4}\tapp_limited={:.2}\tcwnd_max_kB={}\tcwnd_end_kB={}\tunder_way_kB={:.0}",
                    c.name,
                    c.cc,
                    if c.w == u64::MAX { "none".to_string() } else { format!("{}", c.w) },
                    si,
                    i,
                    start,
                    p.until_s,
                    if p.quiet { "quiet".to_string() } else { format!("{}Mbit", p.rate_mbit) },
                    st.delivered as f64 / cap,
                    mean,
                    pct(0.9),
                    st.dropped as f64 / st.sent.max(1) as f64,
                    st.acks_app_limited as f64 / st.acks.max(1) as f64,
                    st.cwnd_max / 1000,
                    st.cwnd_end / 1000,
                    st.under_way_sum / st.under_way_n.max(1) as f64 / 1000.0,
                );
                if std::env::var("WSIM_MODES").is_ok() && c.cc.starts_with("bbr") {
                    // `+` marks is_at_full_bandwidth; held = the first acknowledgement application-limited outside a quiet phase
                    let span = |t: u64| (start * NS) as u64 <= t && t < (p.until_s * NS) as u64;
                    let changes: Vec<String> = x.bbr_modes.iter().filter(|m| span(m.0)).map(|m| format!("{:.2}:{}", m.0 as f64 / NS, m.1)).collect();
                    let held = match &x.bbr_held_at {
                        Some((t, m)) if span(*t) => format!("{:.2}:{}", *t as f64 / NS, m),
                        _ => "-".to_string(),
                    };
                    println!(
                        "modes\t{}\tbbr\t{}\ts{}\tph{}\tmode_end={}{}\tbw_Mbit={:.1}\tgain_bdp_kB={}\tack_height_end_kB={}\tack_height_max_kB={}\tcwnd_end_kB={}\tfirst_held={}\tchanges={}",
                        c.name,
                        if c.w == u64::MAX { "none".to_string() } else { format!("{}", c.w) },
                        si,
                        i,
                        st.bbr_mode_end,
                        if st.bbr_full_end { "+" } else { "" },
                        st.bbr_bw_end as f64 * 8.0 / 1e6,
                        st.bbr_gain_bdp_end / 1000,
                        st.bbr_ack_height_end / 1000,
                        st.bbr_ack_height_max / 1000,
                        st.cwnd_end / 1000,
                        held,
                        if changes.is_empty() { "-".to_string() } else { changes.join(",") },
                    );
                }
                start = p.until_s;
            }
        }
    }
}

fn links() -> Vec<(&'static str, f64, f64, u64)> {
    // name, Mbit/s, shortest round trip ms, network queue bytes
    vec![
        ("slow-deep", 5.0, 40.0, 2_000_000),
        ("slow-shallow", 5.0, 40.0, 64_000),
        ("mid-deep", 20.0, 40.0, 1_812_500),
        ("mid-short", 20.0, 40.0, 250_000),
        ("c725", 103.0, 26.0, 9_334_000),
        ("far", 103.0, 150.0, 1_287_500),
        ("near-short", 103.0, 26.0, 1_287_500),
        ("fast", 309.0, 52.0, 1_931_000),
    ]
}

fn phases(r: f64) -> Vec<Phase> {
    vec![
        Phase { until_s: 10.0, rate_mbit: r, quiet: false },
        Phase { until_s: 15.0, rate_mbit: r / 4.0, quiet: false },
        Phase { until_s: 20.0, rate_mbit: r, quiet: false },
        Phase { until_s: 25.0, rate_mbit: r, quiet: true },
        Phase { until_s: 30.0, rate_mbit: r, quiet: false },
    ]
}

fn base(name: &str, cc: &'static str, w: u64, r: f64, m: f64, b: u64) -> Cfg {
    Cfg {
        name: name.to_string(),
        cc,
        w,
        l: 64_000,
        f: 1_639_200,
        m_ms: m,
        b,
        a_ms: 25.0,
        ack_every: 2,
        ack_batch_ms: 0.0,
        ack_spread_us: 0.0,
        sessions: 1,
        phases: phases(r),
    }
}

const WS: [u64; 4] = [2 << 20, 4 << 20, 10_000_000, u64::MAX];

#[test]
fn wsim_regions() {
    for (name, r, m, b) in links() {
        for cc in ["cubic", "bbr"] {
            for w in WS {
                let mut sim = Sim::new(base(name, cc, w, r, m, b));
                sim.run();
                sim.report();
            }
        }
    }
}

#[test]
fn wsim_trace() {
    let Ok(spec) = std::env::var("WSIM_TRACE") else { return };
    let v: Vec<&str> = spec.split(',').collect();
    let (name, r, m, b) = links().into_iter().find(|l| l.0 == v[0]).unwrap();
    let w = if v[2] == "none" { u64::MAX } else { v[2].parse().unwrap() };
    let cc = if v[1] == "cubic" { "cubic" } else { "bbr" };
    let mut sim = Sim::new(base(name, cc, w, r, m, b));
    sim.run();
    sim.report();
}

#[test]
fn wsim_late_acks() {
    for (name, r, m, b) in links().into_iter().filter(|l| ["mid-short", "c725", "far"].contains(&l.0)) {
        for cc in ["cubic", "bbr"] {
            for w in WS {
                for (tag, every, batch, spread) in [
                    ("thin10", 10, 0.0, 0.0),
                    ("radio20", 2, 20.0, 0.0),
                    ("bunch2", 2, 2.0, 10.0),
                    ("bunch20", 2, 20.0, 10.0),
                ] {
                    let mut c = base(&format!("{name}-{tag}"), cc, w, r, m, b);
                    c.ack_every = every;
                    c.ack_batch_ms = batch;
                    c.ack_spread_us = spread;
                    c.phases.truncate(1);
                    let mut sim = Sim::new(c);
                    sim.run();
                    sim.report();
                }
            }
        }
    }
}

#[test]
fn wsim_two_sessions() {
    for (name, r, m, b) in links().into_iter().filter(|l| ["slow-deep", "mid-short", "c725"].contains(&l.0)) {
        for cc in ["cubic", "bbr"] {
            for w in WS {
                let mut c = base(&format!("{name}-two"), cc, w, r, m, b);
                c.sessions = 2;
                c.phases.truncate(1);
                let mut sim = Sim::new(c);
                sim.run();
                sim.report();
            }
        }
    }
}

/// The relay's r40 and r150 (20 Mbit/s, 40 and 150 ms, 170 packets of this model's 1 200 B) and c725 as a deep control:
/// Startup's first two seconds apart from the ten after, for BBR, the server's bound, the bound by delivered bytes, and
/// that bound regrown one packet a clean round.
#[test]
fn wsim_short_queue() {
    let links = [("r40", 20.0, 40.0, 170 * MTU), ("r150", 20.0, 150.0, 170 * MTU), ("c725", 103.0, 26.0, 9_334_000)];
    for (name, r, m, b) in links {
        for f in [1_639_200, 50_000] {
            for cc in ["bbr", "bbr-bound", "bbr-bound-d", "bbr-bound-da"] {
                let mut c = base(&format!("{name}-f{}", f / 1000), cc, 6 << 20, r, m, b);
                c.f = f;
                c.phases = vec![
                    Phase { until_s: 2.0, rate_mbit: r, quiet: false },
                    Phase { until_s: 12.0, rate_mbit: r, quiet: false },
                ];
                let mut sim = Sim::new(c);
                sim.run();
                sim.report();
            }
        }
    }
}

/// The same controllers when the rate falls to a quarter for 5 s and comes back: what a bound set low costs afterwards.
#[test]
fn wsim_short_queue_rate_change() {
    let links = [("r40", 20.0, 40.0, 170 * MTU), ("r150", 20.0, 150.0, 170 * MTU), ("c725", 103.0, 26.0, 9_334_000)];
    for (name, r, m, b) in links {
        for cc in ["bbr", "bbr-bound", "bbr-bound-d", "bbr-bound-da"] {
            let mut c = base(&format!("{name}-fall"), cc, 6 << 20, r, m, b);
            c.phases = vec![
                Phase { until_s: 10.0, rate_mbit: r, quiet: false },
                Phase { until_s: 15.0, rate_mbit: r / 4.0, quiet: false },
                Phase { until_s: 20.0, rate_mbit: r, quiet: false },
            ];
            let mut sim = Sim::new(c);
            sim.run();
            sim.report();
        }
    }
}
