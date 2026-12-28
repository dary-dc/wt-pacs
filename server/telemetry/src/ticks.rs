//! Two 50 ms tickers inside the server (a thread that writes the log, a runtime task), a reference thread that spins on
//! the clock and logs its stalls, each runtime worker's busy time and `append_row`'s own time, as lines of one log:
//! docs/app/evidence/scheme-check-stops-short.md §The runtime's busy time.

use std::io::Write;
use std::sync::{mpsc, OnceLock};
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

pub const PERIOD: Duration = Duration::from_millis(50);
/// The reference, which never sleeps, logs each gap at least this long between two of its clock reads.
const STALL: Duration = Duration::from_millis(2);
const BUSY_EVERY: Duration = Duration::from_millis(250);

static LINES: OnceLock<mpsc::Sender<String>> = OnceLock::new();

/// Logs `took` as `<unix ms> <ms> <what>` when the ticks log is open.
pub fn note(what: &str, took: Duration) {
    if let Some(lines) = LINES.get() {
        let _ = lines.send(format!("{} {:.1} {what}\n", unix_ms(), ms(took)));
    }
}

/// Starts the tickers and the reference when `WTPACS_TICKS_PATH` names a file; must be called inside the runtime.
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
    let reference = runtime_wakes.clone();
    let metrics = tokio::runtime::Handle::current().metrics();
    std::thread::spawn(move || {
        let _ = reference.send(format!("{} {} qos\n", unix_ms(), interactive()));
        let mut busy: Vec<Duration> = (0..metrics.num_workers())
            .map(|w| metrics.worker_total_busy_duration(w))
            .collect();
        let mut last = Instant::now();
        let mut next_busy = last + BUSY_EVERY;
        loop {
            std::thread::yield_now();
            let now = Instant::now();
            let mut out = stall(last, now).unwrap_or_default();
            if now >= next_busy {
                for (worker, total) in busy.iter_mut().enumerate() {
                    let busy_now = metrics.worker_total_busy_duration(worker);
                    out += &format!(
                        "{} {:.1} busy{worker}\n",
                        unix_ms(),
                        ms(busy_now.saturating_sub(*total))
                    );
                    *total = busy_now;
                }
                next_busy = now + BUSY_EVERY;
            }
            if !out.is_empty() && reference.send(out).is_err() {
                return;
            }
            last = now;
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

/// `<unix ms> <ms between the two reads> stall` when the reference was not run for at least `STALL`.
fn stall(last: Instant, now: Instant) -> Option<String> {
    let gap = now.saturating_duration_since(last);
    (gap >= STALL).then(|| format!("{} {:.1} stall\n", unix_ms(), ms(gap)))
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

    /// The two tickers write lines of three fields, each late by a non-negative number of ms, at about one wake per
    /// period each; the reference adds its QoS answer, each worker's busy ms every 250 ms and any stall; a note lands as its ms.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn tickers_busy_time_and_notes_reach_the_log() {
        let path = std::env::temp_dir().join(format!("ticks-{}.log", std::process::id()));
        std::env::set_var("WTPACS_TICKS_PATH", &path);
        start();
        note("append_row", Duration::from_micros(2500));
        tokio::time::sleep(Duration::from_millis(600)).await;
        let log = std::fs::read_to_string(&path).expect("ticks log");
        let (mut wakes, mut busy, mut qos, mut notes) = ([0; 2], [0; 2], 0, 0);
        for row in log.lines() {
            let f: Vec<&str> = row.split(' ').collect();
            assert_eq!(f.len(), 3, "{row}");
            assert!(f[0].parse::<u64>().unwrap() > 1_700_000_000_000, "{row}");
            let value = f[1].parse::<f64>().unwrap();
            assert!(value >= 0.0 || f[2] == "qos", "{row}");
            match f[2] {
                "task" => wakes[0] += 1,
                "thread" => wakes[1] += 1,
                "stall" => {}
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
        assert!(busy.iter().all(|&n| (2..=3).contains(&n)), "{busy:?}");
        assert_eq!((qos, notes), (1, 1));
    }

    /// The reference logs a 30 ms gap between its clock reads as a 30 ms stall, and a 1 ms gap not at all.
    #[test]
    fn a_stall_logs_its_length_and_a_short_gap_nothing() {
        let now = Instant::now();
        let row = stall(now - Duration::from_millis(30), now).expect("a stall");
        let (ms, name) = row
            .trim_end()
            .split_once(' ')
            .unwrap()
            .1
            .split_once(' ')
            .unwrap();
        assert_eq!(name, "stall");
        assert!((30.0..31.0).contains(&ms.parse::<f64>().unwrap()), "{row}");
        assert_eq!(stall(now - Duration::from_millis(1), now), None);
    }

    /// A wake 30 ms past its due logs at least 30 ms late, not 0.
    #[test]
    fn a_late_wake_logs_its_lateness() {
        let row = line("thread", Instant::now() - Duration::from_millis(30));
        let late: f64 = row.split(' ').nth(1).unwrap().parse().unwrap();
        assert!((30.0..1000.0).contains(&late), "{row}");
    }
}
