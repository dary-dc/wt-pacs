//! A session over raw QUIC: `docs/WIRE.md`'s control stream and envelopes, on its own ALPN.
//! `docs/WIRE.md` §The raw QUIC mapping.

use anyhow::{anyhow, bail, Context, Result};
use bytes::Bytes;
use fod::{check_fod_len, decode_fod_body, encode_fod_msg, FodMsg};
use frame_envelope::{envelope_len, FRAME_HEAD_LEN, INDEX_LEN};
use std::sync::Arc;
use std::time::{Duration, Instant};
use tokio::io::{AsyncRead, AsyncReadExt};
use tokio::sync::{mpsc, Semaphore};
use wtransport::quinn;
use wtransport::tls::client::{build_default_tls_config, ServerHashVerification};
use wtransport::tls::{rustls::RootCertStore, Sha256Digest};

pub const ALPN: &[u8] = b"wt-pacs/1";

/// Half the 30 s idle timeout both ends default to. `docs/adr/transport-idle-sessions.md` §The native client.
const KEEP_ALIVE: Duration = Duration::from_secs(15);

/// The receive credit the client grants, in bytes; Chromium's by default. `docs/native/README.md` §8.6.
pub struct Windows {
    pub stream: u64,
    pub connection: u64,
}

impl Default for Windows {
    fn default() -> Self {
        Self { stream: 6 << 20, connection: 15 << 20 }
    }
}

pub enum Event {
    /// `at` is when the envelope's last byte was read.
    Frame { index: u32, body: Bytes, at: Instant },
    Refused { frame: u32, reason: String },
}

pub struct Session {
    endpoint: quinn::Endpoint,
    connection: quinn::Connection,
    control: quinn::SendStream,
    events: mpsc::Receiver<Result<Event>>,
}

/// The server's `cert_sha256=`, 64 hex digits.
pub fn cert_hash(hex: &str) -> Result<[u8; 32]> {
    let bytes = (0..32).map(|i| hex.get(2 * i..2 * i + 2).and_then(|b| u8::from_str_radix(b, 16).ok()));
    bytes.collect::<Option<Vec<u8>>>().and_then(|h| h.try_into().ok()).context("--cert-sha256 is not 64 hex digits")
}

/// `url` is `https://host:port/`, as the server's banner prints it.
pub async fn dial(url: &str, cert_sha256: [u8; 32], windows: &Windows) -> Result<Session> {
    connect(url, cert_sha256, windows, ALPN, Semaphore::MAX_PERMITS).await
}

/// As `dial`, but a stream's reader stops once `held` events wait unread, so a slow consumer reaches the wire as
/// flow control.
pub async fn dial_bounded(url: &str, cert_sha256: [u8; 32], windows: &Windows, held: usize) -> Result<Session> {
    connect(url, cert_sha256, windows, ALPN, held).await
}

async fn connect(url: &str, cert_sha256: [u8; 32], windows: &Windows, alpn: &[u8], held: usize) -> Result<Session> {
    let authority = url.strip_prefix("https://").context("the URL is not https://")?.trim_end_matches('/');
    let addr = tokio::net::lookup_host(authority).await?.next().context("no address for the URL")?;
    let host = authority.rsplit_once(':').map_or(authority, |(host, _)| host).trim_matches(['[', ']']);
    let pin = ServerHashVerification::new([Sha256Digest::new(cert_sha256)]);
    let mut tls = build_default_tls_config(Arc::new(RootCertStore::empty()), Some(Arc::new(pin)));
    tls.alpn_protocols = vec![alpn.to_vec()];
    let mut transport = quinn::TransportConfig::default();
    transport.stream_receive_window(quinn::VarInt::from_u64(windows.stream)?);
    transport.receive_window(quinn::VarInt::from_u64(windows.connection)?);
    transport.keep_alive_interval(Some(KEEP_ALIVE));
    let mut config = quinn::ClientConfig::new(Arc::new(quinn::crypto::rustls::QuicClientConfig::try_from(tls)?));
    config.transport_config(Arc::new(transport));

    let endpoint = quinn::Endpoint::client(if addr.is_ipv6() { "[::]:0" } else { "0.0.0.0:0" }.parse()?)?;
    let connection = endpoint.connect_with(config, addr, host)?.await.context("handshake")?;
    let (control, recv) = connection.open_bi().await.context("open control bidi")?;
    let (tx, events) = mpsc::channel(held);
    tokio::spawn(refusals(recv, tx.clone()));
    tokio::spawn(media(connection.clone(), tx));
    Ok(Session { endpoint, connection, control, events })
}

/// Distinct frames as inclusive ranges in their order, each a run of neighbours in one direction.
pub fn ranges(frames: &[u32]) -> Vec<[u32; 2]> {
    let mut out: Vec<[u32; 2]> = Vec::new();
    for &i in frames {
        match out.last_mut() {
            Some(r) if i.abs_diff(r[1]) == 1 && (r[0] == r[1] || (r[1] > r[0]) == (i > r[1])) => r[1] = i,
            _ => out.push([i, i]),
        }
    }
    out
}

impl Session {
    /// The whole list, replacing the last; `resend` names the frames of it had on this connection. `docs/WIRE.md` §The list
    pub async fn want(&mut self, list: &[u32], resend: Vec<u32>) -> Result<()> {
        self.send(&FodMsg::Want { order: ranges(list), resend }).await
    }

    /// `None` once the session has ended and every frame read has been handed on.
    pub async fn next(&mut self) -> Option<Result<Event>> {
        let event = self.events.recv().await;
        if let Some(Ok(Event::Frame { index, at, .. })) = &event {
            crate::count::hop(*index);
            crate::count::stamp("stream", *at);
        }
        event
    }

    /// Waits, at most a second, for the close to leave: a process that exits first may never send it.
    pub async fn close(self) {
        self.connection.close(0u32.into(), b"done");
        let _ = tokio::time::timeout(Duration::from_secs(1), self.endpoint.wait_idle()).await;
    }

    async fn send(&mut self, msg: &FodMsg) -> Result<()> {
        self.control.write_all(&encode_fod_msg(msg)?).await.context("write FoD")
    }
}

/// `media` holds a clone of the connection, so without this a dropped session goes on being sent what it asked.
impl Drop for Session {
    fn drop(&mut self) {
        self.connection.close(0u32.into(), b"done");
    }
}

/// Every uni the server opens, each read on its own, so a frame waits on no other stream.
async fn media(connection: quinn::Connection, tx: mpsc::Sender<Result<Event>>) {
    while let Ok(mut uni) = connection.accept_uni().await {
        let tx = tx.clone();
        tokio::spawn(async move {
            loop {
                let event = match read_envelope(&mut uni).await {
                    Ok(Some((index, body))) => {
                        crate::count::touch(index);
                        Ok(Event::Frame { index, body, at: Instant::now() })
                    }
                    Ok(None) => return,
                    Err(err) => Err(err),
                };
                let failed = event.is_err();
                if tx.send(event).await.is_err() || failed {
                    return;
                }
            }
        });
    }
}

/// The server's `frame_error`s; it sends nothing else on the control stream.
async fn refusals(mut recv: quinn::RecvStream, tx: mpsc::Sender<Result<Event>>) {
    loop {
        let event = match read_fod(&mut recv).await {
            Ok(Some(FodMsg::FrameError { frame_index, reason })) => Ok(Event::Refused { frame: frame_index, reason }),
            Ok(Some(msg)) => Err(anyhow!("the server sent {msg:?} on the control stream")),
            Ok(None) => return,
            Err(err) => Err(err),
        };
        let failed = event.is_err();
        if tx.send(event).await.is_err() || failed {
            return;
        }
    }
}

/// `None` when the stream ended between envelopes; an end inside one names its frame. `docs/CLIENTS.md` §A truncated frame is a failure.
async fn read_envelope(stream: &mut (impl AsyncRead + Unpin)) -> Result<Option<(u32, Bytes)>> {
    let mut head = [0u8; FRAME_HEAD_LEN];
    match read_up_to(stream, &mut head).await? {
        0 => return Ok(None),
        FRAME_HEAD_LEN => {}
        n => bail!("the stream ended {n} bytes into an envelope's head"),
    }
    let len = envelope_len(head[..4].try_into()?).map_err(|e| anyhow!(e))?;
    let index = u32::from_be_bytes(head[4..].try_into()?);
    let mut body = vec![0u8; len - INDEX_LEN];
    let n = read_up_to(stream, &mut body).await?;
    if n < body.len() {
        bail!("frame {index} truncated: the stream ended after {n} of its {} bytes", body.len());
    }
    Ok(Some((index, body.into())))
}

async fn read_fod(recv: &mut quinn::RecvStream) -> Result<Option<FodMsg>> {
    let mut len = [0u8; 4];
    match read_up_to(recv, &mut len).await? {
        0 => return Ok(None),
        4 => {}
        n => bail!("the control stream ended {n} bytes into a FoD length"),
    }
    let len = u32::from_le_bytes(len) as usize;
    check_fod_len(len)?;
    let mut body = vec![0u8; len];
    if read_up_to(recv, &mut body).await? < len {
        bail!("the control stream ended inside a FoD message");
    }
    decode_fod_body(&body).map(Some)
}

/// How many bytes of `buf` were filled before the stream ended.
async fn read_up_to(stream: &mut (impl AsyncRead + Unpin), buf: &mut [u8]) -> Result<usize> {
    let mut filled = 0;
    while filled < buf.len() {
        match stream.read(&mut buf[filled..]).await? {
            0 => break,
            n => filled += n,
        }
    }
    Ok(filled)
}

#[cfg(test)]
pub(crate) mod tests {
    use super::*;
    use clap::Parser;
    use frame_envelope::frame_head;
    use std::path::{Path, PathBuf};

    const FIXTURE: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/../../fixtures/us_cine_smoke/us_cine_smoke.sbnd");

    /// Envelopes then an end between them read whole and in order; an end inside the head or the
    /// codestream is an error, and inside the codestream it names the frame.
    #[tokio::test]
    async fn an_envelope_is_read_whole_or_named_as_truncated() {
        let mut wire = Vec::new();
        for (index, body) in [(7u32, &b"seven"[..]), (2, b"")] {
            wire.extend_from_slice(&frame_head(index, body.len() as u32));
            wire.extend_from_slice(body);
        }
        let mut stream = &wire[..];
        assert_eq!(read_envelope(&mut stream).await.unwrap(), Some((7, Bytes::from_static(b"seven"))));
        assert_eq!(read_envelope(&mut stream).await.unwrap(), Some((2, Bytes::new())));
        assert_eq!(read_envelope(&mut stream).await.unwrap(), None);

        let cut = read_envelope(&mut &wire[..FRAME_HEAD_LEN + 3]).await.expect_err("a cut codestream was taken");
        assert!(cut.to_string().contains("frame 7 truncated"), "{cut}");
        assert!(read_envelope(&mut &wire[..5]).await.is_err(), "a cut head was taken");
    }

    #[derive(Parser)]
    struct Server {
        #[command(flatten)]
        serve: series_server::ServeConfig,
    }

    /// The server on `series`, on a loopback port, with a fresh certificate; its URL and pin.
    pub(crate) async fn serve(dir: &Path, series: &Path) -> (String, [u8; 32]) {
        serve_with(dir, series, &[]).await
    }

    /// As `serve`, the server given `flags` too.
    pub(crate) async fn serve_with(dir: &Path, series: &Path, flags: &[&str]) -> (String, [u8; 32]) {
        let hash = certify(dir).await;
        let server = series_server::BoundServer::bind(config(dir, series, 0, flags)).await.expect("server bound");
        let addr = server.local_addr().expect("server address");
        tokio::spawn(server.serve(std::future::pending()));
        (format!("https://{addr}/"), hash)
    }

    /// A fresh certificate and key in `dir`; the certificate's pin.
    async fn certify(dir: &Path) -> [u8; 32] {
        let _ = wtransport::tls::rustls::crypto::ring::default_provider().install_default();
        let identity = wtransport::Identity::self_signed(["localhost", "127.0.0.1"]).expect("certificate");
        identity.certificate_chain().store_pemfile(dir.join("cert.pem")).await.expect("cert.pem");
        identity.private_key().store_secret_pemfile(dir.join("key.pem")).await.expect("key.pem");
        *identity.certificate_chain().as_slice()[0].hash().as_ref()
    }

    fn config(dir: &Path, series: &Path, port: u16, flags: &[&str]) -> series_server::ServeConfig {
        let [cert, key] = ["cert.pem", "key.pem"].map(|name| dir.join(name).display().to_string());
        let (series, port) = (series.display().to_string(), port.to_string());
        let args = ["s", "--series", &series, "--port", &port, "--bind", "127.0.0.1", "--raw-quic"];
        Server::parse_from([&args[..], &["--cert-pem", &cert, "--key-pem", &key], flags].concat()).serve
    }

    pub(crate) fn temp_dir(name: &str) -> PathBuf {
        let dir = std::env::temp_dir().join(format!("native-client-{name}-{}", std::process::id()));
        std::fs::create_dir_all(&dir).expect("tmpdir");
        dir
    }

    fn bundle_frames() -> Vec<Vec<u8>> {
        use std::os::unix::fs::FileExt;
        let file = std::fs::File::open(FIXTURE).expect("fixture");
        let layout = series_bundle::read_layout(&file).expect("layout");
        let read = |&(offset, len): &(u64, u32)| {
            let mut frame = vec![0; len as usize];
            file.read_exact_at(&mut frame, offset).expect("frame");
            frame
        };
        layout.index.iter().map(read).collect()
    }

    /// A list goes out as the page's ranges: each run of neighbours in one direction one range, a frame alone `[i, i]`.
    #[test]
    fn a_list_is_its_runs_in_one_direction() {
        assert_eq!(ranges(&[24, 25, 26, 23, 22, 20, 7]), [[24, 26], [23, 22], [20, 20], [7, 7]]);
        assert_eq!(ranges(&[5, 4, 5, 6]), [[5, 4], [5, 6]]);
        assert_eq!(ranges(&[]), Vec::<[u32; 2]>::new());
    }

    /// What each client is sent, one at a time: a list of the whole series, then lists of one frame out of
    /// order, each naming its frame in `resend`; and how many frames each brings.
    fn phases() -> [(FodMsg, usize); 4] {
        let again = |frame| (FodMsg::Want { order: vec![[frame, frame]], resend: vec![frame] }, 1);
        [(FodMsg::Want { order: vec![[0, 2]], resend: vec![] }, 3), again(2), again(0), again(1)]
    }

    /// `(index, codestream)` in phase order; per-frame streams may land in any order within a list.
    async fn native_frames(url: &str, hash: [u8; 32]) -> Vec<(u32, Vec<u8>)> {
        let windows = Windows::default();
        let mut session = until_up(|| dial(url, hash, &windows)).await;
        let mut got = Vec::new();
        for (msg, frames) in phases() {
            session.send(&msg).await.expect("FoD");
            let mut phase = Vec::new();
            while phase.len() < frames {
                phase.push(next_frame(&mut session).await);
            }
            phase.sort();
            got.extend(phase);
        }
        session.want(&[99], vec![]).await.expect("want");
        let refused = tokio::time::timeout(Duration::from_secs(10), session.next()).await.expect("no refusal");
        assert!(matches!(refused, Some(Ok(Event::Refused { frame: 99, .. }))), "an out-of-range frame was not refused by name");
        session.close().await;
        got
    }

    async fn next_frame(session: &mut Session) -> (u32, Vec<u8>) {
        match tokio::time::timeout(Duration::from_secs(10), session.next()).await.expect("a frame stalled") {
            Some(Ok(Event::Frame { index, body, .. })) => (index, body.to_vec()),
            Some(Ok(Event::Refused { frame, reason })) => panic!("frame {frame} refused: {reason}"),
            Some(Err(err)) => panic!("{err:#}"),
            None => panic!("the session ended"),
        }
    }

    /// The same phases over a WebTransport session, its unis read in the order the server opened them.
    async fn webtransport_frames(url: &str, hash: [u8; 32]) -> Vec<(u32, Vec<u8>)> {
        use wtransport::{ClientConfig, Endpoint};
        let config = ClientConfig::builder()
            .with_bind_config(wtransport::config::IpBindConfig::InAddrAnyV4)
            .with_server_certificate_hashes([Sha256Digest::new(hash)])
            .build();
        let endpoint = Endpoint::client(config).expect("client");
        let connection = until_up(|| endpoint.connect(url)).await;
        let (mut control, _recv) = connection.open_bi().await.expect("bi").await.expect("bi ready");
        let (mut got, mut uni) = (Vec::new(), None);
        for (msg, frames) in phases() {
            control.write_all(&encode_fod_msg(&msg).unwrap()).await.expect("FoD");
            let mut phase = Vec::new();
            while phase.len() < frames {
                let stream = match &mut uni {
                    Some(stream) => stream,
                    None => uni.insert(connection.accept_uni().await.expect("uni")),
                };
                match read_envelope(stream).await.expect("envelope") {
                    Some((index, body)) => phase.push((index, body.to_vec())),
                    None => uni = None,
                }
            }
            phase.sort();
            got.extend(phase);
        }
        connection.close(0u32.into(), b"done");
        got
    }

    pub(crate) async fn until_up<T, E: std::fmt::Debug, F: std::future::Future<Output = Result<T, E>>>(dial: impl Fn() -> F) -> T {
        for _ in 0..50 {
            match dial().await {
                Ok(up) => return up,
                Err(_) => tokio::time::sleep(Duration::from_millis(100)).await,
            }
        }
        panic!("the server never answered");
    }

    /// **The two ALPNs get the same bytes.** On the committed fixture, a list of the series and out-of-order
    /// lists of one frame had before reach the native client over raw QUIC exactly as they reach a
    /// WebTransport client from the same server, each frame byte-identical to the bundle's; an
    /// out-of-range frame is refused by name. `docs/native/README.md` §8.5.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn the_native_client_gets_webtransports_bytes() {
        let bundle = bundle_frames();
        let dir = temp_dir("alpns");
        let (url, hash) = serve(&dir, Path::new(FIXTURE)).await;
        let native = native_frames(&url, hash).await;
        let webtransport = webtransport_frames(&url, hash).await;
        std::fs::remove_dir_all(&dir).ok();
        assert_eq!(native, webtransport, "the native client got other bytes than WebTransport");
        let order: Vec<u32> = native.iter().map(|(index, _)| *index).collect();
        assert_eq!(order, [0, 1, 2, 2, 0, 1], "not the frames asked");
        for (index, body) in &native {
            assert_eq!(body, &bundle[*index as usize], "frame {index} is not the bundle's");
        }
    }

    /// **A session dropped mid-list closes its connection, and only its own.** As the trial apps hand over at a
    /// network change: a second session dialled, the first one's task aborted while the server writes its list; the first
    /// connection is closed by the client within 5 s, the second stays open.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_dropped_session_closes_its_connection() {
        let dir = temp_dir("dropped");
        let (url, hash) = serve(&dir, Path::new(FIXTURE)).await;
        let windows = Windows::default();
        let mut old = until_up(|| dial(&url, hash, &windows)).await;
        old.want(&[0, 1, 2], vec![]).await.expect("want");
        next_frame(&mut old).await;
        let (old_connection, new) = (old.connection.clone(), until_up(|| dial(&url, hash, &windows)).await);
        let task = tokio::spawn(async move { let _old = old; std::future::pending::<()>().await });
        task.abort();
        let closed = tokio::time::timeout(Duration::from_secs(5), old_connection.closed()).await;
        std::fs::remove_dir_all(&dir).ok();
        assert!(matches!(closed, Ok(quinn::ConnectionError::LocallyClosed)), "the old connection was left open: {closed:?}");
        assert!(new.connection.close_reason().is_none(), "the new connection was closed too");
    }

    /// **A session outlives a read longer than both idle timeouts, the server unchanged.** Dialled on
    /// the server's defaults, asked nothing for 35 s (past quinn's 30 s on both ends), then asked a
    /// frame: the frame comes on the same connection. `docs/adr/transport-idle-sessions.md` §The native client.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_quiet_session_outlives_the_idle_timeout() {
        let dir = temp_dir("quiet");
        let (url, hash) = serve(&dir, Path::new(FIXTURE)).await;
        let windows = Windows::default();
        let mut session = until_up(|| dial(&url, hash, &windows)).await;
        tokio::time::sleep(Duration::from_secs(35)).await;
        let lost = session.connection.close_reason();
        let asked = session.want(&[1], vec![]).await;
        let frame = if lost.is_none() && asked.is_ok() { Some(next_frame(&mut session).await.0) } else { None };
        std::fs::remove_dir_all(&dir).ok();
        assert_eq!(frame, Some(1), "the quiet session was lost: {lost:?}, {asked:?}");
    }

    /// **A restarted server ends the session its predecessor held.** The server dies sending nothing (its runtime
    /// dropped, as when its close is lost) and starts again on the same port and key file; the session it held ends at
    /// the client's next list within 5 s, not at the 30 s idle timeout. `docs/transport/evidence/server-restart.md`.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn a_restarted_server_resets_its_predecessors_session() {
        let dir = temp_dir("restart");
        let hash = certify(&dir).await;
        let (bound, addr) = std::sync::mpsc::channel();
        let (kill, killed) = tokio::sync::oneshot::channel::<()>();
        let first = std::thread::spawn({
            let config = config(&dir, Path::new(FIXTURE), 0, &[]);
            move || {
                let runtime = tokio::runtime::Builder::new_current_thread().enable_all().build().expect("runtime");
                runtime.block_on(async {
                    let server = series_server::BoundServer::bind(config).await.expect("server bound");
                    bound.send(server.local_addr().expect("server address")).expect("the test waits");
                    tokio::select! {
                        _ = server.serve(std::future::pending()) => {}
                        _ = killed => {}
                    }
                });
            }
        });
        let addr = addr.recv().expect("the first server bound");
        let url = format!("https://{addr}/");
        let windows = Windows::default();
        let mut held = until_up(|| dial(&url, hash, &windows)).await;
        held.want(&[0], vec![]).await.expect("want");
        next_frame(&mut held).await;

        kill.send(()).expect("the first server is running");
        tokio::task::spawn_blocking(move || first.join()).await.expect("join").expect("the first server panicked");
        let again = series_server::BoundServer::bind(config(&dir, Path::new(FIXTURE), addr.port(), &[])).await.expect("rebound");
        tokio::spawn(again.serve(std::future::pending()));
        until_up(|| dial(&url, hash, &windows)).await.close().await;

        let asked = std::time::Instant::now();
        let _ = held.want(&[1], vec![]).await;
        let ended = tokio::time::timeout(Duration::from_secs(5), async { while let Some(Ok(_)) = held.next().await {} }).await;
        std::fs::remove_dir_all(&dir).ok();
        assert!(ended.is_ok(), "the held session outlived the restart by {:?}", asked.elapsed());
        let reason = held.connection.close_reason();
        assert!(matches!(reason, Some(quinn::ConnectionError::Reset)), "ended as {reason:?}");
    }

    /// A client offering an ALPN the server does not is refused in the handshake with
    /// `no_application_protocol`, 0x178 (RFC 9001 §8.1). `docs/WIRE.md` §The raw QUIC mapping.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn an_unknown_alpn_is_refused_in_the_handshake() {
        let dir = temp_dir("alpn");
        let (url, hash) = serve(&dir, Path::new(FIXTURE)).await;
        let windows = Windows::default();
        until_up(|| dial(&url, hash, &windows)).await.close().await;
        let refused = connect(&url, hash, &windows, b"wt-pacs/0", 1).await.err().expect("an unknown ALPN was served");
        std::fs::remove_dir_all(&dir).ok();
        let code = refused.chain().find_map(|e| match e.downcast_ref() {
            Some(quinn::ConnectionError::ConnectionClosed(close)) => Some(u64::from(close.error_code)),
            _ => None,
        });
        assert_eq!(code, Some(0x178), "refused as {refused:#}");
    }
}
