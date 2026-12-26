//! Telemetry builds only: any controller, its `metrics()` written once per batch of acknowledgements as a JSON
//! line to `$WTPACS_CC_TRACE`, and each congestion event to `$WTPACS_LOSS_TRACE`.
//! `docs/transport/transport-conclusions.md` §1: what BBR's clean cost is, and whether loss can be classed here.

use quinn_proto::RttEstimator;
use serde::Serialize;
use std::any::Any;
use std::collections::VecDeque;
use std::fs::{File, OpenOptions};
use std::io::{LineWriter, Write};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};
use wtransport::quinn::congestion::{Bbr, Controller, ControllerFactory, ControllerMetrics};

#[derive(Serialize)]
struct Row<'a> {
    conn: u64,
    t_us: u128,
    /// The wall clock, joining a row to the path rows' `unix_ms`.
    unix_ms: u128,
    window: u64,
    /// Bits per second, as quinn reports it.
    pacing: Option<u64>,
    in_flight: u64,
    delivered: u64,
    lost: u64,
    srtt_us: u128,
    min_rtt_us: u128,
    /// BBR's state machine; absent under any other controller.
    mode: Option<&'a str>,
    /// `now − sent` of the batch's last acknowledged packet; absent when the batch acknowledged none.
    rtt_latest_us: Option<u128>,
    /// Bytes in flight once that packet's send was made, itself included; absent when its send is not on record.
    in_flight_at_send: Option<u64>,
}

#[derive(Serialize)]
struct Loss {
    conn: u64,
    /// CLOCK_MONOTONIC, the clock `lab/scripts/link_impair.py --drop-log` writes.
    now_ns: i128,
    sent_ns: i128,
    /// `now − sent` of the last packet acknowledged before the event, ack delay included.
    rtt_latest_us: u128,
    srtt_us: u128,
    min_rtt_us: u128,
    persistent: bool,
    lost_bytes: u64,
    window_before: u64,
    window_after: u64,
}

type Sink = Arc<Mutex<LineWriter<File>>>;

/// An `Instant` as CLOCK_MONOTONIC nanoseconds, from one pair read together.
#[derive(Clone, Copy)]
struct Clock {
    at: Instant,
    ns: i128,
}

impl Clock {
    fn now() -> Self {
        let mut ts = libc::timespec { tv_sec: 0, tv_nsec: 0 };
        // SAFETY: `ts` is a valid, writable timespec for the call's duration.
        unsafe { libc::clock_gettime(libc::CLOCK_MONOTONIC, &mut ts) };
        Self { at: Instant::now(), ns: ts.tv_sec as i128 * 1_000_000_000 + ts.tv_nsec as i128 }
    }

    fn ns(&self, t: Instant) -> i128 {
        match t.checked_duration_since(self.at) {
            Some(d) => self.ns + d.as_nanos() as i128,
            None => self.ns - self.at.duration_since(t).as_nanos() as i128,
        }
    }
}

struct Traced {
    inner: Box<dyn Controller>,
    out: Option<Sink>,
    losses: Option<Sink>,
    clock: Clock,
    conn: u64,
    started: Instant,
    delivered: u64,
    lost: u64,
    srtt: Duration,
    min_rtt: Duration,
    rtt_latest: Duration,
    /// quinn's at the last batch's end, plus sends since, less losses since: `lab/phone/README.md` §Sitting C's facts.
    in_flight: u64,
    /// One entry per send time not yet acknowledged, oldest first: the bytes in flight after it.
    sends: VecDeque<(Instant, u64)>,
    call_bytes: u64,
    batch_last: Option<(Duration, Option<u64>)>,
}

impl Traced {
    fn write(&mut self, now: Instant, in_flight: u64) {
        let last = self.batch_last.take();
        let Some(out) = &self.out else { return };
        let bbr = self.inner.clone_box().into_any().downcast::<Bbr>().ok().map(|b| format!("{b:?}"));
        let mode = bbr.as_deref().and_then(|d| d.split("mode: ").nth(1)?.split(',').next());
        let m = self.inner.metrics();
        let row = Row {
            conn: self.conn,
            t_us: now.saturating_duration_since(self.started).as_micros(),
            unix_ms: SystemTime::now().duration_since(UNIX_EPOCH).map_or(0, |d| d.as_millis()),
            window: m.congestion_window,
            pacing: m.pacing_rate,
            in_flight,
            delivered: self.delivered,
            lost: self.lost,
            srtt_us: self.srtt.as_micros(),
            min_rtt_us: self.min_rtt.as_micros(),
            mode,
            rtt_latest_us: last.map(|(rtt, _)| rtt.as_micros()),
            in_flight_at_send: last.and_then(|(_, at_send)| at_send),
        };
        append(out, &row);
    }
}

impl Traced {
    /// `RttEstimator` cannot be built outside quinn, so this is the seam the tests drive.
    fn note_ack(&mut self, now: Instant, sent: Instant, bytes: u64, srtt: Duration, min_rtt: Duration) {
        self.delivered += bytes;
        self.srtt = srtt;
        self.min_rtt = min_rtt;
        self.rtt_latest = now.saturating_duration_since(sent);
        while self.sends.front().is_some_and(|&(t, _)| t < sent) {
            self.sends.pop_front();
        }
        let at_send = self.sends.front().filter(|&&(t, _)| t == sent).map(|&(_, b)| b);
        self.batch_last = Some((self.rtt_latest, at_send));
    }

    /// quinn passes the length of the send call's buffer so far, every packet of one call at one `now`:
    /// a length that grew at the same `now` is the same call's.
    fn note_sent(&mut self, now: Instant, call_len: u64) {
        let same_call = self.sends.back().is_some_and(|&(t, _)| t == now) && call_len > self.call_bytes;
        self.in_flight += if same_call { call_len - self.call_bytes } else { call_len };
        self.call_bytes = call_len;
        match self.sends.back_mut() {
            Some((t, b)) if *t == now => *b = self.in_flight,
            _ => self.sends.push_back((now, self.in_flight)),
        }
    }
}

fn append<T: Serialize>(sink: &Sink, row: &T) {
    let mut line = serde_json::to_vec(row).expect("a row serializes");
    line.push(b'\n');
    let _ = sink.lock().expect("trace lock").write_all(&line);
}

impl Controller for Traced {
    fn on_sent(&mut self, now: Instant, bytes: u64, last_packet_number: u64) {
        self.note_sent(now, bytes);
        self.inner.on_sent(now, bytes, last_packet_number);
    }

    fn on_ack(&mut self, now: Instant, sent: Instant, bytes: u64, app_limited: bool, rtt: &RttEstimator) {
        self.note_ack(now, sent, bytes, rtt.get(), rtt.min());
        self.inner.on_ack(now, sent, bytes, app_limited, rtt);
    }

    fn on_end_acks(&mut self, now: Instant, in_flight: u64, app_limited: bool, largest: Option<u64>) {
        self.inner.on_end_acks(now, in_flight, app_limited, largest);
        self.write(now, in_flight);
        self.in_flight = in_flight;
    }

    fn on_congestion_event(&mut self, now: Instant, sent: Instant, persistent: bool, lost_bytes: u64) {
        self.lost += lost_bytes;
        self.in_flight = self.in_flight.saturating_sub(lost_bytes);
        let window_before = self.inner.window();
        self.inner.on_congestion_event(now, sent, persistent, lost_bytes);
        if let Some(sink) = &self.losses {
            let row = Loss {
                conn: self.conn,
                now_ns: self.clock.ns(now),
                sent_ns: self.clock.ns(sent),
                rtt_latest_us: self.rtt_latest.as_micros(),
                srtt_us: self.srtt.as_micros(),
                min_rtt_us: self.min_rtt.as_micros(),
                persistent,
                lost_bytes,
                window_before,
                window_after: self.inner.window(),
            };
            append(sink, &row);
        }
    }

    fn on_mtu_update(&mut self, new_mtu: u16) {
        self.inner.on_mtu_update(new_mtu);
    }

    fn window(&self) -> u64 {
        self.inner.window()
    }

    fn metrics(&self) -> ControllerMetrics {
        self.inner.metrics()
    }

    fn clone_box(&self) -> Box<dyn Controller> {
        Box::new(Self {
            inner: self.inner.clone_box(),
            out: self.out.clone(),
            losses: self.losses.clone(),
            clock: self.clock,
            conn: self.conn,
            started: self.started,
            delivered: self.delivered,
            lost: self.lost,
            srtt: self.srtt,
            min_rtt: self.min_rtt,
            rtt_latest: self.rtt_latest,
            in_flight: self.in_flight,
            sends: self.sends.clone(),
            call_bytes: self.call_bytes,
            batch_last: self.batch_last,
        })
    }

    fn initial_window(&self) -> u64 {
        self.inner.initial_window()
    }

    fn into_any(self: Box<Self>) -> Box<dyn Any> {
        self
    }
}

struct TracedConfig {
    inner: Arc<dyn ControllerFactory + Send + Sync>,
    out: Option<Sink>,
    losses: Option<Sink>,
    clock: Clock,
    conns: AtomicU64,
}

impl ControllerFactory for TracedConfig {
    fn build(self: Arc<Self>, now: Instant, current_mtu: u16) -> Box<dyn Controller> {
        Box::new(Traced {
            inner: Arc::clone(&self.inner).build(now, current_mtu),
            out: self.out.clone(),
            losses: self.losses.clone(),
            clock: self.clock,
            conn: self.conns.fetch_add(1, Ordering::Relaxed),
            started: now,
            delivered: 0,
            lost: 0,
            srtt: Duration::ZERO,
            min_rtt: Duration::ZERO,
            rtt_latest: Duration::ZERO,
            in_flight: 0,
            sends: VecDeque::new(),
            call_bytes: 0,
            batch_last: None,
        })
    }
}

fn sink(var: &str) -> Option<Sink> {
    let path = std::env::var_os(var)?;
    let file = OpenOptions::new().create(true).append(true).open(&path).unwrap_or_else(|e| panic!("{var} opens: {e}"));
    Some(Arc::new(Mutex::new(LineWriter::new(file))))
}

/// `factory` unchanged unless `WTPACS_CC_TRACE` or `WTPACS_LOSS_TRACE` names a file to append to.
pub fn traced(factory: Arc<dyn ControllerFactory + Send + Sync>) -> Arc<dyn ControllerFactory + Send + Sync> {
    let (out, losses) = (sink("WTPACS_CC_TRACE"), sink("WTPACS_LOSS_TRACE"));
    if out.is_none() && losses.is_none() {
        return factory;
    }
    Arc::new(TracedConfig { inner: factory, out, losses, clock: Clock::now(), conns: AtomicU64::new(0) })
}

#[cfg(test)]
mod tests {
    use super::*;
    use wtransport::quinn::congestion::{BbrConfig, CubicConfig};

    /// A traced BBR writes one row per batch with the window an untraced one driven alike reports,
    /// and its mode: quinn's BBR enters ProbeRtt at its first batch, before it has an estimate.
    #[test]
    fn a_batch_writes_the_inner_window_and_mode() {
        let path = std::env::temp_dir().join(format!("cc-trace-{}.jsonl", std::process::id()));
        let _ = std::fs::remove_file(&path);
        let file = OpenOptions::new().create(true).append(true).open(&path).unwrap();
        let config = Arc::new(TracedConfig {
            inner: Arc::new(BbrConfig::default()),
            out: Some(Arc::new(Mutex::new(LineWriter::new(file)))),
            losses: None,
            clock: Clock::now(),
            conns: AtomicU64::new(0),
        });
        let now = Instant::now();
        let mut traced = config.build(now, 1200);
        let mut plain = Arc::new(BbrConfig::default()).build(now, 1200);
        for c in [&mut traced, &mut plain] {
            c.on_sent(now, 1200, 0);
            c.on_end_acks(now + Duration::from_millis(5), 1200, false, None);
        }
        assert_eq!(traced.window(), plain.window());
        let rows = std::fs::read_to_string(&path).unwrap();
        let row: serde_json::Value = serde_json::from_str(rows.lines().next().unwrap()).unwrap();
        assert_eq!(row["window"], plain.window());
        assert_eq!(row["mode"], "ProbeRtt");
        assert_eq!(row["t_us"], 5000);
        std::fs::remove_file(&path).unwrap();
    }

    /// A congestion event writes one loss row: its times on CLOCK_MONOTONIC, the round trip of the
    /// last packet acknowledged before it, and the window it cut from and to.
    #[test]
    fn a_congestion_event_writes_its_times_round_trip_and_cut() {
        let path = std::env::temp_dir().join(format!("loss-trace-{}.jsonl", std::process::id()));
        let _ = std::fs::remove_file(&path);
        let file = OpenOptions::new().create(true).append(true).open(&path).unwrap();
        let clock = Clock::now();
        let config = Arc::new(TracedConfig {
            inner: Arc::new(CubicConfig::default()),
            out: None,
            losses: Some(Arc::new(Mutex::new(LineWriter::new(file)))),
            clock,
            conns: AtomicU64::new(0),
        });
        let t0 = clock.at;
        let ms = Duration::from_millis;
        let mut traced = config.build(t0, 1200).into_any().downcast::<Traced>().unwrap();
        traced.on_sent(t0, 1200, 0);
        traced.note_ack(t0 + ms(47), t0 + ms(2), 1200, ms(40), ms(40));
        traced.on_end_acks(t0 + ms(47), 0, false, Some(0));
        let before = traced.window();
        traced.on_congestion_event(t0 + ms(50), t0 + ms(3), false, 1200);
        let rows = std::fs::read_to_string(&path).unwrap();
        assert_eq!(rows.lines().count(), 1);
        let row: serde_json::Value = serde_json::from_str(rows.lines().next().unwrap()).unwrap();
        assert_eq!(row["sent_ns"].as_i64().unwrap() as i128, clock.ns + 3_000_000);
        assert_eq!(row["now_ns"].as_i64().unwrap() as i128, clock.ns + 50_000_000);
        assert_eq!(row["rtt_latest_us"], 45_000);
        assert_eq!(row["window_before"], before);
        assert_eq!(row["window_after"], traced.window());
        assert!(traced.window() < before);
        std::fs::remove_file(&path).unwrap();
    }

    fn traced_cubic(out: Option<Sink>) -> Box<Traced> {
        let config = Arc::new(TracedConfig {
            inner: Arc::new(CubicConfig::default()),
            out,
            losses: None,
            clock: Clock::now(),
            conns: AtomicU64::new(0),
        });
        config.build(Instant::now(), 1200).into_any().downcast::<Traced>().unwrap()
    }

    fn sink_at(name: &str) -> (std::path::PathBuf, Sink) {
        let path = std::env::temp_dir().join(format!("{name}-{}.jsonl", std::process::id()));
        let _ = std::fs::remove_file(&path);
        let file = OpenOptions::new().create(true).append(true).open(&path).unwrap();
        (path, Arc::new(Mutex::new(LineWriter::new(file))))
    }

    /// A batch's row carries the round trip of its last acknowledged packet and the bytes in flight once
    /// that packet's send call was made; an earlier send never acknowledged is passed over; a batch
    /// that acknowledged nothing writes neither; and the row's wall clock is the host's.
    #[test]
    fn a_batch_writes_its_last_packets_round_trip_and_in_flight_at_send() {
        let (path, sink) = sink_at("cc-at-send");
        let mut traced = traced_cubic(Some(sink));
        let t0 = traced.started;
        let ms = Duration::from_millis;
        let before = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_millis();
        traced.on_sent(t0, 1200, 0);
        traced.on_sent(t0, 2400, 1);
        traced.on_sent(t0 + ms(1), 1200, 2);
        traced.note_ack(t0 + ms(41), t0 + ms(1), 1200, ms(40), ms(40));
        traced.on_end_acks(t0 + ms(41), 2400, false, Some(2));
        traced.on_end_acks(t0 + ms(42), 2400, false, Some(2));
        let rows: Vec<serde_json::Value> =
            std::fs::read_to_string(&path).unwrap().lines().map(|l| serde_json::from_str(l).unwrap()).collect();
        assert_eq!(rows[0]["rtt_latest_us"], 40_000);
        assert_eq!(rows[0]["in_flight_at_send"], 3600);
        assert!(rows[1]["rtt_latest_us"].is_null() && rows[1]["in_flight_at_send"].is_null());
        let unix_ms = rows[0]["unix_ms"].as_u64().unwrap() as u128;
        assert!(unix_ms >= before && unix_ms < before + 60_000);
        std::fs::remove_file(&path).unwrap();
    }

    /// Two send calls at one `now` add both calls' bytes, the second's length starting again from its own
    /// first packet; and quinn's in-flight at a batch's end, less what was lost, is where the count resumes.
    #[test]
    fn in_flight_at_send_adds_each_send_call_and_resumes_from_quinns_count() {
        let mut traced = traced_cubic(None);
        let t0 = traced.started;
        let ms = Duration::from_millis;
        traced.on_sent(t0, 1200, 0);
        traced.on_sent(t0, 2400, 1);
        traced.on_sent(t0, 1200, 2);
        traced.note_ack(t0 + ms(40), t0, 1200, ms(40), ms(40));
        assert_eq!(traced.batch_last.unwrap().1, Some(3600));
        traced.on_end_acks(t0 + ms(40), 1000, false, Some(0));
        traced.on_congestion_event(t0 + ms(40), t0, false, 400);
        traced.on_sent(t0 + ms(50), 1200, 3);
        traced.note_ack(t0 + ms(90), t0 + ms(50), 1200, ms(40), ms(40));
        assert_eq!(traced.batch_last.unwrap().1, Some(1800));
    }

    /// The clock pair maps an `Instant` onto CLOCK_MONOTONIC within a millisecond of a second pair
    /// read later, and an earlier `Instant` to exactly as many nanoseconds before its own.
    #[test]
    fn an_instant_maps_onto_the_monotonic_clock() {
        let clock = Clock::now();
        let later = Clock::now();
        assert!((clock.ns(later.at) - later.ns).abs() < 1_000_000);
        assert_eq!(clock.ns(clock.at - Duration::from_millis(5)), clock.ns - 5_000_000);
    }
}
