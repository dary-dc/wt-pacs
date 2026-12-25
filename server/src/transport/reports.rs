//! A visit report, a page's `POST` to the WebSocket's listener, checked by its type and kept as one line of the
//! day's file, `visits-<UTC date>.log`. docs/adr/telemetry-in-production.md §10

use crate::transport::admission::client_of;
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::fs::{File, OpenOptions};
use std::io::Write;
use std::net::IpAddr;
use std::path::{Path, PathBuf};
use std::sync::mpsc::{sync_channel, Receiver, SyncSender, TrySendError};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant, SystemTime};
use tracing::warn;

/// The most bytes of one report's body; the page cuts its steps to fit: `MOST_BYTES` of client/viewer/telemetry.js.
pub(crate) const MOST_BYTES: usize = 16 * 1024;
/// The bytes a day's file may grow by, past which a report is answered 503 and not kept. deploy/README.md §Visit reports
pub(crate) const DAY_CAP: u64 = 64 * 1024 * 1024;
/// One report from an address each `EACH`, after a burst of `BURST`.
const EACH: Duration = Duration::from_secs(30);
const BURST: u32 = 5;
/// Addresses remembered before the idle ones are forgotten; one idle past `EACH * BURST` holds no debt.
const ADDRESSES: usize = 4096;
/// Lines handed to the writer and not yet written.
const QUEUE: usize = 64;

#[derive(Debug, PartialEq)]
pub(crate) enum Answer {
    Kept,
    NotKept,
    Full,
}

#[derive(Clone)]
pub(crate) struct Reports(Arc<Inner>);

struct Inner {
    dir: PathBuf,
    lines: SyncSender<Line>,
    due: Mutex<HashMap<IpAddr, Instant>>,
    day: Mutex<Day>,
}

struct Day {
    date: String,
    bytes: u64,
}

struct Line {
    date: String,
    text: String,
}

#[derive(Deserialize)]
#[serde(rename_all = "lowercase")]
enum From {
    User,
    Team,
    Automated,
}

#[derive(Deserialize)]
struct Head {
    schema: u8,
    from: Option<From>,
}

#[derive(Serialize)]
struct Kept<'a> {
    at: &'a str,
    report: &'a str,
}

impl Reports {
    /// Keeps reports in `dir`, written by a thread of their own.
    pub(crate) fn new(dir: PathBuf) -> Self {
        let (lines, queue) = sync_channel(QUEUE);
        let writer_dir = dir.clone();
        std::thread::Builder::new()
            .name("visit-reports".into())
            .spawn(move || write_lines(&writer_dir, queue))
            .expect("spawn the reports' writer");
        let day = Mutex::new(Day {
            date: String::new(),
            bytes: 0,
        });
        Self(Arc::new(Inner {
            dir,
            lines,
            due: Mutex::default(),
            day,
        }))
    }

    /// Whether `peer` may send a report now; each call that answers yes spends one.
    pub(crate) fn in_rate(&self, peer: IpAddr, now: Instant) -> bool {
        let mut due = self.0.due.lock().expect("reports' rate lock");
        if due.len() >= ADDRESSES {
            due.retain(|_, at| *at > now);
        }
        let at = due.get(&client_of(peer)).copied().unwrap_or(now).max(now);
        if at > now + EACH * (BURST - 1) {
            return false;
        }
        due.insert(client_of(peer), at + EACH);
        true
    }

    pub(crate) fn take(&self, body: &[u8], now: SystemTime) -> Answer {
        let Some(report) = wanted(body) else {
            return Answer::NotKept;
        };
        let (date, at) = utc(now);
        let text = serde_json::to_string(&Kept { at: &at, report }).expect("a line of two strings");
        let mut day = self.0.day.lock().expect("reports' day lock");
        if day.date != date {
            let bytes = std::fs::metadata(day_file(&self.0.dir, &date)).map_or(0, |m| m.len());
            *day = Day {
                date: date.clone(),
                bytes,
            };
        }
        let bytes = text.len() as u64 + 1;
        if day.bytes + bytes > DAY_CAP {
            return Answer::Full;
        }
        match self.0.lines.try_send(Line { date, text }) {
            Ok(()) => {
                day.bytes += bytes;
                Answer::Kept
            }
            Err(TrySendError::Full(_) | TrySendError::Disconnected(_)) => Answer::Full,
        }
    }
}

/// The report as sent, when it is one to keep: a JSON object of schema 1 to 5, from no automated visit.
fn wanted(body: &[u8]) -> Option<&str> {
    let text = std::str::from_utf8(body).ok()?;
    let value: serde_json::Value = serde_json::from_str(text).ok()?;
    let head = Head::deserialize(&value).ok()?;
    let kept = value.is_object()
        && (1..=5).contains(&head.schema)
        && !matches!(head.from, Some(From::Automated));
    kept.then_some(text)
}

fn day_file(dir: &Path, date: &str) -> PathBuf {
    dir.join(format!("visits-{date}.log"))
}

fn write_lines(dir: &Path, queue: Receiver<Line>) {
    let mut open: Option<(String, File)> = None;
    for line in queue {
        if open.as_ref().is_none_or(|(date, _)| *date != line.date) {
            let file = OpenOptions::new()
                .create(true)
                .append(true)
                .open(day_file(dir, &line.date));
            open = match file {
                Ok(file) => Some((line.date.clone(), file)),
                Err(err) => {
                    warn!(%err, dir = %dir.display(), "a visit report not kept: its day's file would not open");
                    continue;
                }
            };
        }
        let (_, file) = open.as_mut().expect("opened above");
        if let Err(err) = file.write_all(format!("{}\n", line.text).as_bytes()) {
            warn!(%err, "a visit report not kept: its write failed");
        }
    }
}

/// `now` as its UTC date, `2026-12-24`, and its second, `2026-12-24T02:05:40Z`.
fn utc(now: SystemTime) -> (String, String) {
    let t = time::OffsetDateTime::from(now);
    let date = format!("{:04}-{:02}-{:02}", t.year(), u8::from(t.month()), t.day());
    let at = format!(
        "{date}T{:02}:{:02}:{:02}Z",
        t.hour(),
        t.minute(),
        t.second()
    );
    (date, at)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::UNIX_EPOCH;

    fn at(secs: u64) -> SystemTime {
        UNIX_EPOCH + Duration::from_secs(secs)
    }

    fn reports() -> (Reports, tempdir::Dir) {
        let dir = tempdir::Dir::new();
        (Reports::new(dir.0.clone()), dir)
    }

    mod tempdir {
        pub(super) struct Dir(pub(super) std::path::PathBuf);
        impl Dir {
            pub(super) fn new() -> Self {
                static N: std::sync::atomic::AtomicU32 = std::sync::atomic::AtomicU32::new(0);
                let n = N.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                let path =
                    std::env::temp_dir().join(format!("visit-reports-{}-{n}", std::process::id()));
                std::fs::create_dir_all(&path).expect("temp dir");
                Self(path)
            }
        }
        impl Drop for Dir {
            fn drop(&mut self) {
                let _ = std::fs::remove_dir_all(&self.0);
            }
        }
    }

    /// The lines of `date`'s file once the writer has had `want` of them, within two seconds.
    fn lines_of(dir: &Path, date: &str, want: usize) -> Vec<String> {
        for _ in 0..200 {
            let lines: Vec<String> = std::fs::read_to_string(day_file(dir, date))
                .map(|s| s.lines().map(str::to_owned).collect())
                .unwrap_or_default();
            if lines.len() >= want {
                return lines;
            }
            std::thread::sleep(Duration::from_millis(10));
        }
        panic!("{date}'s file never held {want} lines");
    }

    /// **A day's file holds each kept report whole, as sent, under its UTC second**, in the order taken; a
    /// report whose fields come in any order is kept, as nginx's regular expression did not.
    #[test]
    fn a_kept_report_is_one_line_of_its_days_file_whole_as_sent() {
        let (reports, dir) = reports();
        let first = r#"{"schema":4,"from":"user","steps":[[1,2,null]],"note":"a\nb"}"#;
        let reordered = "{\"visit\":\"v\",\n \"schema\": 2}";
        assert_eq!(
            reports.take(first.as_bytes(), at(1_766_541_940)),
            Answer::Kept
        );
        assert_eq!(
            reports.take(reordered.as_bytes(), at(1_766_541_941)),
            Answer::Kept
        );
        let lines = lines_of(&dir.0, "2025-12-24", 2);
        let read: Vec<serde_json::Value> = lines
            .iter()
            .map(|l| serde_json::from_str(l).expect("a JSON line"))
            .collect();
        assert_eq!(read[0]["at"], "2025-12-24T02:05:40Z");
        assert_eq!(read[0]["report"], first);
        assert_eq!(read[1]["report"], reordered);
        assert_eq!(lines.len(), 2, "a report's newline split its line");
    }

    /// **Only a JSON object of schema 1 to 5, from no automated visit, is kept**; anything else is answered as
    /// taken and written nowhere, as the page reads no answer.
    #[test]
    fn only_an_object_of_schema_1_to_5_from_no_automated_visit_is_kept() {
        let (reports, _dir) = reports();
        for body in [
            r#"{"schema":1}"#,
            r#"{"schema":4,"from":"team"}"#,
            r#"{"from":"user","schema":3}"#,
            r#"{"schema":5,"from":"user"}"#,
        ] {
            assert_eq!(reports.take(body.as_bytes(), at(0)), Answer::Kept, "{body}");
        }
        let refused: [&[u8]; 10] = [
            br#"{"schema":4,"from":"automated"}"#,
            br#"{"schema":5,"from":"automated"}"#,
            br#"{"schema":1,"from":"automated"}"#,
            br#"{"schema":6}"#,
            br#"{"schema":0}"#,
            br#"{"from":"user"}"#,
            br#"{"schema":4,"from":"robot"}"#,
            b"[4,null]",
            b"not json",
            b"{\"schema\":4,\"x\":\"\xff\"}",
        ];
        for body in refused {
            assert_eq!(
                reports.take(body, at(0)),
                Answer::NotKept,
                "{}",
                String::from_utf8_lossy(body)
            );
        }
    }

    /// **A new UTC day opens a new file**, and a closed day's file is never written again.
    #[test]
    fn a_new_utc_day_opens_a_new_file() {
        let (reports, dir) = reports();
        let midnight = 1_766_534_400;
        assert_eq!(
            reports.take(br#"{"schema":4}"#, at(midnight - 1)),
            Answer::Kept
        );
        assert_eq!(reports.take(br#"{"schema":3}"#, at(midnight)), Answer::Kept);
        assert_eq!(lines_of(&dir.0, "2025-12-23", 1).len(), 1);
        let next = lines_of(&dir.0, "2025-12-24", 1);
        assert!(
            next[0].starts_with(r#"{"at":"2025-12-24T00:00:00Z""#),
            "{}",
            next[0]
        );
        assert_eq!(
            lines_of(&dir.0, "2025-12-23", 1).len(),
            1,
            "the closed day was written again"
        );
    }

    /// **Past `DAY_CAP` bytes in a day's file a report is answered `Full` and not kept**, counting what the file
    /// held at the server's start, and the next day starts empty.
    #[test]
    fn past_the_days_cap_a_report_is_full_and_the_next_day_starts_empty() {
        let (reports, dir) = reports();
        let file = File::create(day_file(&dir.0, "1970-01-01")).expect("create");
        file.set_len(DAY_CAP - 40).expect("fill the day");
        assert_eq!(reports.take(br#"{"schema":4}"#, at(0)), Answer::Full);
        assert_eq!(reports.take(br#"{"schema":4}"#, at(86_400)), Answer::Kept);
    }

    /// **One address sends `BURST` reports at once, then one each `EACH`**; an IPv6 address counts as its /64,
    /// and another address is not slowed.
    #[test]
    fn an_address_sends_a_burst_then_one_each_period() {
        let (reports, _dir) = reports();
        let t = Instant::now();
        let one: IpAddr = "2001:db8::1".parse().expect("address");
        let same_64: IpAddr = "2001:db8::ffff".parse().expect("address");
        for n in 0..BURST {
            assert!(reports.in_rate(one, t), "report {n} of the burst refused");
        }
        assert!(
            !reports.in_rate(same_64, t),
            "the burst's next, from the same /64, was taken"
        );
        assert!(
            reports.in_rate("192.0.2.1".parse().expect("address"), t),
            "another address was slowed"
        );
        assert!(
            !reports.in_rate(one, t + EACH - Duration::from_millis(1)),
            "taken before its period"
        );
        assert!(reports.in_rate(one, t + EACH), "refused after its period");
    }

    /// The civil date of a day count, either side of a leap day and of a century.
    #[test]
    fn utc_names_the_civil_date_and_second() {
        assert_eq!(
            utc(at(0)),
            ("1970-01-01".into(), "1970-01-01T00:00:00Z".into())
        );
        assert_eq!(utc(at(951_782_399)).1, "2000-02-28T23:59:59Z");
        assert_eq!(utc(at(951_782_400)).0, "2000-02-29");
        assert_eq!(utc(at(4_107_542_400)).0, "2100-03-01");
    }

    /// **A report the writer has no room for is `Full`, not kept**: its queue holds `QUEUE` lines no thread writes.
    #[test]
    fn a_report_past_the_writers_queue_is_full() {
        let (lines, _unwritten) = sync_channel(QUEUE);
        let day = Mutex::new(Day {
            date: String::new(),
            bytes: 0,
        });
        let dir = tempdir::Dir::new();
        let reports = Reports(Arc::new(Inner {
            dir: dir.0.clone(),
            lines,
            due: Mutex::default(),
            day,
        }));
        for n in 0..QUEUE {
            assert_eq!(
                reports.take(format!(r#"{{"schema":4,"n":{n}}}"#).as_bytes(), at(0)),
                Answer::Kept,
                "line {n}"
            );
        }
        assert_eq!(reports.take(br#"{"schema":4}"#, at(0)), Answer::Full);
    }

    /// **Past `ADDRESSES` remembered, the idle are forgotten and an address in debt is not**, so a full map frees no
    /// sender from its period.
    #[test]
    fn past_addresses_the_idle_are_forgotten_and_the_indebted_kept() {
        let (reports, _dir) = reports();
        let (t, late) = (Instant::now(), Instant::now() + EACH);
        let indebted = IpAddr::from([192, 0, 2, 1]);
        for _ in 0..BURST {
            assert!(reports.in_rate(indebted, late));
        }
        for n in 1..ADDRESSES as u32 {
            assert!(reports.in_rate(IpAddr::from((10 << 24 | n).to_be_bytes()), t));
        }
        assert!(
            !reports.in_rate(indebted, late),
            "the address in debt was forgotten"
        );
        assert_eq!(
            reports.0.due.lock().expect("rate lock").len(),
            1,
            "the idle were not forgotten"
        );
    }
}
