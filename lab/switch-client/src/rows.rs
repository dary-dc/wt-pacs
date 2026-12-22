//! One tab-separated row per event: `t_us event frame bytes note`, microseconds on the monotonic clock from the
//! run's start. Rows are written as they are handled, not in time order: sort by `t_us`.

use std::collections::{HashMap, HashSet};
use std::io::Write;
use std::time::Instant;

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
}
