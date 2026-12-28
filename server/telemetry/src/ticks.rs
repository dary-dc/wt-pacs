//! Two 50 ms tickers inside the server, one on a thread of its own and one on the runtime, each logging how late it
//! woke: tells a process held by its host from a late runtime. docs/app/evidence/scheme-check-stops-short.md
//! §The server's own tickers.

use std::io::Write;
use std::sync::mpsc;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

pub const PERIOD: Duration = Duration::from_millis(50);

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
    let late_ms = Instant::now().saturating_duration_since(due).as_secs_f64() * 1000.0;
    let unix_ms = SystemTime::now().duration_since(UNIX_EPOCH).map_or(0, |d| d.as_millis());
    format!("{unix_ms} {late_ms:.1} {ticker}\n")
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Both tickers write lines of three fields, the task's and the thread's, each late by a non-negative number of ms,
    /// at about one wake per period each.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn both_tickers_log_their_lateness() {
        let path = std::env::temp_dir().join(format!("ticks-{}.log", std::process::id()));
        std::env::set_var("WTPACS_TICKS_PATH", &path);
        start();
        tokio::time::sleep(Duration::from_millis(600)).await;
        let log = std::fs::read_to_string(&path).expect("ticks log");
        let mut counts = [0; 2];
        for row in log.lines() {
            let f: Vec<&str> = row.split(' ').collect();
            assert_eq!(f.len(), 3, "{row}");
            assert!(f[0].parse::<u64>().unwrap() > 1_700_000_000_000, "{row}");
            assert!(f[1].parse::<f64>().unwrap() >= 0.0, "{row}");
            counts[match f[2] {
                "task" => 0,
                "thread" => 1,
                other => panic!("ticker {other}"),
            }] += 1;
        }
        assert!(counts.iter().all(|&n| (5..=13).contains(&n)), "{counts:?}");
    }
}
