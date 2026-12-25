//! The local side of a path: which address and network the OS routes to the server from, and a socket that reports
//! its first datagram in and each failed send.

use std::io::{self, IoSliceMut};
use std::net::{IpAddr, SocketAddr, UdpSocket};
use std::os::fd::AsRawFd;
use std::pin::Pin;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::task::{Context, Poll};
use std::time::Instant;
use tokio::sync::mpsc::UnboundedSender;
use wtransport::quinn::udp::{RecvMeta, Transmit, UdpSocketState};
use wtransport::quinn::{self, AsyncUdpSocket, UdpPoller};

/// Android's network number, netd's `netId`: the low 16 bits of a socket's mark.
pub type NetId = u32;

pub enum SocketEvent {
    Answered {
        socket: u32,
        at: Instant,
    },
    SendFailed {
        socket: u32,
        at: Instant,
        err: io::Error,
    },
}

#[derive(Clone, Copy, PartialEq, Debug)]
pub struct Path {
    pub source: IpAddr,
    /// Android only: `None` elsewhere, and where netd left the probe unmarked.
    pub network: Option<NetId>,
}

impl std::fmt::Display for Path {
    fn fmt(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
        match self.network {
            Some(n) => write!(f, "{}@net{n}", self.source),
            None => write!(f, "{}", self.source),
        }
    }
}

/// The path the OS would use toward `server` now, on `network` or else the default one; an error while it has no
/// route. On Android netd marks an unmarked socket at `connect` with the default network's number
/// (`lab/switch-client/README.md` §The phone).
pub fn route(server: SocketAddr, network: Option<NetId>) -> io::Result<Path> {
    let probe = UdpSocket::bind((unspecified(server), 0))?;
    if let Some(n) = network {
        set_network(&probe, n)?;
    }
    probe.connect(server)?;
    Ok(Path {
        source: probe.local_addr()?.ip(),
        network: network.or(marked(&probe)?),
    })
}

/// The first of `sources` this host still holds: the route lookup's stand-in where one host cannot route to itself
/// off loopback (`docs/transport/evidence/native-change-on-apple.md` §2).
pub fn first_held(sources: &[IpAddr]) -> io::Result<Path> {
    let source = sources.iter().copied().find(|&s| still_assigned(s));
    source
        .map(|source| Path {
            source,
            network: None,
        })
        .ok_or_else(|| io::Error::new(io::ErrorKind::NotFound, "no source held"))
}

/// Whether `source` is still one of this host's addresses: false once its network is gone.
pub fn still_assigned(source: IpAddr) -> bool {
    UdpSocket::bind((source, 0)).is_ok()
}

/// The address that binds a socket to no network, so the OS picks its source per datagram.
pub fn unspecified(server: SocketAddr) -> IpAddr {
    if server.is_ipv6() {
        [0u16; 8].into()
    } else {
        [0u8; 4].into()
    }
}

/// A socket bound to `path`'s address and network, so its datagrams leave from there whatever the routes do later.
pub fn bind(
    path: Path,
    tag: u32,
    events: UnboundedSender<SocketEvent>,
) -> io::Result<Arc<dyn AsyncUdpSocket>> {
    let socket = UdpSocket::bind((path.source, 0))?;
    if let Some(n) = path.network {
        set_network(&socket, n)?;
    }
    let sender = socket.try_clone()?;
    let state = UdpSocketState::new((&sender).into())?;
    let runtime = quinn::default_runtime().ok_or_else(|| io::Error::other("no async runtime"))?;
    let inner = runtime.wrap_udp_socket(socket)?;
    Ok(Arc::new(Watched {
        inner,
        sender,
        state,
        tag,
        events,
        heard: AtomicBool::new(false),
    }))
}

#[cfg(not(any(target_os = "linux", target_os = "android")))]
fn marked(_: &UdpSocket) -> io::Result<Option<NetId>> {
    Ok(None)
}

#[cfg(any(target_os = "linux", target_os = "android"))]
fn marked(socket: &UdpSocket) -> io::Result<Option<NetId>> {
    let mut mark: u32 = 0;
    let mut len = std::mem::size_of::<u32>() as libc::socklen_t;
    // SAFETY: `mark` and `len` outlive the call and `len` is `mark`'s size.
    let read = unsafe {
        libc::getsockopt(
            socket.as_raw_fd(),
            libc::SOL_SOCKET,
            libc::SO_MARK,
            (&mut mark as *mut u32).cast(),
            &mut len,
        )
    };
    if read != 0 {
        return Err(io::Error::last_os_error());
    }
    Ok(network_of(mark))
}

/// A mark's network: its low 16 bits (netd's `Fwmark`), none when they are 0.
fn network_of(mark: u32) -> Option<NetId> {
    Some(mark & 0xffff).filter(|&n| n != 0)
}

#[cfg(target_os = "android")]
fn set_network(socket: &UdpSocket, network: NetId) -> io::Result<()> {
    #[link(name = "android")]
    extern "C" {
        fn android_setsocknetwork(network: u64, fd: libc::c_int) -> libc::c_int;
    }
    let handle = (u64::from(network) << 32) | 0xcafe_d00d;
    // SAFETY: the descriptor is open for the call, which only sets its mark through netd.
    if unsafe { android_setsocknetwork(handle, socket.as_raw_fd()) } == 0 {
        Ok(())
    } else {
        Err(io::Error::last_os_error())
    }
}

#[cfg(not(target_os = "android"))]
fn set_network(_: &UdpSocket, _: NetId) -> io::Result<()> {
    Err(io::Error::new(
        io::ErrorKind::Unsupported,
        "a network number is Android's",
    ))
}

/// quinn's own socket logs and drops every send error but `WouldBlock` (quinn-udp 0.5.16 `UdpSocketState::send`), so
/// sends go through `sender`, a second handle on the same socket, and `inner` takes only what would block.
#[derive(Debug)]
struct Watched {
    inner: Arc<dyn AsyncUdpSocket>,
    sender: UdpSocket,
    state: UdpSocketState,
    tag: u32,
    events: UnboundedSender<SocketEvent>,
    heard: AtomicBool,
}

impl AsyncUdpSocket for Watched {
    fn create_io_poller(self: Arc<Self>) -> Pin<Box<dyn UdpPoller>> {
        self.inner.clone().create_io_poller()
    }

    fn try_send(&self, transmit: &Transmit) -> io::Result<()> {
        match self.state.try_send((&self.sender).into(), transmit) {
            Err(err) if err.kind() == io::ErrorKind::WouldBlock => self.inner.try_send(transmit),
            Err(err) if err.raw_os_error() == Some(libc::EMSGSIZE) => Ok(()),
            Err(err) => {
                let _ = self.events.send(SocketEvent::SendFailed {
                    socket: self.tag,
                    at: Instant::now(),
                    err,
                });
                Ok(())
            }
            Ok(()) => Ok(()),
        }
    }

    fn poll_recv(
        &self,
        cx: &mut Context,
        bufs: &mut [IoSliceMut<'_>],
        meta: &mut [RecvMeta],
    ) -> Poll<io::Result<usize>> {
        let polled = self.inner.poll_recv(cx, bufs, meta);
        if matches!(polled, Poll::Ready(Ok(n)) if n > 0)
            && !self.heard.swap(true, Ordering::Relaxed)
        {
            let _ = self.events.send(SocketEvent::Answered {
                socket: self.tag,
                at: Instant::now(),
            });
        }
        polled
    }

    fn local_addr(&self) -> io::Result<SocketAddr> {
        self.inner.local_addr()
    }

    fn max_transmit_segments(&self) -> usize {
        self.state.max_gso_segments()
    }

    fn max_receive_segments(&self) -> usize {
        self.inner.max_receive_segments()
    }

    fn may_fragment(&self) -> bool {
        self.inner.may_fragment()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Each send the kernel refuses (a loopback source toward a documentation address) reaches the run as an
    /// event, and quinn is told it went, as its own socket would tell it.
    #[tokio::test]
    async fn each_refused_send_is_reported() {
        let (events, mut seen) = tokio::sync::mpsc::unbounded_channel();
        let socket = bind(
            Path {
                source: [127, 0, 0, 1].into(),
                network: None,
            },
            7,
            events,
        )
        .unwrap();
        let transmit = Transmit {
            destination: "192.0.2.1:9".parse().unwrap(),
            ecn: None,
            contents: b"x",
            segment_size: None,
            src_ip: None,
        };
        assert!(socket.try_send(&transmit).is_ok());
        assert!(socket.try_send(&transmit).is_ok());
        for _ in 0..2 {
            assert!(matches!(
                seen.try_recv(),
                Ok(SocketEvent::SendFailed { socket: 7, .. })
            ));
        }
        assert!(seen.try_recv().is_err());
    }

    /// A mark's network is its low 16 bits alone, and a mark whose low 16 bits are 0 names none.
    #[test]
    fn a_marks_network_is_its_low_16_bits() {
        assert_eq!(network_of(0x000f_0064), Some(100));
        assert_eq!(network_of(0x0003_0000), None);
        assert_eq!(network_of(0), None);
    }

    /// Off Android a probe carries no network: the route to loopback is loopback's address, unmarked, and asking
    /// for a network number is refused rather than ignored.
    #[test]
    fn a_network_number_is_androids_alone() {
        let server: SocketAddr = "127.0.0.1:9".parse().unwrap();
        assert_eq!(
            route(server, None).unwrap(),
            Path {
                source: [127, 0, 0, 1].into(),
                network: None
            }
        );
        assert_eq!(
            route(server, Some(100)).unwrap_err().kind(),
            io::ErrorKind::Unsupported
        );
        assert_eq!(
            Path {
                source: [10, 0, 0, 2].into(),
                network: Some(100)
            }
            .to_string(),
            "10.0.0.2@net100"
        );
    }

    /// An address stays while the host still has it: loopback does, a documentation address never does.
    /// The first source the host holds is the path, skipping one it does not; with none held there is no path.
    #[test]
    fn the_first_held_source_is_the_path() {
        let gone: IpAddr = [10, 255, 255, 254].into();
        assert_eq!(
            first_held(&[gone, [127, 0, 0, 3].into()]).unwrap().source,
            IpAddr::from([127, 0, 0, 3])
        );
        assert!(first_held(&[gone]).is_err());
    }

    #[test]
    fn an_address_stays_while_the_host_has_it() {
        assert!(still_assigned([127, 0, 0, 1].into()));
        assert!(!still_assigned([192, 0, 2, 1].into()));
    }
}
