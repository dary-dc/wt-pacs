//! Lab only: files by HTTP/3 GET, a single `Range` honoured, on a quinn endpoint of its own built from the
//! sessions' `TransportTuning`. docs/transport/evidence/exact-frames-under-loss.md §5,
//! docs/transport/evidence/frames-over-http3.md

use crate::transport::tuning::TransportTuning;
use anyhow::{Context, Result};
use bytes::Bytes;
use http::{header, Method, Response, StatusCode};
use std::io::Write;
use std::net::{IpAddr, Ipv4Addr, SocketAddr};
use std::ops::Range;
use std::path::{Component, Path, PathBuf};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::{Arc, Mutex};
use std::time::{Duration, SystemTime, UNIX_EPOCH};
use tracing::{info, warn};
use wtransport::{quinn, Identity};

#[derive(clap::Args, Clone, Debug, Default, PartialEq)]
pub struct LabGet {
    /// Lab only: serve `--lab-get-file` or `--lab-get-root` by HTTP/3 on this UDP port.
    #[arg(long = "lab-get-port", id = "lab_get_port", value_name = "PORT", requires = "lab_get_source")]
    pub port: Option<u16>,
    /// Lab only: the file `--lab-get-port` serves at `/series.bin`, the series' frames as their envelopes concatenated.
    #[arg(long = "lab-get-file", id = "lab_get_file", value_name = "PATH", group = "lab_get_source", requires = "lab_get_port")]
    pub file: Option<PathBuf>,
    /// Lab only: a directory whose files `--lab-get-port` serves, each at its path under it.
    #[arg(long = "lab-get-root", id = "lab_get_root", value_name = "DIR", group = "lab_get_source", requires = "lab_get_port")]
    pub root: Option<PathBuf>,
    /// Lab only: a wait between the 64 KiB parts of every body, to hold a body open on a fast path.
    #[arg(long = "lab-get-pace-ms", id = "lab_get_pace_ms", value_name = "MS", requires = "lab_get_port")]
    pub pace_ms: Option<u64>,
    /// Lab only: JSON lines of each connection's client address at its start and each change, and each request.
    #[arg(long = "lab-get-rows", id = "lab_get_rows", value_name = "PATH", requires = "lab_get_port")]
    pub rows: Option<PathBuf>,
}

pub const PATH: &str = "/series.bin";

/// Bytes a `send_data` call carries.
const CHUNK: usize = 64 * 1024;

/// What a `Range` header asks of a file of `len` bytes.
#[derive(Debug, PartialEq)]
enum Span {
    Whole,
    Part(Range<u64>),
    Unsatisfiable,
}

/// `bytes=a-b` or `bytes=a-`, one range only; a last byte past the end is the end (RFC 9110 §14.1.2).
fn span(range: Option<&str>, len: u64) -> Span {
    let Some(range) = range else { return Span::Whole };
    let part = range.strip_prefix("bytes=").and_then(|r| r.split_once('-')).and_then(|(first, last)| {
        let first: u64 = first.parse().ok()?;
        let end = if last.is_empty() { len } else { last.parse::<u64>().ok()?.saturating_add(1).min(len) };
        (first < end).then_some(first..end)
    });
    part.map_or(Span::Unsatisfiable, Span::Part)
}

/// The head of one response to a file of `len` bytes (`None`: no such file) and the bytes of it its body carries.
fn answer(method: &Method, len: Option<u64>, range: Option<&str>) -> Result<(Response<()>, Option<Range<u64>>)> {
    let head = Response::builder()
        .header(header::ACCESS_CONTROL_ALLOW_ORIGIN, "*")
        .header(header::ACCESS_CONTROL_EXPOSE_HEADERS, "content-range, content-length")
        // Without it a cross-origin page's `nextHopProtocol` reads empty, and the arm's protocol goes unchecked.
        .header("timing-allow-origin", "*")
        .header(header::CACHE_CONTROL, "no-store");
    let (head, body) = match (method, len) {
        (&Method::OPTIONS, _) => (
            head.status(StatusCode::NO_CONTENT)
                .header(header::ACCESS_CONTROL_ALLOW_METHODS, "GET")
                .header(header::ACCESS_CONTROL_ALLOW_HEADERS, "range"),
            None,
        ),
        (&Method::GET, Some(len)) => match span(range, len) {
            Span::Whole => (head.status(StatusCode::OK).header(header::CONTENT_LENGTH, len), Some(0..len)),
            Span::Part(part) => (
                head.status(StatusCode::PARTIAL_CONTENT)
                    .header(header::CONTENT_RANGE, format!("bytes {}-{}/{len}", part.start, part.end - 1))
                    .header(header::CONTENT_LENGTH, part.end - part.start),
                Some(part),
            ),
            Span::Unsatisfiable => {
                (head.status(StatusCode::RANGE_NOT_SATISFIABLE).header(header::CONTENT_RANGE, format!("bytes */{len}")), None)
            }
        },
        _ => (head.status(StatusCode::NOT_FOUND), None),
    };
    Ok((head.body(())?, body))
}

/// What the endpoint serves: one file at `PATH`, or a directory's files at their paths.
enum Files {
    One(Bytes),
    Root(PathBuf),
}

impl Files {
    async fn get(&self, path: &str) -> Option<Bytes> {
        match self {
            Files::One(body) => (path == PATH).then(|| body.clone()),
            Files::Root(root) => tokio::fs::read(root.join(under(path)?)).await.ok().map(Bytes::from),
        }
    }
}

/// A request path as a path under the root: plain names only, so nothing outside it is reached.
fn under(path: &str) -> Option<&Path> {
    let rel = Path::new(path.strip_prefix('/')?);
    (rel.components().next().is_some() && rel.components().all(|c| matches!(c, Component::Normal(_)))).then_some(rel)
}

struct Serving {
    files: Files,
    pace: Option<Duration>,
    rows: Option<Mutex<std::fs::File>>,
    next_conn: AtomicUsize,
}

impl Serving {
    fn row(&self, conn: usize, fields: serde_json::Value) {
        let Some(rows) = &self.rows else { return };
        let unix_ms = SystemTime::now().duration_since(UNIX_EPOCH).map_or(0, |d| d.as_millis() as u64);
        let mut row = serde_json::json!({ "unix_ms": unix_ms, "conn": conn });
        row.as_object_mut().expect("an object").extend(fields.as_object().expect("an object").clone());
        if let Ok(mut out) = rows.lock() {
            let _ = writeln!(out, "{row}");
        }
    }
}

/// Binds the endpoint and serves until the process ends; nothing without `--lab-get-port`.
pub(crate) fn spawn(lab: &LabGet, bind: Option<IpAddr>, tuning: &TransportTuning, identity: &Identity) -> Result<()> {
    let Some(port) = lab.port else { return Ok(()) };
    let files = match (&lab.file, &lab.root) {
        (Some(file), _) => Files::One(Bytes::from(std::fs::read(file).with_context(|| format!("--lab-get-file {}", file.display()))?)),
        (None, Some(root)) => Files::Root(root.clone()),
        (None, None) => anyhow::bail!("--lab-get-port without --lab-get-file or --lab-get-root"),
    };
    let rows = lab.rows.as_ref().map(|p| std::fs::File::create(p).with_context(|| format!("--lab-get-rows {}", p.display())));
    let mut tls = wtransport::tls::server::build_default_tls_config(identity.clone_identity());
    tls.alpn_protocols = vec![b"h3".to_vec()];
    let mut quic = quinn::ServerConfig::with_crypto(Arc::new(quinn::crypto::rustls::QuicServerConfig::try_from(tls)?));
    quic.transport_config(Arc::new(tuning.to_transport_config()?));
    let addr = SocketAddr::new(bind.unwrap_or(Ipv4Addr::UNSPECIFIED.into()), port);
    let endpoint = quinn::Endpoint::server(quic, addr).with_context(|| format!("lab GET: HTTP/3 on UDP {addr}"))?;
    warn!(port, "lab GET path: HTTP/3 on this port; a lab flag, not a deployment one");
    let serving = Serving {
        files,
        pace: lab.pace_ms.map(Duration::from_millis),
        rows: rows.transpose()?.map(Mutex::new),
        next_conn: AtomicUsize::new(0),
    };
    tokio::spawn(serve(endpoint, Arc::new(serving)));
    Ok(())
}

async fn serve(endpoint: quinn::Endpoint, serving: Arc<Serving>) {
    while let Some(incoming) = endpoint.accept().await {
        let serving = serving.clone();
        tokio::spawn(async move {
            if let Err(err) = connection(incoming, serving).await {
                info!(err = %format_args!("{err:#}"), "lab GET: HTTP/3 connection ended");
            }
        });
    }
}

/// How often a connection's client address is read for `--lab-get-rows`.
const ADDRESS_EVERY: Duration = Duration::from_millis(200);

async fn connection(incoming: quinn::Incoming, serving: Arc<Serving>) -> Result<()> {
    let conn = incoming.await.context("QUIC handshake")?;
    let id = serving.next_conn.fetch_add(1, Ordering::Relaxed);
    if serving.rows.is_some() {
        tokio::spawn(watch(conn.clone(), id, serving.clone()));
    }
    let mut h3 = h3::server::Connection::<_, Bytes>::new(h3_quinn::Connection::new(conn.clone())).await?;
    while let Some(resolver) = h3.accept().await? {
        let (serving, from) = (serving.clone(), conn.remote_address());
        tokio::spawn(async move {
            if let Err(err) = respond(resolver, id, from, serving).await {
                info!(err = %format_args!("{err:#}"), "lab GET: HTTP/3 response cut");
            }
        });
    }
    Ok(())
}

/// A row at the connection's start, at each change of its client address, and at its close.
async fn watch(conn: quinn::Connection, id: usize, serving: Arc<Serving>) {
    let mut remote = conn.remote_address();
    serving.row(id, serde_json::json!({ "remote": remote.to_string() }));
    loop {
        tokio::select! {
            reason = conn.closed() => {
                serving.row(id, serde_json::json!({ "closed": reason.to_string() }));
                return;
            }
            _ = tokio::time::sleep(ADDRESS_EVERY) => {
                if conn.remote_address() != remote {
                    remote = conn.remote_address();
                    serving.row(id, serde_json::json!({ "remote": remote.to_string() }));
                }
            }
        }
    }
}

async fn respond(
    resolver: h3::server::RequestResolver<h3_quinn::Connection, Bytes>,
    conn: usize,
    from: SocketAddr,
    serving: Arc<Serving>,
) -> Result<()> {
    let (req, mut stream) = resolver.resolve_request().await?;
    let target = req.uri().path_and_query().map_or(req.uri().path(), |p| p.as_str());
    serving.row(conn, serde_json::json!({ "request": target, "from": from.to_string() }));
    let file = if req.method() == Method::GET { serving.files.get(req.uri().path()).await } else { None };
    let range = req.headers().get(header::RANGE).and_then(|v| v.to_str().ok());
    let (head, part) = answer(req.method(), file.as_ref().map(|f| f.len() as u64), range)?;
    stream.send_response(head).await?;
    if let (Some(file), Some(part)) = (file, part) {
        let mut rest = file.slice(part.start as usize..part.end as usize);
        while !rest.is_empty() {
            stream.send_data(rest.split_to(rest.len().min(CHUNK))).await?;
            if let (Some(pace), false) = (serving.pace, rest.is_empty()) {
                tokio::time::sleep(pace).await;
            }
        }
    }
    Ok(stream.finish().await?)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn scratch(tag: &str) -> PathBuf {
        let dir = std::env::temp_dir().join(format!("wtpacs-lab-get-{tag}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(&dir).unwrap();
        dir
    }

    fn get(range: Option<&str>, len: u64) -> (StatusCode, Option<String>, Option<Range<u64>>) {
        let (head, body) = answer(&Method::GET, Some(len), range).unwrap();
        let content_range = head.headers().get(header::CONTENT_RANGE).map(|v| v.to_str().unwrap().to_string());
        (head.status(), content_range, body)
    }

    /// No `Range` is the whole file with 200; a closed range is its bytes, both ends included, with 206.
    #[test]
    fn a_closed_range_is_its_bytes_both_ends_included() {
        assert_eq!(get(None, 100), (StatusCode::OK, None, Some(0..100)));
        assert_eq!(get(Some("bytes=10-19"), 100), (StatusCode::PARTIAL_CONTENT, Some("bytes 10-19/100".into()), Some(10..20)));
        assert_eq!(get(Some("bytes=0-0"), 100), (StatusCode::PARTIAL_CONTENT, Some("bytes 0-0/100".into()), Some(0..1)));
        assert_eq!(get(Some("bytes=90-500"), 100), (StatusCode::PARTIAL_CONTENT, Some("bytes 90-99/100".into()), Some(90..100)));
    }

    /// `bytes=a-` runs to the file's last byte.
    #[test]
    fn an_open_range_runs_to_the_end() {
        assert_eq!(get(Some("bytes=37-"), 100), (StatusCode::PARTIAL_CONTENT, Some("bytes 37-99/100".into()), Some(37..100)));
        assert_eq!(get(Some("bytes=99-"), 100), (StatusCode::PARTIAL_CONTENT, Some("bytes 99-99/100".into()), Some(99..100)));
    }

    /// A first byte at or past the end, a reversed range, several ranges or another unit is 416 with no body.
    #[test]
    fn a_range_outside_the_file_is_416() {
        let refused = (StatusCode::RANGE_NOT_SATISFIABLE, Some("bytes */100".to_string()), None);
        for range in ["bytes=100-", "bytes=100-200", "bytes=20-10", "bytes=0-1,5-6", "bytes=-5", "items=0-1"] {
            assert_eq!(get(Some(range), 100), refused, "{range}");
        }
    }

    /// A path that names no file is 404; a preflight is 204 and allows the `Range` header.
    #[test]
    fn another_path_is_404_and_a_preflight_allows_range() {
        assert_eq!(answer(&Method::GET, None, None).unwrap().0.status(), StatusCode::NOT_FOUND);
        let (head, body) = answer(&Method::OPTIONS, None, None).unwrap();
        assert_eq!((head.status(), body), (StatusCode::NO_CONTENT, None));
        assert_eq!(head.headers()[header::ACCESS_CONTROL_ALLOW_HEADERS], "range");
    }

    /// A request path reaches a file under the root only by plain names: no parent, no second root, no bare root.
    #[test]
    fn a_path_outside_the_root_is_refused() {
        assert_eq!(under("/h3/data/cell/f/000"), Some(Path::new("h3/data/cell/f/000")));
        for path in ["/../etc/passwd", "/h3/../../x", "//etc/passwd", "/./x", "relative", "/"] {
            assert_eq!(under(path), None, "{path}");
        }
    }

    /// A root serves each file at its path and nothing else; one file is served at `PATH` only.
    #[tokio::test]
    async fn a_root_serves_its_files_at_their_paths() {
        let dir = scratch("root");
        std::fs::create_dir_all(dir.join("d/f")).unwrap();
        std::fs::write(dir.join("d/f/000"), b"frame").unwrap();
        let root = Files::Root(dir.clone());
        assert_eq!(root.get("/d/f/000").await.as_deref(), Some(&b"frame"[..]));
        assert_eq!(root.get("/d/f/001").await, None);
        assert_eq!(root.get("/d/f").await, None, "a directory is no file");
        let one = Files::One(Bytes::from_static(b"all"));
        assert_eq!((one.get(PATH).await.as_deref(), one.get("/d/f/000").await), (Some(&b"all"[..]), None));
    }

    /// Each row is one JSON line with the time, the connection and the fields given.
    #[test]
    fn a_row_is_one_json_line_with_its_connection() {
        let path = scratch("rows").join("rows");
        let serving = Serving {
            files: Files::One(Bytes::new()),
            pace: None,
            rows: Some(Mutex::new(std::fs::File::create(&path).unwrap())),
            next_conn: AtomicUsize::new(0),
        };
        serving.row(3, serde_json::json!({ "remote": "10.0.2.2:5000" }));
        serving.row(3, serde_json::json!({ "request": "/a?tag=t&g=1", "from": "10.0.2.2:5000" }));
        let rows: Vec<serde_json::Value> =
            std::fs::read_to_string(&path).unwrap().lines().map(|l| serde_json::from_str(l).unwrap()).collect();
        assert_eq!((rows.len(), &rows[0]["conn"], &rows[0]["remote"], &rows[1]["from"]), (2, &3.into(), &"10.0.2.2:5000".into(), &"10.0.2.2:5000".into()));
        assert!(rows.iter().all(|r| r["unix_ms"].as_u64().is_some_and(|t| t > 0)));
    }
}
