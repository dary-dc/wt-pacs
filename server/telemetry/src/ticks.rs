//! 50 ms tickers inside the server (a thread that writes the log, a reference thread at the highest QoS that writes
//! nothing, a runtime task), the runtime's busy time per worker and `append_row`'s own time, as lines of one log:
//! docs/app/evidence/scheme-check-stops-short.md §The runtime's busy time.

use std::io::Write;
use std::sync::{mpsc, OnceLock};
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

pub const PERIOD: Duration = Duration::from_millis(50);
/// The reference reads each worker's busy time every this many wakes: 250 ms.
const BUSY_EVERY: u32 = 5;

static LINES: OnceLock<mpsc::Sender<String>> = OnceLock::new();

/// Logs `took` as `<unix ms> <ms> <what>` when the ticks log is open.
pub fn note(what: &str, took: Duration) {
    if let Some(lines) = LINES.get() {
        let _ = lines.send(format!("{} {:.1} {what}\n", unix_ms(), ms(took)));
    }
}

/// Starts both tickers when `WTPACS_TICKS_PATH` names a file; must be called inside the runtime.
pub fn start() {
    let Ok(path) = std::env::var("WTPACS_TICKS_PATH") else {
        return;
    };
    let file = match std::fs::File::create(&path) {
        Ok(file) => file,
        Err(err) => {
            tracing::warn!(%err, path, "ticks log not opened");
            return;
        }
    };
    let (runtime_wakes, wakes) = mpsc::channel();
    let _ = LINES.set(runtime_wakes.clone());
    let reference_wakes = runtime_wakes.clone();
    let metrics = tokio::runtime::Handle::current().metrics();
    std::thread::spawn(move || {
        let _ = reference_wakes.send(format!("{} {} qos\n", unix_ms(), interactive()));
        let mut busy: Vec<Duration> = (0..metrics.num_workers())
            .map(|w| metrics.worker_total_busy_duration(w))
            .collect();
        for n in 1u32.. {
            let due = Instant::now() + PERIOD;
            std::thread::sleep(PERIOD);
            let mut out = line("reference", due);
            if n.is_multiple_of(BUSY_EVERY) {
                for (worker, last) in busy.iter_mut().enumerate() {
                    let now = metrics.worker_total_busy_duration(worker);
                    out += &format!(
                        "{} {:.1} busy{worker}\n",
                        unix_ms(),
                        ms(now.saturating_sub(*last))
                    );
                    *last = now;
                }
            }
            if reference_wakes.send(out).is_err() {
                return;
            }
        }
    });
    tokio::spawn(async move {
        loop {
            let due = Instant::now() + PERIOD;
            tokio::time::sleep(PERIOD).await;
            if runtime_wakes.send(line("task", due)).is_err() {
                return;
            }
        }
    });
    std::thread::spawn(move || {
        let mut out = std::io::LineWriter::new(file);
        loop {
            let due = Instant::now() + PERIOD;
            std::thread::sleep(PERIOD);
            let own = line("thread", due);
            for wake in std::iter::once(own).chain(wakes.try_iter()) {
                if out.write_all(wake.as_bytes()).is_err() {
                    return;
                }
            }
        }
    });
}

/// `<unix ms of the wake> <ms past due> <ticker>`, the lateness probe's two columns and the ticker's name.
fn line(ticker: &str, due: Instant) -> String {
    let late = Instant::now().saturating_duration_since(due);
    format!("{} {:.1} {ticker}\n", unix_ms(), ms(late))
}

fn unix_ms() -> u128 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |d| d.as_millis())
}

fn ms(d: Duration) -> f64 {
    d.as_secs_f64() * 1000.0
}

/// 0 when the calling thread is now user-interactive; -1 off Apple.
#[cfg(target_vendor = "apple")]
fn interactive() -> i32 {
    const QOS_CLASS_USER_INTERACTIVE: u32 = 0x21;
    extern "C" {
        fn pthread_set_qos_class_self_np(class: u32, relative_priority: i32) -> i32;
    }
    // SAFETY: takes two integers and changes only the calling thread's own scheduling class.
    unsafe { pthread_set_qos_class_self_np(QOS_CLASS_USER_INTERACTIVE, 0) }
}

#[cfg(not(target_vendor = "apple"))]
fn interactive() -> i32 {
    -1
}

#[cfg(test)]
mod tests {
    use super::*;

    /// The three tickers write lines of three fields, each late by a non-negative number of ms, at about one wake per
    /// period each; the reference adds its QoS answer and each worker's busy ms every 250 ms; a note lands as its ms.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn tickers_busy_time_and_notes_reach_the_log() {
        let path = std::env::temp_dir().join(format!("ticks-{}.log", std::process::id()));
        std::env::set_var("WTPACS_TICKS_PATH", &path);
        start();
        note("append_row", Duration::from_micros(2500));
        tokio::time::sleep(Duration::from_millis(600)).await;
        let log = std::fs::read_to_string(&path).expect("ticks log");
        let (mut wakes, mut busy, mut qos, mut notes) = ([0; 3], [0; 2], 0, 0);
        for row in log.lines() {
            let f: Vec<&str> = row.split(' ').collect();
            assert_eq!(f.len(), 3, "{row}");
            assert!(f[0].parse::<u64>().unwrap() > 1_700_000_000_000, "{row}");
            let value = f[1].parse::<f64>().unwrap();
            assert!(value >= 0.0 || f[2] == "qos", "{row}");
            match f[2] {
                "task" => wakes[0] += 1,
                "thread" => wakes[1] += 1,
                "reference" => wakes[2] += 1,
                "busy0" => busy[0] += 1,
                "busy1" => busy[1] += 1,
                "qos" => qos += 1,
                "append_row" => {
                    assert_eq!(value, 2.5, "{row}");
                    notes += 1;
                }
                other => panic!("ticker {other}"),
            }
        }
        assert!(wakes.iter().all(|&n| (5..=13).contains(&n)), "{wakes:?}");
        assert!(busy.iter().all(|&n| (1..=2).contains(&n)), "{busy:?}");
        assert_eq!((qos, notes), (1, 1));
    }

    /// A wake 30 ms past its due logs at least 30 ms late, not 0.
    #[test]
    fn a_late_wake_logs_its_lateness() {
        let row = line("thread", Instant::now() - Duration::from_millis(30));
        let late: f64 = row.split(' ').nth(1).unwrap().parse().unwrap();
        assert!((30.0..1000.0).contains(&late), "{row}");
    }
}
