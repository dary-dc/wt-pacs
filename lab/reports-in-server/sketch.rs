use bytes::Bytes;
use futures_util::{SinkExt, StreamExt};
use http_body::Body;
use hyper::body::Incoming;
use hyper::header::{CONNECTION, SEC_WEBSOCKET_ACCEPT, SEC_WEBSOCKET_KEY, UPGRADE};
use hyper::{Method, Request, Response, StatusCode};
use hyper_util::rt::TokioIo;
use std::convert::Infallible;
use std::pin::Pin;
use std::sync::mpsc::{sync_channel, SyncSender};
use tokio_tungstenite::tungstenite::handshake::derive_accept_key;
use tokio_tungstenite::tungstenite::protocol::Role;
use tokio_tungstenite::WebSocketStream;

const MOST_BYTES: usize = 16 * 1024;

#[derive(serde::Deserialize)]
#[serde(rename_all = "lowercase")]
enum From { User, Team, Automated }

#[derive(serde::Deserialize)]
struct Head { schema: u8, from: Option<From> }

type Empty = http_body::Frame<Bytes>;
fn answer(status: StatusCode) -> Response<String> {
    let mut r = Response::new(String::new());
    *r.status_mut() = status;
    r
}

async fn body_of(mut body: Incoming) -> Option<Vec<u8>> {
    let mut all = Vec::new();
    while let Some(frame) = std::future::poll_fn(|cx| Pin::new(&mut body).poll_frame(cx)).await {
        let frame: Empty = frame.ok()?;
        if let Ok(data) = frame.into_data() {
            all.extend_from_slice(&data);
            if all.len() > MOST_BYTES { return None; }
        }
    }
    Some(all)
}

fn kept(body: &[u8]) -> Option<String> {
    let text = std::str::from_utf8(body).ok()?;
    let head: Head = serde_json::from_str(text).ok()?;
    let object = serde_json::from_str::<serde_json::Value>(text).ok()?.is_object();
    let wanted = (1..=4).contains(&head.schema) && object && !matches!(head.from, Some(From::Automated));
    wanted.then(|| serde_json::json!({ "at": "now", "report": text }).to_string())
}

async fn report(request: Request<Incoming>, lines: SyncSender<String>) -> Response<String> {
    let Some(body) = body_of(request.into_body()).await else { return answer(StatusCode::PAYLOAD_TOO_LARGE) };
    if let Some(line) = kept(&body) {
        if lines.try_send(line).is_err() { return answer(StatusCode::SERVICE_UNAVAILABLE); }
    }
    answer(StatusCode::NO_CONTENT)
}

fn upgrade(mut request: Request<Incoming>) -> Response<String> {
    let Some(key) = request.headers().get(SEC_WEBSOCKET_KEY).map(|k| derive_accept_key(k.as_bytes())) else {
        return answer(StatusCode::BAD_REQUEST);
    };
    let on = hyper::upgrade::on(&mut request);
    tokio::spawn(async move {
        let Ok(io) = on.await else { return };
        let mut ws = WebSocketStream::from_raw_socket(TokioIo::new(io), Role::Server, None).await;
        while let Some(Ok(msg)) = ws.next().await {
            if ws.send(msg).await.is_err() { break; }
        }
    });
    let mut r = answer(StatusCode::SWITCHING_PROTOCOLS);
    let h = r.headers_mut();
    h.insert(UPGRADE, "websocket".parse().unwrap());
    h.insert(CONNECTION, "upgrade".parse().unwrap());
    h.insert(SEC_WEBSOCKET_ACCEPT, key.parse().unwrap());
    r
}

#[tokio::main]
async fn main() {
    let (lines, rx) = sync_channel::<String>(64);
    std::thread::spawn(move || {
        use std::io::Write;
        let mut file = std::fs::OpenOptions::new().create(true).append(true).open("visits-day.log").unwrap();
        for line in rx { let _ = file.write_all(format!("{line}\n").as_bytes()); }
    });
    let listener = tokio::net::TcpListener::bind("127.0.0.1:4499").await.unwrap();
    loop {
        let (tcp, _) = listener.accept().await.unwrap();
        let lines = lines.clone();
        tokio::spawn(async move {
            let service = hyper::service::service_fn(move |request: Request<Incoming>| {
                let lines = lines.clone();
                async move {
                    let wants_ws = request.headers().get(UPGRADE).is_some_and(|v| v.as_bytes().eq_ignore_ascii_case(b"websocket"));
                    Ok::<_, Infallible>(match (request.method(), wants_ws, request.uri().path()) {
                        (&Method::GET, true, _) => upgrade(request),
                        (&Method::POST, false, "/visit-report") => report(request, lines).await,
                        _ => answer(StatusCode::NOT_FOUND),
                    })
                }
            });
            let _ = hyper::server::conn::http1::Builder::new().serve_connection(TokioIo::new(tcp), service).with_upgrades().await;
        });
    }
}
