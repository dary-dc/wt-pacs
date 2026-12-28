//! Path sampling: congestive or exogenous loss? Counters only — see docs/transport/transport-conclusions.md §1.

use std::collections::{BTreeMap, HashMap};
use std::fs::File;
use std::io::Write;
use std::net::{IpAddr, SocketAddr};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{mpsc, Arc, Mutex, OnceLock, PoisonError};
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

use serde::Serialize;

use super::tap::env_enabled;

/// One sample of the QUIC path. Counters are cumulative, as quinn reports them: deltas
/// would make a dropped sample and a quiet path indistinguishable.
#[derive(Debug, Clone, Serialize)]
pub struct PathSample {
    pub session_id: u64,
    /// Milliseconds since the sampler started. Monotonic, so it cannot jump backwards.
    pub t_ms: u64,
    /// Wall clock, milliseconds since the Unix epoch: joins a row to a client's run.
    pub unix_ms: u64,
    /// The session's last row, taken as it closed: its counters are the session's totals.
    /// Not a periodic sample, so a loss classifier leaves it out.
    pub closed: bool,
    /// quinn's current smoothed RTT estimate, microseconds.
    pub rtt_us: u64,
    /// Smallest RTT so far. `rtt_us - min_rtt_us` is the queueing delay — the diagnostic.
    pub min_rtt_us: u64,
    pub cwnd: u64,
    pub congestion_events: u64,
    pub lost_packets: u64,
    pub lost_bytes: u64,
    pub sent_packets: u64,
    /// UDP payload bytes sent, retransmissions included.
    pub sent_bytes: u64,
    /// PLPMTUD losing consecutive large packets. Expected under congestive loss, so it is
    /// not a handover signal and the classifier must not exclude on it.
    pub black_holes_detected: u64,
    pub current_mtu: u16,
    /// The client's address as a number in order of first sight in this process, never the address itself.
    /// A change of address or port within one session is a migration.
    pub client_address: u32,
    pub client_port: u16,
    /// 4 or 6, an IPv4-mapped IPv6 address counted as 4.
    pub client_family: u8,
    /// Rows this process failed to write since the last one it did, across all connections.
    /// Rides in the data, not a log: non-zero means this series has holes.
    pub dropped_since_last: u64,
}

/// Samples one connection until it ends. At high connection counts raise the interval
/// rather than sampling a subset: a biased subset is worse than a coarser series.
pub struct PathSampler {
    session_id: u64,
    started: Instant,
    min_rtt: Duration,
}

impl PathSampler {
    /// Enabled by `WTPACS_PATH_TELEMETRY`. Its own switch, not the frame tap's — see
    /// `record::mod`.
    pub fn for_session(session_id: u64) -> Option<Self> {
        env_enabled("WTPACS_PATH_TELEMETRY").then(|| Self::new(session_id))
    }

    pub fn new(session_id: u64) -> Self {
        Self {
            session_id,
            started: Instant::now(),
            min_rtt: Duration::MAX,
        }
    }

    /// Interval from `WTPACS_PATH_TELEMETRY_MS`, default 1000.
    pub fn interval() -> Duration {
        let ms = std::env::var("WTPACS_PATH_TELEMETRY_MS")
            .ok()
            .and_then(|v| v.parse::<u64>().ok())
            .filter(|v| *v >= 50)
            .unwrap_or(1000);
        Duration::from_millis(ms)
    }

    pub fn sample(&mut self, stats: &wtransport::quinn::ConnectionStats, remote: SocketAddr, closed: bool) -> PathSample {
        let ip = remote.ip().to_canonical();
        let path = &stats.path;
        // Kept, not derived later: the true minimum may fall between two samples.
        if path.rtt < self.min_rtt {
            self.min_rtt = path.rtt;
        }
        PathSample {
            session_id: self.session_id,
            t_ms: self.started.elapsed().as_millis() as u64,
            unix_ms: SystemTime::now().duration_since(UNIX_EPOCH).map_or(0, |d| d.as_millis() as u64),
            closed,
            rtt_us: path.rtt.as_micros() as u64,
            min_rtt_us: self.min_rtt.as_micros() as u64,
            cwnd: path.cwnd,
            congestion_events: path.congestion_events,
            lost_packets: path.lost_packets,
            lost_bytes: path.lost_bytes,
            sent_packets: path.sent_packets,
            sent_bytes: stats.udp_tx.bytes,
            black_holes_detected: path.black_holes_detected,
            current_mtu: path.current_mtu,
            client_address: ADDRESSES.lock().unwrap_or_else(PoisonError::into_inner).number(ip),
            client_port: remote.port(),
            client_family: if ip.is_ipv4() { 4 } else { 6 },
            dropped_since_last: DROPPED.swap(0, Ordering::Relaxed),
        }
    }
}

/// Numbers each distinct client address in order of first sight, so no row carries an address.
struct AddressNumbers(BTreeMap<IpAddr, u32>);

impl AddressNumbers {
    const fn new() -> Self {
        Self(BTreeMap::new())
    }

    fn number(&mut self, ip: IpAddr) -> u32 {
        let next = self.0.len() as u32;
        *self.0.entry(ip).or_insert(next)
    }
}

static ADDRESSES: Mutex<AddressNumbers> = Mutex::new(AddressNumbers::new());

/// Its own counter, because the tap's would be 0 in every row whenever the tap is off.
/// Joining path rows to frame rows therefore needs both switches on.
static PATH_SESSION_IDS: AtomicU64 = AtomicU64::new(0);

/// Sample `connection` until it closes, appending one JSON line per interval and one at the close.
pub async fn run(connection: wtransport::quinn::Connection) {
    let Some(sampler) =
        PathSampler::for_session(PATH_SESSION_IDS.fetch_add(1, Ordering::Relaxed))
    else {
        return;
    };
    let path = std::env::var("WTPACS_PATH_TELEMETRY_PATH")
        .unwrap_or_else(|_| "telemetry-path.jsonl".to_string());
    sample_until_closed(connection, sampler, PathSampler::interval(), &path).await;
}

pub async fn sample_until_closed(
    connection: wtransport::quinn::Connection,
    mut sampler: PathSampler,
    interval: Duration,
    path: &str,
) {
    let path: Arc<str> = path.into();
    loop {
        // A periodic row after close would report a frozen path as a quiet one, biasing toward exogenous.
        let closed = tokio::select! {
            _ = tokio::time::sleep(interval) => connection.close_reason().is_some(),
            _ = connection.closed() => true,
        };
        append_row(&path, &sampler.sample(&connection.stats(), connection.remote_address(), closed));
        if closed {
            return;
        }
    }
}

/// Rows this process failed to write, since the last row that was written successfully.
/// Drained into the next row's `dropped_since_last`.
static DROPPED: AtomicU64 = AtomicU64::new(0);

/// Opened once per path, in append mode: rows land at the file's end whatever else appends to it.
fn open_log(path: &str) -> Option<File> {
    std::fs::OpenOptions::new().create(true).append(true).open(path).ok()
}

static WRITER: OnceLock<mpsc::Sender<(Arc<str>, String)>> = OnceLock::new();

/// Hands the row to the one writer thread, so no runtime worker blocks on the file.
fn append_row(path: &Arc<str>, row: &PathSample) {
    let start = Instant::now();
    let handed = serde_json::to_string(row).is_ok_and(|line| writer().send((path.clone(), line)).is_ok());
    super::ticks::note("append_row", start.elapsed());
    if !handed {
        DROPPED.fetch_add(1, Ordering::Relaxed);
    }
}

fn writer() -> &'static mpsc::Sender<(Arc<str>, String)> {
    WRITER.get_or_init(|| {
        let (rows, received) = mpsc::channel::<(Arc<str>, String)>();
        std::thread::spawn(move || {
            let mut logs: HashMap<Arc<str>, File> = HashMap::new();
            for (path, line) in received {
                if !logs.contains_key(&path) {
                    if let Some(log) = open_log(&path) {
                        logs.insert(path.clone(), log);
                    }
                }
                let start = Instant::now();
                let written = logs.get_mut(&path).is_some_and(|log| write_line(log, line));
                super::ticks::note("row_write", start.elapsed());
                if !written {
                    DROPPED.fetch_add(1, Ordering::Relaxed);
                }
            }
        });
        rows
    })
}

/// One JSON line in ONE `write`: the newline must ride in the same buffer, because
/// `writeln!` issues two writes and concurrent appenders interleave between them.
fn write_line(log: &mut File, mut line: String) -> bool {
    line.push('\n');
    matches!(log.write(line.as_bytes()), Ok(n) if n == line.len())
}

#[cfg(test)]
mod append_row_tests {
    // Nested module: the parent's `use std::io::Write` is not in scope here.
    use std::io::Write as _;

    /// Asserts the file's shape, not `append_row`, so it survives the row type changing.
    #[test]
    fn concurrent_appends_do_not_interleave() {
        let dir = std::env::temp_dir().join(format!("wtpacs-path-{}", std::process::id()));
        std::fs::create_dir_all(&dir).expect("tmpdir");
        let path = dir.join("rows.jsonl");
        let _ = std::fs::remove_file(&path);
        let p = path.to_string_lossy().to_string();

        let threads = 16;
        let rows = 100;
        let mut handles = Vec::new();
        for t in 0..threads {
            let p = p.clone();
            handles.push(std::thread::spawn(move || {
                for i in 0..rows {
                    let mut line = format!(
                        "{{\"session_id\":{t},\"seq\":{i},\"pad\":\"{}\"}}",
                        "x".repeat(160)
                    );
                    line.push('\n');
                    let mut f = std::fs::OpenOptions::new()
                        .create(true)
                        .append(true)
                        .open(&p)
                        .expect("open");
                    let n = f.write(line.as_bytes()).expect("write");
                    assert_eq!(n, line.len(), "short write");
                }
            }));
        }
        for h in handles {
            h.join().expect("thread");
        }

        let data = std::fs::read_to_string(&path).expect("read");
        let lines: Vec<&str> = data.lines().collect();
        assert_eq!(lines.len(), threads * rows, "row count");
        for l in &lines {
            assert!(!l.is_empty(), "empty line — a split write interleaved");
            assert_eq!(
                l.matches("session_id").count(),
                1,
                "two rows concatenated into one line: {l}"
            );
            assert!(
                l.starts_with('{') && l.ends_with('}'),
                "truncated line: {l}"
            );
        }
        let _ = std::fs::remove_dir_all(&dir);
    }

    /// Sessions hand their rows to the one writer: every session's rows land whole and in its order.
    #[test]
    fn sessions_rows_land_whole_and_in_order() {
        let dir = std::env::temp_dir().join(format!("wtpacs-path-sessions-{}", std::process::id()));
        std::fs::create_dir_all(&dir).expect("tmpdir");
        let path = dir.join("rows.jsonl");
        let _ = std::fs::remove_file(&path);
        let shared: std::sync::Arc<str> = path.to_string_lossy().into();

        let sessions = 8u64;
        let rows = 200u64;
        let stats = wtransport::quinn::ConnectionStats::default();
        let handles: Vec<_> = (0..sessions)
            .map(|session| {
                let path = shared.clone();
                std::thread::spawn(move || {
                    let mut sampler = super::PathSampler::new(session);
                    for seq in 0..rows {
                        let mut row = sampler.sample(&stats, "192.0.2.1:5000".parse().unwrap(), false);
                        row.sent_packets = seq;
                        super::append_row(&path, &row);
                    }
                })
            })
            .collect();
        for h in handles {
            h.join().expect("thread");
        }

        let expected = (sessions * rows) as usize;
        let deadline = std::time::Instant::now() + std::time::Duration::from_secs(10);
        let mut data = String::new();
        while std::time::Instant::now() < deadline {
            data = std::fs::read_to_string(&path).unwrap_or_default();
            if data.lines().count() >= expected {
                break;
            }
            std::thread::sleep(std::time::Duration::from_millis(10));
        }
        let mut next = vec![0u64; sessions as usize];
        for line in data.lines() {
            let row: serde_json::Value = serde_json::from_str(line).expect("a whole row per line");
            let session = row["session_id"].as_u64().expect("session_id") as usize;
            assert_eq!(row["sent_packets"].as_u64(), Some(next[session]), "session {session} out of order");
            next[session] += 1;
        }
        assert_eq!(next, vec![rows; sessions as usize], "rows lost");
        let _ = std::fs::remove_dir_all(&dir);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    /// A row carries a wall clock and the client's address only as a number: the same address keeps its number
    /// across a port change and across sessions, another address gets another, and no row holds the address itself.
    #[test]
    fn a_sample_numbers_the_clients_address_and_never_writes_it() {
        let mut sampler = PathSampler::new(7);
        let mut redial = PathSampler::new(8);
        let before = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_millis() as u64;
        let stats = wtransport::quinn::ConnectionStats::default();
        let wifi = sampler.sample(&stats, "198.51.100.23:5000".parse().unwrap(), false);
        let rebound = sampler.sample(&stats, "198.51.100.23:5001".parse().unwrap(), false);
        let mobile = sampler.sample(&stats, "[2001:db8::17]:6000".parse().unwrap(), false);
        let back = redial.sample(&stats, "[::ffff:198.51.100.23]:5002".parse().unwrap(), false);
        assert_eq!(wifi.client_address, rebound.client_address);
        assert_eq!(wifi.client_address, back.client_address);
        assert_ne!(wifi.client_address, mobile.client_address);
        assert_eq!((wifi.client_port, rebound.client_port, mobile.client_port), (5000, 5001, 6000));
        assert_eq!((wifi.client_family, mobile.client_family, back.client_family), (4, 6, 4));
        for row in [&wifi, &rebound, &mobile, &back] {
            let line = serde_json::to_string(row).unwrap();
            for raw in ["198.51.100.23", "2001:db8", "c633:6417"] {
                assert!(!line.contains(raw), "a row holds the client's address: {line}");
            }
        }
        assert!(wifi.unix_ms >= before && wifi.unix_ms < before + 60_000);
    }

    /// Numbers follow the order of first sight, from 0.
    #[test]
    fn addresses_are_numbered_in_order_of_first_sight() {
        let mut numbers = AddressNumbers::new();
        let [a, b]: [IpAddr; 2] = ["192.0.2.1".parse().unwrap(), "192.0.2.2".parse().unwrap()];
        assert_eq!([numbers.number(b), numbers.number(a), numbers.number(b)], [0, 1, 0]);
    }
}
