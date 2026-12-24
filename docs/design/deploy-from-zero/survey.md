# How comparable QUIC/HTTP3/media/DICOM servers ship: a survey

All pages accessed 2026-12-23 through a fetch tool that returns quoted extracts. **Q:** marks a verbatim quote
from the project's own page. **Inference:** marks my reading. Where a page did not say something, the entry says so.

## 1. Caddy: single binary, automatic ACME, HTTP/3

- https://github.com/caddyserver/caddy (README)
  - Q: "Runs anywhere with no external dependencies (not even libc)"
  - Q: "Automatic HTTPS by default"; "ZeroSSL and Let's Encrypt for public names"
  - Q: "HTTP/1.1, HTTP/2, and HTTP/3 all supported by default"
  - Q: "download Caddy from GitHub Releases and place the executable file in your PATH"
- https://caddyserver.com/ (home page)
  - Q: "Plugins are compiled into the static binary, making successful deployments certain and runtimes blazing fast."
- https://caddyserver.com/docs/install
  - Q: "Install Caddy as a system service. This is strongly recommended, especially for production servers."
  - Q (Debian/Ubuntu): "Installing this package automatically starts and runs Caddy as a systemd service named `caddy`."
  - Q (Fedora/RHEL): "This package comes with both of Caddy's systemd service unit files, but does not enable them by default."
  - Q: "docker pull caddy"
- https://caddyserver.com/docs/caddyfile/options (`protocols`)
  - Q: "Default: `h1 h2 h3`"
- https://caddyserver.com/docs/automatic-https
  - The page names the challenges HTTP, TLS-ALPN and DNS.
  - Q (HTTP): "This challenge requires port 80 to be externally accessible."
  - Q (DNS): "This challenge does not require any open ports"
  - Q: "The first two challenge types are enabled by default."
  - The page says TLS-ALPN needs 443 reachable from outside (paraphrase from the extract).
- **Inference:** this is the reference shape for the option under study. One binary serves TCP 443 and UDP 443
  and obtains its own certificates. The project recommends running it under systemd, and a Docker image is the
  alternative. Caddy is not a WebTransport server: none of these pages mention WebTransport.

## 2. MediaMTX: single-binary media server

- https://github.com/bluenviron/mediamtx (README)
  - Q: "Compatible with Linux, Windows and macOS, does not require any dependency or interpreter, it's a single executable."
  - Q: "zero-dependency live media server"
- https://mediamtx.org/docs/kickoff/install
  - Q: "Standalone binaries are provided for Linux (amd64, arm64, armv7, armv6), Windows (amd64) and macOS / Darwin (amd64, arm64)."
  - The page recommends Docker (image `bluenviron/mediamtx:1`) as the way to run the server "in an isolated and
    deterministic way" (Q of that fragment).
- https://mediamtx.org/docs/usage/start-on-boot, the systemd unit as given (Q, line by line):
  ```
  [Unit]
  After=network.target
  [Service]
  ExecStart=/usr/local/bin/mediamtx /usr/local/etc/mediamtx/mediamtx.yml
  DynamicUser=yes
  StateDirectory=mediamtx
  WorkingDirectory=/var/lib/mediamtx
  [Install]
  WantedBy=multi-user.target
  ```
- Not found: certificate handling. The encryption docs URL I tried returned 404. **Inference, not verified:** it
  takes key and certificate files and does no ACME.
- **Inference:** the project ships three forms, one binary + Docker + a documented systemd unit, all from the same
  executable.

## 3. moq-rs / moq-relay (kixelated/moq): Media over QUIC relay

- https://github.com/kixelated/moq (README)
  - Q: "scalable relay server with RAM caching, JWT auth, multi-region clustering, HTTP/metrics, and zero-downtime upgrades."
  - Q: "Self-host moq-relay anywhere, use a managed CDN like moq.pro or Cloudflare, or mix both on the same broadcast."
  - Q (about the `moq` CLI): "Also available via Homebrew, apt, dnf, winget, Docker, Cargo, and Nix"
  - The repository contains `Dockerfile`, `nix`, `packaging` and `infra` directories. The README does not describe them.
- https://doc.moq.dev/bin/relay/
  - Q: "cargo install moq-relay"; run as "moq-relay relay.toml"
  - Install channels, Q: "crabx, brew, apt, dnf, winget, docker"
  - The .deb and .rpm packages include a systemd service that (Q) "reads `/etc/moq-relay/relay.toml`".
  - Development certificates: `tls.generate = ["localhost"]`. `[web.http]` serves (Q) "the certificate fingerprint
    for local browsers".
  - Q: "Hot reload of certificates and trust roots."
- https://doc.moq.dev/setup/prod
  - Q: "A public relay needs a reachable UDP port, a trusted certificate, and an explicit access policy."
  - Q: "Give the relay a stable hostname and forward its UDP port (QUIC and WebTransport)."
  - Q: "Forward TCP too if you enable HTTPS or the WebSocket fallback."
  - Q: "Get a publicly trusted certificate from an external client or certificate manager, such as certbot or cert-manager."
  - Q: "The certificate manager owns issuance and renewal."
  - Q: "Certificate files are watched and reloaded for new connections."
  - The page gives a systemd drop-in. It mentions no reverse proxy.
- **Inference:** this is the closest comparable, a Rust WebTransport server. The binary itself terminates QUIC and
  WebTransport on its UDP port, and HTTPS on TCP if enabled. Certificates come from an external ACME client as files
  that are hot-reloaded, not from ACME inside the process. It ships as a system package with a systemd unit, as
  Docker, and through Cargo/Nix.

## 4. Cloudflare quiche and Pingora

- https://github.com/cloudflare/quiche
  - Q: "quiche is an implementation of the QUIC transport protocol and HTTP/3 as specified by the IETF."
  - Q: "The application is responsible for providing I/O (e.g. sockets handling)"
  - Q: "This repository includes a number of client and server example applications." / "These are not suitable for
    production environments."
  - The README does not mention WebTransport.
- https://github.com/cloudflare/pingora
  - Q: "Pingora is a Rust framework to build fast, reliable and programmable networked systems."
  - Q: "HTTP 1/2 end to end proxy". The README does not mention HTTP/3 or QUIC.
- **Inference:** both are libraries, not deployable servers, and neither page offers a deployment shape to copy.
  Pingora cannot sit in front of a WebTransport server, going by its README.

## 5. nginx: QUIC/HTTP3 status and WebTransport

- https://nginx.org/en/docs/http/ngx_http_v3_module.html
  - Q: "The `ngx_http_v3_module` module (1.25.0) provides experimental support for HTTP/3."
  - Q: "The module is experimental, caveat emptor applies."
  - Q: "This module is not built by default, it should be enabled with the `--with-http_v3_module` configuration parameter."
- https://nginx.org/en/docs/quic.html
  - Q: "Support for QUIC and HTTP/3 protocols is available since 1.25.0, it is included in Linux binary packages."
  - Q: "The OpenSSL library version 3.5.1 or higher is recommended to build nginx with QUIC support."
  - The page does not mention WebTransport.
- https://nginx.org/en/docs/http/ngx_http_proxy_module.html
  - Q: "Syntax: `proxy_http_version 1.0 | 1.1 | 2;`". There is no `3` value for upstream connections.
- https://community.nginx.org/t/http3-webtransport-webtransport-support-in-nginx/5500 (official nginx community forum)
  - Q (user, 2025-07-22): "we observed that server-side support for WebTransport does not appear to be available in NGINX at this time."
  - Q (reply, 2025-07-22, from Prabhat_Dixit, whose role the page does not show): "We currently do not have near
    term plan to support it but plans change."
- **Inference:** nginx cannot terminate or proxy WebTransport. Three things point that way: no nginx docs page
  mentions WebTransport, upstream proxying stops at HTTP/2, and the forum reply above. The strongest source is the
  forum reply. It is not an official docs statement, and I found no nginx Trac ticket on WebTransport. So in today's
  two-container setup, nginx can only ever serve the page, and the WebTransport UDP port must reach the Rust server
  directly.

## 6. Orthanc: DICOM server

- https://www.orthanc-server.com/download.php: the download forms are listed as link labels (Q): "Orthanc for
  Windows", "Orthanc for macOS", "Orthanc for Debian", "Orthanc for Ubuntu", "Vanilla Docker", "Docker for ops",
  "Linux Standard Base", "Sources of Orthanc 1.13.1".
- https://orthanc.uclouvain.be/book/users/docker.html
  - Q: "Docker images for the Orthanc core and its official plugins are freely available on the DockerHub platform."
  - Q: the `jodogne/orthanc` images "are most useful to software developers and researchers"; the
    `orthancteam/orthanc` images "are targeted at ops teams and end-users".
  - Q: "These orthancteam/orthanc images are released 2 or 3 times a month"; they "support both AMD64 and ARM64 architectures."
  - For the orthancteam images, configuration through (Q) "environment variables" is "very handy if using Docker
    Compose or Kubernetes."
- **Inference:** the incumbent open-source PACS ships Docker first for operations, plus distribution packages and a
  portable LSB binary. Both containers and native packages are established shapes in this domain.

## 7. OHIF viewer and Dicoogle

- https://docs.ohif.org/deployment/
  - Q: "a production OHIF Viewer instance is a collection of HTML, CSS, JS, Font Files, and Images."
  - Q: "We then make those files publicly accessible by hosting them on a Web Server."
  - Q: "There are a lot of benefits to hosting static assets over dynamic content."
  - Q: "It's common to use IIS, Nginx, or Apache to route incoming requests and append appropriate headers."
  - Cross-origin archives, Q: "you will need to add a configuration on each server hosting these assets to allow
    your App server origin."
  - The page also links a Docker deployment guide and an "Nginx + Image Archive Setup" recipe.
- https://github.com/bioinformatics-ua/dicoogle (README)
  - Q: "Dicoogle may be run as a server:" `java -jar dicoogle.jar -s`
  - Q: "this will build the web application using an embedded version of Node.js and npm." The web UI is bundled
    into the same jar.
  - The repository has a Dockerfile, but the README gives no Docker instructions.
- **Inference:** OHIF is the "page behind a separate web server" pattern, as in today's nginx container. Dicoogle is
  the "one artifact serves archive and UI" pattern, closer to the single-binary option.

## 8. Rust ACME crates for certificates inside the process

- https://docs.rs/rustls-acme/latest/rustls_acme/
  - Q: "rustls-acme is an easy-to-use, async compatible ACME client library for rustls."
  - Q: "The validation mechanism used is TLS-ALPN-01 OR HTTP-01."
  - TLS-ALPN-01 is the default. The docs say it lets challenge responses share the TLS port with normal traffic
    (paraphrase). HTTP-01 is for setups where a proxy terminates TLS (example `examples/low_level_axum_http01.rs`).
  - The page has `axum`, `tokio` and `tower` feature modules and does not mention QUIC/HTTP3.
  - **Inference:** TLS-ALPN-01 runs over TCP 443 only. The issued certificate must then also be handed to the QUIC
    endpoint, which means a shared `rustls` resolver or a reload. This is not shown on the page.
- https://docs.rs/instant-acme/latest/instant_acme/ and https://github.com/djc/instant-acme
  - Q: "Async pure-Rust ACME (RFC 8555) client."
  - Q: "Uses hyper with rustls and Tokio for HTTP requests"
  - Neither page names the supported challenge types. Only "device-attest-01" appears verbatim.
  - **Inference:** this is a protocol client only. The application serves the HTTP-01 token or the TLS-ALPN-01
    certificate and stores and renews the certificates itself. Verify the challenge list in its source before relying
    on it.

## 9. Binding 443 without root

- https://man7.org/linux/man-pages/man7/capabilities.7.html
  - Q (CAP_NET_BIND_SERVICE): "Bind a socket to Internet domain privileged ports (port numbers less than 1024)."
- https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html
  - Q (AmbientCapabilities=): "Controls which capabilities to include in the ambient capability set for the executed process."
  - Q: "Ambient capability sets are useful if you want to execute a process as a non-privileged user" (sentence
    truncated in my extract).
  - **Inference (common practice, not quoted):** `User=…` + `AmbientCapabilities=CAP_NET_BIND_SERVICE` lets the
    binary bind TCP and UDP 443 itself.
- https://www.freedesktop.org/software/systemd/man/latest/systemd.socket.html
  - Q: "Socket units may be used to implement on-demand starting of services, as well as parallelized starting of services."
  - Q: "SOCK_STREAM (i.e. ListenStream=) when used for IP sockets refers to TCP sockets."; "SOCK_DGRAM (i.e. ListenDatagram=) to UDP."
  - Q: "all listed sockets will be passed to the service", (Q) "in the order of configuration". The protocol is in sd_listen_fds(3).
  - **Inference:** one `.socket` unit with `ListenStream=443` and `ListenDatagram=443` hands the server both
    sockets already bound, so the server needs no capability at all. The server must then accept inherited file
    descriptors. quinn can take an existing `std::net::UdpSocket`, but I did not verify wtransport's API for this.

## Takeaways (inference)

- Single binary + systemd + optional Docker image is the documented norm: Caddy, MediaMTX, moq-relay. Orthanc
  leads with Docker but also ships packages.
- The closest WebTransport comparable, moq-relay, does not do ACME itself. It reads certificate files from
  certbot/cert-manager and hot-reloads them. Caddy is the precedent for ACME inside the process, but it is not a
  WebTransport server.
- nginx cannot front WebTransport, so the UDP side is always served by the Rust binary. Keeping nginx buys only the
  page and TLS on TCP.
