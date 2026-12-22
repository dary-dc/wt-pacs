//! The local side of a path: which address the OS routes to the server from, and a socket that reports its first
//! datagram in and each failed send.

use std::io::{self, IoSliceMut};
use std::net::{IpAddr, SocketAddr, UdpSocket};
use std::pin::Pin;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::task::{Context, Poll};
use std::time::Instant;
use tokio::sync::mpsc::UnboundedSender;
use wtransport::quinn::udp::{RecvMeta, Transmit, UdpSocketState};
use wtransport::quinn::{self, AsyncUdpSocket, UdpPoller};

pub enum SocketEvent {
    Answered { socket: u32, at: Instant },
    SendFailed { socket: u32, at: Instant, err: io::Error },
}

/// The source address the OS would use toward `server` now; an error while it has no route.
pub fn route_source(server: SocketAddr) -> io::Result<IpAddr> {
    let probe = UdpSocket::bind((unspecified(server), 0))?;
    probe.connect(server)?;
    Ok(probe.local_addr()?.ip())
}

/// Whether `source` is still one of this host's addresses: false once its network is gone.
pub fn still_assigned(source: IpAddr) -> bool {
    UdpSocket::bind((source, 0)).is_ok()
}

/// The address that binds a socket to no network, so the OS picks its source per datagram.
pub fn unspecified(server: SocketAddr) -> IpAddr {
    if server.is_ipv6() { [0u16; 8].into() } else { [0u8; 4].into() }
}

/// A socket bound to `source`, so its datagrams leave from that address whatever the routes do later.
pub fn bind(source: IpAddr, tag: u32, events: UnboundedSender<SocketEvent>) -> io::Result<Arc<dyn AsyncUdpSocket>> {
    let socket = UdpSocket::bind((source, 0))?;
    let sender = socket.try_clone()?;
    let state = UdpSocketState::new((&sender).into())?;
    let runtime = quinn::default_runtime().ok_or_else(|| io::Error::other("no async runtime"))?;
    let inner = runtime.wrap_udp_socket(socket)?;
    Ok(Arc::new(Watched { inner, sender, state, tag, events, heard: AtomicBool::new(false) }))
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
                let _ = self.events.send(SocketEvent::SendFailed { socket: self.tag, at: Instant::now(), err });
                Ok(())
            }
            Ok(()) => Ok(()),
        }
    }

    fn poll_recv(&self, cx: &mut Context, bufs: &mut [IoSliceMut<'_>], meta: &mut [RecvMeta]) -> Poll<io::Result<usize>> {
        let polled = self.inner.poll_recv(cx, bufs, meta);
        if matches!(polled, Poll::Ready(Ok(n)) if n > 0) && !self.heard.swap(true, Ordering::Relaxed) {
            let _ = self.events.send(SocketEvent::Answered { socket: self.tag, at: Instant::now() });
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
        let socket = bind([127, 0, 0, 1].into(), 7, events).unwrap();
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
            assert!(matches!(seen.try_recv(), Ok(SocketEvent::SendFailed { socket: 7, .. })));
        }
        assert!(seen.try_recv().is_err());
    }
}
