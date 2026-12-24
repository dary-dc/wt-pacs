//! The OS's word that links, addresses, routes or policy rules changed: an rtnetlink multicast watch, Linux and Android.

use std::io;
use std::time::Instant;
use tokio::sync::mpsc::UnboundedSender;

/// `RTMGRP_LINK | RTMGRP_IPV4_IFADDR | RTMGRP_IPV4_ROUTE | RTMGRP_IPV4_RULE | RTMGRP_IPV6_IFADDR | RTMGRP_IPV6_ROUTE`
/// and `RTNLGRP_IPV6_RULE`'s bit from `linux/rtnetlink.h`, which the `libc` crate does not carry for Android.
const GROUPS: u32 = 0x1 | 0x10 | 0x40 | 0x80 | 0x100 | 0x400 | 1 << (19 - 1);

/// Sends each message's kind and arrival time on `seen` from a thread of its own, until the receiver is dropped.
pub fn watch(seen: UnboundedSender<(Instant, &'static str)>) -> io::Result<()> {
    // SAFETY: plain socket(2) and bind(2) on a zeroed `sockaddr_nl` of the size passed; the descriptor is checked.
    let fd = unsafe {
        let fd = libc::socket(
            libc::AF_NETLINK,
            libc::SOCK_RAW | libc::SOCK_CLOEXEC,
            libc::NETLINK_ROUTE,
        );
        if fd < 0 {
            return Err(io::Error::last_os_error());
        }
        let mut addr: libc::sockaddr_nl = std::mem::zeroed();
        addr.nl_family = libc::AF_NETLINK as libc::sa_family_t;
        addr.nl_groups = GROUPS;
        let len = std::mem::size_of::<libc::sockaddr_nl>() as libc::socklen_t;
        if libc::bind(fd, &addr as *const _ as *const libc::sockaddr, len) < 0 {
            let err = io::Error::last_os_error();
            libc::close(fd);
            return Err(err);
        }
        fd
    };
    std::thread::spawn(move || {
        let mut buf = vec![0u8; 1 << 16];
        loop {
            // SAFETY: `buf` is valid for `buf.len()` bytes and outlives the call.
            let n = unsafe { libc::recv(fd, buf.as_mut_ptr().cast(), buf.len(), 0) };
            let at = Instant::now();
            if n < 0 {
                if io::Error::last_os_error().kind() == io::ErrorKind::Interrupted {
                    continue;
                }
                break;
            }
            if kinds(&buf[..n as usize]).any(|kind| seen.send((at, kind)).is_err()) {
                break;
            }
        }
        // SAFETY: `fd` is this thread's alone and closed once.
        unsafe { libc::close(fd) };
    });
    Ok(())
}

/// The kind of each `nlmsghdr` in one datagram: a 16-byte header, `nlmsg_len` first, the type at byte 4, each
/// message padded to 4 bytes.
fn kinds(mut datagram: &[u8]) -> impl Iterator<Item = &'static str> + '_ {
    std::iter::from_fn(move || {
        let len = u32::from_ne_bytes(datagram.get(..4)?.try_into().ok()?) as usize;
        let kind = u16::from_ne_bytes(datagram.get(4..6)?.try_into().ok()?);
        if len < 16 {
            return None;
        }
        datagram = datagram.get((len + 3) & !3..).unwrap_or(&[]);
        Some(name(kind))
    })
}

fn name(kind: u16) -> &'static str {
    match kind {
        libc::RTM_NEWLINK => "new_link",
        libc::RTM_DELLINK => "del_link",
        libc::RTM_NEWADDR => "new_addr",
        libc::RTM_DELADDR => "del_addr",
        libc::RTM_NEWROUTE => "new_route",
        libc::RTM_DELROUTE => "del_route",
        libc::RTM_NEWRULE => "new_rule",
        libc::RTM_DELRULE => "del_rule",
        _ => "other",
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn message(kind: u16, payload: usize) -> Vec<u8> {
        let mut m = vec![0u8; 16 + payload];
        m[..4].copy_from_slice(&((16 + payload) as u32).to_ne_bytes());
        m[4..6].copy_from_slice(&kind.to_ne_bytes());
        m.resize((m.len() + 3) & !3, 0);
        m
    }

    /// Every message of a datagram is named, a payload not a multiple of 4 included, and a header too short
    /// to be one ends the walk.
    #[test]
    fn each_message_in_a_datagram_is_named() {
        let datagram = [
            message(libc::RTM_DELADDR, 5),
            message(libc::RTM_NEWROUTE, 8),
            message(libc::RTM_DELRULE, 12),
            message(3, 0),
        ];
        assert_eq!(
            kinds(&datagram.concat()).collect::<Vec<_>>(),
            ["del_addr", "new_route", "del_rule", "other"]
        );
        let mut short = message(libc::RTM_NEWLINK, 0);
        short[..4].copy_from_slice(&8u32.to_ne_bytes());
        assert_eq!(kinds(&short).count(), 0);
    }
}
