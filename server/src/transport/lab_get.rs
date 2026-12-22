//! Lab only: one file by HTTP/3 GET, a single `Range` honoured, on a quinn endpoint of its own built from the
//! sessions' `TransportTuning`. docs/transport/evidence/exact-frames-under-loss.md §5

use crate::transport::tuning::TransportTuning;
use anyhow::{Context, Result};
use bytes::Bytes;
use http::{header, Method, Response, StatusCode};
use std::net::{IpAddr, Ipv4Addr, SocketAddr};
use std::ops::Range;
use std::path::PathBuf;
use std::sync::Arc;
use tracing::{info, warn};
use wtransport::{quinn, Identity};

#[derive(clap::Args, Clone, Debug, Default, PartialEq)]
pub struct LabGet {
    /// Lab only: serve `--lab-get-file` at `/series.bin` by HTTP/3 on this UDP port.
    #[arg(long = "lab-get-port", id = "lab_get_port", value_name = "PORT", requires = "lab_get_file")]
    pub port: Option<u16>,
    /// Lab only: the file `--lab-get-port` serves, the series' frames as their envelopes concatenated.
    #[arg(long = "lab-get-file", id = "lab_get_file", value_name = "PATH", requires = "lab_get_port")]
    pub file: Option<PathBuf>,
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

/// The head of one response and the bytes of the file its body carries.
fn answer(method: &Method, path: &str, range: Option<&str>, len: u64) -> Result<(Response<()>, Option<Range<u64>>)> {
    let head = Response::builder()
        .header(header::ACCESS_CONTROL_ALLOW_ORIGIN, "*")
        .header(header::ACCESS_CONTROL_EXPOSE_HEADERS, "content-range, content-length")
        // Without it a cross-origin page's `nextHopProtocol` reads empty, and the arm's protocol goes unchecked.
        .header("timing-allow-origin", "*")
        .header(header::CACHE_CONTROL, "no-store");
    let (head, body) = match (method, path) {
        (&Method::OPTIONS, _) => (
            head.status(StatusCode::NO_CONTENT)
                .header(header::ACCESS_CONTROL_ALLOW_METHODS, "GET")
                .header(header::ACCESS_CONTROL_ALLOW_HEADERS, "range"),
            None,
        ),
        (&Method::GET, PATH) => match span(range, len) {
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

/// Binds the endpoint and serves until the process ends; nothing without `--lab-get-port`.
pub(crate) fn spawn(lab: &LabGet, bind: Option<IpAddr>, tuning: &TransportTuning, identity: &Identity) -> Result<()> {
    let (Some(port), Some(file)) = (lab.port, &lab.file) else { return Ok(()) };
    let body = Bytes::from(std::fs::read(file).with_context(|| format!("--lab-get-file {}", file.display()))?);
    let mut tls = wtransport::tls::server::build_default_tls_config(identity.clone_identity());
    tls.alpn_protocols = vec![b"h3".to_vec()];
    let mut quic = quinn::ServerConfig::with_crypto(Arc::new(quinn::crypto::rustls::QuicServerConfig::try_from(tls)?));
    quic.transport_config(Arc::new(tuning.to_transport_config()?));
    let addr = SocketAddr::new(bind.unwrap_or(Ipv4Addr::UNSPECIFIED.into()), port);
    let endpoint = quinn::Endpoint::server(quic, addr).with_context(|| format!("lab GET: HTTP/3 on UDP {addr}"))?;
    warn!(port, bytes = body.len(), "lab GET path: HTTP/3 on this port; a lab flag, not a deployment one");
    tokio::spawn(serve(endpoint, body));
    Ok(())
}

async fn serve(endpoint: quinn::Endpoint, body: Bytes) {
    while let Some(incoming) = endpoint.accept().await {
        let body = body.clone();
        tokio::spawn(async move {
            if let Err(err) = connection(incoming, body).await {
                info!(err = %format_args!("{err:#}"), "lab GET: HTTP/3 connection ended");
            }
        });
    }
}

async fn connection(incoming: quinn::Incoming, body: Bytes) -> Result<()> {
    let conn = incoming.await.context("QUIC handshake")?;
    let mut h3 = h3::server::Connection::<_, Bytes>::new(h3_quinn::Connection::new(conn)).await?;
    while let Some(resolver) = h3.accept().await? {
        let body = body.clone();
        tokio::spawn(async move {
            if let Err(err) = respond(resolver, body).await {
                info!(err = %format_args!("{err:#}"), "lab GET: HTTP/3 response cut");
            }
        });
    }
    Ok(())
}

async fn respond(resolver: h3::server::RequestResolver<h3_quinn::Connection, Bytes>, body: Bytes) -> Result<()> {
    let (req, mut stream) = resolver.resolve_request().await?;
    let range = req.headers().get(header::RANGE).and_then(|v| v.to_str().ok());
    let (head, part) = answer(req.method(), req.uri().path(), range, body.len() as u64)?;
    stream.send_response(head).await?;
    if let Some(part) = part {
        let mut rest = body.slice(part.start as usize..part.end as usize);
        while !rest.is_empty() {
            stream.send_data(rest.split_to(rest.len().min(CHUNK))).await?;
        }
    }
    Ok(stream.finish().await?)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn get(range: Option<&str>, len: u64) -> (StatusCode, Option<String>, Option<Range<u64>>) {
        let (head, body) = answer(&Method::GET, PATH, range, len).unwrap();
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

    /// Another path is 404; a preflight is 204 and allows the `Range` header.
    #[test]
    fn another_path_is_404_and_a_preflight_allows_range() {
        assert_eq!(answer(&Method::GET, "/other", None, 100).unwrap().0.status(), StatusCode::NOT_FOUND);
        let (head, body) = answer(&Method::OPTIONS, PATH, None, 100).unwrap();
        assert_eq!((head.status(), body), (StatusCode::NO_CONTENT, None));
        assert_eq!(head.headers()[header::ACCESS_CONTROL_ALLOW_HEADERS], "range");
    }
}
