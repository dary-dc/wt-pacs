//! One tab-separated row per event: `t_us event frame bytes note`, microseconds on the monotonic clock from the
//! run's start. Rows are written as they are handled, not in time order: sort by `t_us`.

use std::collections::{HashMap, HashSet};
use std::io::Write;
use std::time::{Duration, Instant};

pub struct Rows {
    pub start: Instant,
    out: Box<dyn Write + Send>,
}

impl Rows {
    pub fn new(start: Instant, mut out: Box<dyn Write + Send>) -> Self {
        let _ = writeln!(out, "t_us\tevent\tframe\tbytes\tnote");
        Self { start, out }
    }

    pub fn row(&mut self, at: Instant, event: &str, frame: Option<u32>, bytes: Option<u64>, note: &str) {
        let t = at.saturating_duration_since(self.start).as_micros();
        let dash = |v: Option<u64>| v.map_or("-".to_string(), |v| v.to_string());
        let note = if note.is_empty() { "-" } else { note };
        let _ = writeln!(self.out, "{t}\t{event}\t{}\t{}\t{note}", dash(frame.map(u64::from)), dash(bytes));
        let _ = self.out.flush();
    }
}

/// `CLOCK_MONOTONIC` in ns, the clock `Instant` reads on Linux, so another process's times can be put on the rows' clock.
pub fn monotonic_ns() -> u128 {
    // SAFETY: `clock_gettime` only writes the `timespec` it is given, which outlives the call.
    let t = unsafe {
        let mut t: libc::timespec = std::mem::zeroed();
        libc::clock_gettime(libc::CLOCK_MONOTONIC, &mut t);
        t
    };
    t.tv_sec as u128 * 1_000_000_000 + t.tv_nsec as u128
}

/// The process's own CPU time, user and system over every thread (`getrusage(RUSAGE_SELF)`), since the last read.
#[derive(Default)]
pub struct Cpu {
    last: Duration,
}

impl Cpu {
    pub fn since_last(&mut self) -> Duration {
        // SAFETY: `getrusage` only writes the `rusage` it is given, which outlives the call.
        let used = unsafe {
            let mut usage: libc::rusage = std::mem::zeroed();
            libc::getrusage(libc::RUSAGE_SELF, &mut usage);
            [usage.ru_utime, usage.ru_stime]
        };
        let now = used.iter().map(|t| Duration::new(t.tv_sec as u64, t.tv_usec as u32 * 1000)).sum();
        let since = now - self.last;
        self.last = now;
        since
    }
}

/// Which frames are whole, and the bytes received twice: whole frames received again, and the part of a frame
/// whose stream broke once that frame arrives whole.
#[derive(Default)]
pub struct Frames {
    whole: HashSet<u32>,
    broken: HashMap<u32, u64>,
    pub twice: u64,
}

impl Frames {
    /// True when the frame was already whole.
    pub fn whole(&mut self, frame: u32, bytes: u64) -> bool {
        if !self.whole.insert(frame) {
            self.twice += bytes;
            return true;
        }
        self.twice += self.broken.remove(&frame).unwrap_or(0);
        false
    }

    pub fn broken(&mut self, frame: u32, bytes: u64) {
        if !self.whole.contains(&frame) {
            *self.broken.entry(frame).or_default() += bytes;
        }
    }

    pub fn has(&self, frame: u32) -> bool {
        self.whole.contains(&frame)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A frame received whole twice counts its bytes once as twice; a broken part counts only once its frame
    /// arrives whole, and a part broken after the frame was whole counts nothing.
    #[test]
    fn bytes_received_twice() {
        let mut f = Frames::default();
        assert!(!f.whole(1, 100));
        assert!(f.whole(1, 100));
        assert_eq!(f.twice, 100);
        f.broken(2, 30);
        f.broken(2, 20);
        assert_eq!(f.twice, 100);
        assert!(!f.whole(2, 70));
        assert_eq!(f.twice, 150);
        f.broken(2, 40);
        f.broken(3, 9);
        assert_eq!(f.twice, 150);
        assert!(f.has(2) && !f.has(3));
    }

    /// The CPU time read grows by at least what this thread burned in user space, and each read starts from the last.
    #[test]
    fn cpu_time_counts_what_was_burned() {
        let mut cpu = Cpu::default();
        let total = cpu.since_last();
        let burn = Instant::now();
        let mut x = 0u64;
        while burn.elapsed() < Duration::from_millis(300) {
            x = std::hint::black_box(x.wrapping_mul(31).wrapping_add(7));
        }
        let burned = cpu.since_last();
        assert!(burned >= Duration::from_millis(200), "{burned:?} after a 300 ms burn");
        assert_eq!(cpu.last, total + burned);
    }
}
