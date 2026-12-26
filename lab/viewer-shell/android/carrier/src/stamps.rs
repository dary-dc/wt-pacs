//! When each hop of an asked frame's way through the carrier happened, the page's clock, and the datagrams its socket
//! had dropped by then: docs/native/evidence/carrier-ask-wait.md, docs/native/evidence/asked-frame-steps.md.
use std::os::fd::RawFd;
use std::sync::atomic::{AtomicI32, AtomicI64, AtomicU64, AtomicUsize, Ordering::Relaxed};
use std::time::{SystemTime, UNIX_EPOCH};

/// The hops' numbers, the shell's among them (`Stamps.kt`): 1 its `onMessage`, 7 `Native.next` returned, 8 its post.
pub const SENT: u8 = 2;
pub const HEARD: u8 = 3;
pub const WRITTEN: u8 = 4;
pub const FIRST_BYTE: u8 = 5;
pub const WHOLE: u8 = 6;

const KEPT: usize = 4096;
static KEPT_STAMPS: [AtomicU64; KEPT] = [const { AtomicU64::new(0) }; KEPT];
static KEPT_DROPS: [AtomicI64; KEPT] = [const { AtomicI64::new(-1) }; KEPT];
static COUNT: AtomicUsize = AtomicUsize::new(0);
static SOCKET: AtomicI32 = AtomicI32::new(-1);

/// Linux's `include/uapi/asm-generic/socket.h` and `include/uapi/linux/sock_diag.h`.
const SO_MEMINFO: libc::c_int = 55;
const SK_MEMINFO_DROPS: usize = 8;

/// The socket whose drops each later stamp carries; it must outlive the stamps that read it.
pub fn watch(socket: RawFd) {
    SOCKET.store(socket, Relaxed);
}

/// The datagrams the kernel dropped at `socket`'s full receive buffer, by `SO_MEMINFO`.
pub fn drops(socket: RawFd) -> Option<u32> {
    let mut info = [0u32; 9];
    let mut len = std::mem::size_of_val(&info) as libc::socklen_t;
    // SAFETY: `info` is writable for `len` bytes and the kernel writes at most `len`.
    let got = unsafe {
        libc::getsockopt(
            socket,
            libc::SOL_SOCKET,
            SO_MEMINFO,
            info.as_mut_ptr().cast(),
            &mut len,
        )
    };
    (got == 0 && len as usize > SK_MEMINFO_DROPS * 4).then(|| info[SK_MEMINFO_DROPS])
}

/// Microseconds since the Unix epoch: the clock `performance.timeOrigin` counts from.
pub fn micros() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |d| d.as_micros() as u64)
}

pub fn put(hop: u8) {
    let socket = SOCKET.load(Relaxed);
    let dropped = (socket >= 0).then(|| drops(socket)).flatten();
    let i = COUNT.fetch_add(1, Relaxed) % KEPT;
    KEPT_STAMPS[i].store((hop as u64) << 56 | micros(), Relaxed);
    KEPT_DROPS[i].store(dropped.map_or(-1, i64::from), Relaxed);
}

/// The latest stamps, oldest first, as `(hop, micros, drops)`, drops absent before a socket is watched.
pub fn latest() -> Vec<(u8, u64, Option<u32>)> {
    let n = COUNT.load(Relaxed);
    (n.saturating_sub(KEPT)..n)
        .map(|i| {
            (
                KEPT_STAMPS[i % KEPT].load(Relaxed),
                KEPT_DROPS[i % KEPT].load(Relaxed),
            )
        })
        .map(|(s, d)| ((s >> 56) as u8, s & ((1 << 56) - 1), u32::try_from(d).ok()))
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Stamps come back oldest first with their hop and a time that does not go back, and only the latest are kept.
    #[test]
    fn the_latest_stamps_come_back_in_order() {
        put(250);
        put(251);
        let got = latest();
        let at = |hop| got.iter().rposition(|&(h, _, _)| h == hop).unwrap();
        assert!(at(250) < at(251));
        assert!(got[at(250)].1 <= got[at(251)].1);
        assert!(
            got[at(251)].1 > 1_700_000_000_000_000,
            "microseconds since the epoch"
        );
        for _ in 0..=KEPT {
            put(252);
        }
        let got = latest();
        assert_eq!(got.len(), KEPT);
        assert!(
            !got.iter().any(|&(h, _, _)| h == 250),
            "the oldest has gone"
        );
    }

    /// A socket's drops are the datagrams its full receive buffer turned away, and each stamp after `watch` carries
    /// them.
    #[test]
    fn a_stamp_carries_the_drops_of_the_watched_socket() {
        use std::os::fd::AsRawFd;
        let to = std::net::UdpSocket::bind("127.0.0.1:0").unwrap();
        let from = std::net::UdpSocket::bind("127.0.0.1:0").unwrap();
        assert_eq!(drops(to.as_raw_fd()), Some(0));
        for _ in 0..2000 {
            let _ = from.send_to(&[0u8; 1200], to.local_addr().unwrap());
        }
        let dropped = drops(to.as_raw_fd()).unwrap();
        assert!(
            dropped > 0,
            "2000 datagrams unread overflow the default buffer"
        );
        to.set_nonblocking(true).unwrap();
        while to.recv(&mut [0u8; 1500]).is_ok() {}
        assert_eq!(
            drops(to.as_raw_fd()),
            Some(dropped),
            "reading what was kept does not undo a drop"
        );
        watch(to.as_raw_fd());
        put(253);
        let got = latest();
        let mine = got.iter().rfind(|&&(h, _, _)| h == 253).unwrap();
        assert!(mine.2 >= Some(dropped));
        watch(-1);
    }
}
