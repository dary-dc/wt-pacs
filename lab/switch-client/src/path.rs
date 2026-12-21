//! The local side of a path: which address the OS routes to the server from, and a socket that reports its first
//! datagram in.

use std::io::{self, IoSliceMut};
use std::net::{IpAddr, SocketAddr, UdpSocket};
use std::pin::Pin;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::task::{Context, Poll};
use std::time::Instant;
use tokio::sync::mpsc::UnboundedSender;
use wtransport::quinn::udp::{RecvMeta, Transmit};
use wtransport::quinn::{self, AsyncUdpSocket, UdpPoller};

/// The source address the OS would use toward `server` now; an error while it has no route.
pub fn route_source(server: SocketAddr) -> io::Result<IpAddr> {
    let probe = UdpSocket::bind(unspecified(server))?;
    probe.connect(server)?;
    Ok(probe.local_addr()?.ip())
}

fn unspecified(server: SocketAddr) -> SocketAddr {
    let any: IpAddr = if server.is_ipv6() { [0u16; 8].into() } else { [0u8; 4].into() };
    (any, 0).into()
}

/// A socket bound to `source`, so its datagrams leave from that address whatever the routes do later; the first
/// datagram it receives sends `tag` and its time on `answered`.
pub fn bind(source: IpAddr, tag: u32, answered: UnboundedSender<(u32, Instant)>) -> io::Result<Arc<dyn AsyncUdpSocket>> {
    let socket = UdpSocket::bind((source, 0))?;
    let runtime = quinn::default_runtime().ok_or_else(|| io::Error::other("no async runtime"))?;
    let inner = runtime.wrap_udp_socket(socket)?;
    Ok(Arc::new(FirstIn { inner, tag, answered, seen: AtomicBool::new(false) }))
}

#[derive(Debug)]
struct FirstIn {
    inner: Arc<dyn AsyncUdpSocket>,
    tag: u32,
    answered: UnboundedSender<(u32, Instant)>,
    seen: AtomicBool,
}

impl AsyncUdpSocket for FirstIn {
    fn create_io_poller(self: Arc<Self>) -> Pin<Box<dyn UdpPoller>> {
        self.inner.clone().create_io_poller()
    }

    fn try_send(&self, transmit: &Transmit) -> io::Result<()> {
        self.inner.try_send(transmit)
    }

    fn poll_recv(&self, cx: &mut Context, bufs: &mut [IoSliceMut<'_>], meta: &mut [RecvMeta]) -> Poll<io::Result<usize>> {
        let polled = self.inner.poll_recv(cx, bufs, meta);
        if matches!(polled, Poll::Ready(Ok(n)) if n > 0) && !self.seen.swap(true, Ordering::Relaxed) {
            let _ = self.answered.send((self.tag, Instant::now()));
        }
        polled
    }

    fn local_addr(&self) -> io::Result<SocketAddr> {
        self.inner.local_addr()
    }

    fn max_transmit_segments(&self) -> usize {
        self.inner.max_transmit_segments()
    }

    fn max_receive_segments(&self) -> usize {
        self.inner.max_receive_segments()
    }

    fn may_fragment(&self) -> bool {
        self.inner.may_fragment()
    }
}
