// Copyright 2019-2023 Tauri Programme within The Commons Conservancy
// SPDX-License-Identifier: Apache-2.0
// SPDX-License-Identifier: MIT

use std::collections::HashMap;
use std::io::{BufRead, BufReader, Write};
use std::net::{TcpListener, TcpStream};
use std::sync::{Arc, OnceLock};

use http::Uri;
use tauri::{
    Runtime,
    plugin::{Builder as PluginBuilder, TauriPlugin},
};
use tiny_http::{Header, Response as HttpResponse, Server};

pub struct Request {
    url: String,
}

impl Request {
    pub fn url(&self) -> &str {
        &self.url
    }
}

pub struct Response {
    headers: HashMap<String, String>,
}

impl Response {
    pub fn add_header<H: Into<String>, V: Into<String>>(&mut self, header: H, value: V) {
        self.headers.insert(header.into(), value.into());
    }
}

/// The lab's ways of serving, set once before the first request: docs/native/evidence/viewer-in-tauri.md §The arms.
#[derive(Clone, Copy, PartialEq)]
pub enum Serving {
    /// tiny_http, each response written on its own thread.
    Threaded,
    /// tiny_http, each response written in the request loop, as 2.4.0 has it.
    Serial,
    /// No tiny_http: a thread per connection, one request a connection.
    PerConnection,
}

pub static SERVING: OnceLock<Serving> = OnceLock::new();

/// A path's headers and bytes, or None where the app has no such file.
type Found = dyn Fn(&str) -> Option<(HashMap<String, String>, Vec<u8>)> + Send + Sync;

type OnRequest = Option<Box<dyn Fn(&Request, &mut Response) + Send + Sync>>;

pub struct Builder {
    port: u16,
    host: Option<String>,
    on_request: OnRequest,
}

impl Builder {
    pub fn new(port: u16) -> Self {
        Self {
            port,
            host: None,
            on_request: None,
        }
    }

    pub fn host<H: Into<String>>(mut self, host: H) -> Self {
        self.host = Some(host.into());
        self
    }

    pub fn on_request<F: Fn(&Request, &mut Response) + Send + Sync + 'static>(
        mut self,
        f: F,
    ) -> Self {
        self.on_request.replace(Box::new(f));
        self
    }

    pub fn build<R: Runtime>(mut self) -> TauriPlugin<R> {
        let address = format!(
            "{}:{}",
            self.host.unwrap_or("localhost".to_string()),
            self.port
        );
        let on_request = self.on_request.take();

        PluginBuilder::new("localhost")
            .setup(move |app, _api| {
                let assets = app.asset_resolver();
                let found: Arc<Found> = Arc::new(move |url| {
                    let path = url
                        .parse::<Uri>()
                        .map(|uri| uri.path().into())
                        .unwrap_or_else(|_| url.into());
                    let asset = assets.get(path)?;
                    let mut response = Response {
                        headers: Default::default(),
                    };
                    response.add_header("Content-Type", asset.mime_type);
                    if let Some(csp) = asset.csp_header {
                        response
                            .headers
                            .insert("Content-Security-Policy".into(), csp);
                    }
                    response
                        .headers
                        .insert("Cache-Control".into(), "no-cache".into());
                    if let Some(on_request) = &on_request {
                        on_request(&Request { url: url.into() }, &mut response);
                    }
                    Some((response.headers, asset.bytes))
                });
                std::thread::spawn(move || serve(*SERVING.wait(), &address, found));
                Ok(())
            })
            .build()
    }
}

fn serve(serving: Serving, address: &str, found: Arc<Found>) {
    match serving {
        Serving::PerConnection => per_connection(address, found),
        serving => tiny(address, found, serving == Serving::Serial),
    }
}

fn tiny(address: &str, found: Arc<Found>, serial: bool) {
    let server = Server::http(address).expect("Unable to spawn server");
    for req in server.incoming_requests() {
        let url = req.url().to_owned();
        eprintln!("viewer-tauri asked {url} {:?}", req.remote_addr());
        let Some((headers, bytes)) = found(&url) else {
            eprintln!("viewer-tauri unanswered {url}");
            continue;
        };
        let mut resp = HttpResponse::from_data(bytes);
        for (header, value) in headers {
            if let Ok(h) = Header::from_bytes(header.as_bytes(), value) {
                resp.add_header(h);
            }
        }
        let respond = move || {
            req.respond(resp).expect("unable to setup response");
            eprintln!("viewer-tauri written {url}");
        };
        if serial {
            respond();
        } else {
            std::thread::spawn(respond);
        }
    }
}

fn per_connection(address: &str, found: Arc<Found>) {
    let listener = TcpListener::bind(address).expect("Unable to spawn server");
    for stream in listener.incoming().flatten() {
        let found = found.clone();
        std::thread::spawn(move || answer(stream, &*found));
    }
}

/// One GET on `stream`, the query ignored, then the connection closed.
fn answer(mut stream: TcpStream, found: &Found) -> std::io::Result<()> {
    let mut reader = BufReader::new(stream.try_clone()?);
    let mut line = String::new();
    reader.read_line(&mut line)?;
    let url = line.split(' ').nth(1).unwrap_or("/").to_owned();
    eprintln!("viewer-tauri asked {url} {:?}", stream.peer_addr().ok());
    let mut field = String::new();
    while reader.read_line(&mut field)? > 2 {
        field.clear();
    }
    let (status, headers, body) = match found(&url) {
        Some((headers, body)) => ("200 OK", headers, body),
        None => ("404 Not Found", HashMap::new(), Vec::new()),
    };
    let mut head = format!(
        "HTTP/1.1 {status}\r\nContent-Length: {}\r\nConnection: close\r\n",
        body.len()
    );
    for (name, value) in headers {
        head += &format!("{name}: {value}\r\n");
    }
    stream.write_all(format!("{head}\r\n").as_bytes())?;
    stream.write_all(&body)?;
    eprintln!("viewer-tauri written {url}");
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Read;
    use std::time::Duration;

    /// Eight connections opened together and held open, as a browser holds them, are each answered. tiny_http 0.12's
    /// pool leaves some unread when more arrive at once than it has idle threads: docs/native/evidence/viewer-in-tauri.md
    /// §Where the start stops.
    #[test]
    fn every_connection_opened_together_is_answered() {
        for _ in 0..20 {
            let address = TcpListener::bind("127.0.0.1:0")
                .unwrap()
                .local_addr()
                .unwrap()
                .to_string();
            let found: Arc<Found> = Arc::new(|_| Some((HashMap::new(), b"ok".to_vec())));
            let at = address.clone();
            std::thread::spawn(move || serve(Serving::PerConnection, &at, found));
            std::thread::sleep(Duration::from_millis(100));
            let mut held: Vec<TcpStream> = (0..8)
                .map(|_| TcpStream::connect(&address).unwrap())
                .collect();
            for stream in &mut held {
                stream
                    .write_all(b"GET /index.html HTTP/1.1\r\nHost: x\r\n\r\n")
                    .unwrap();
            }
            for stream in &mut held {
                stream
                    .set_read_timeout(Some(Duration::from_secs(5)))
                    .unwrap();
                let mut got = [0; 15];
                stream.read_exact(&mut got).expect("an answer within 5 s");
                assert_eq!(&got, b"HTTP/1.1 200 OK");
            }
        }
    }
}
