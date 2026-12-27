    /// Review probe helper: `through_the_relay` with the server's half of the control stream handed to `serve`.
    fn through_the_relay_fod<S, F>(serve: S, want: usize) -> Vec<u8>
    where
        S: FnOnce(quinn::Connection, quinn::SendStream, oneshot::Receiver<()>) -> F + Send + 'static,
        F: std::future::Future<Output = ()> + Send,
    {
        let (config, pin) = quic_server();
        let runtime = tokio::runtime::Runtime::new().unwrap();
        let server = runtime
            .block_on(async { quinn::Endpoint::server(config, "127.0.0.1:0".parse().unwrap()) })
            .unwrap();
        let server_at = server.local_addr().unwrap();
        let (first_in, first_seen) = oneshot::channel::<()>();
        let serving = runtime.spawn(async move {
            let connection = server.accept().await.unwrap().await.unwrap();
            let (control, _rx) = connection.accept_bi().await.unwrap();
            serve(connection.clone(), control, first_seen).await;
            connection.closed().await;
        });
        let relay = Relay::start(&format!("https://{server_at}"), Some(pin), "127.0.0.1:0", "k".into(), 0).unwrap();
        let port = relay.port();
        let received = runtime.block_on(async move {
            let tcp = TcpStream::connect(("127.0.0.1", port)).await.unwrap();
            let url = format!("ws://127.0.0.1:{port}/?key=k&ask=frame:0");
            let (mut page, _) = tokio_tungstenite::client_async(url, tcp).await.unwrap();
            let mut received = next_bytes(&mut page).await.expect("first");
            first_in.send(()).unwrap();
            while received.len() < want {
                received.extend(next_bytes(&mut page).await.expect("next"));
            }
            received
        });
        relay.stop();
        serving.abort();
        received
    }

    fn fod(json: &str) -> Vec<u8> {
        let mut m = (json.len() as u32).to_le_bytes().to_vec();
        m.extend(json.as_bytes());
        m
    }

    async fn whole(connection: &quinn::Connection, e: &[u8]) {
        let mut s = connection.open_uni().await.unwrap();
        s.write_all(e).await.unwrap();
        s.finish().unwrap();
    }

    const REPLY: &str = r#"{"op":"refused","frame":9}"#;

    /// Probe: a FoD message landing while a later (fill) frame is mid-envelope reaches the page before the fill.
    #[test]
    fn probe_fod_during_a_fill_reaches_the_page_first() {
        let (opening, fill) = (envelope(0, 1000), envelope(1, 200_000));
        let (o, f) = (opening.clone(), fill.clone());
        let received = through_the_relay_fod(
            |connection, mut control, first_seen| async move {
                whole(&connection, &o).await;
                first_seen.await.unwrap();
                let mut one = connection.open_uni().await.unwrap();
                one.write_all(&f[..FRAME_HEAD_LEN + 1000]).await.unwrap();
                tokio::time::sleep(Duration::from_millis(100)).await;
                control.write_all(&fod(REPLY)).await.unwrap();
                tokio::time::sleep(Duration::from_millis(500)).await;
                one.write_all(&f[FRAME_HEAD_LEN + 1000..]).await.unwrap();
                one.finish().unwrap();
            },
            opening.len() + REPLY.len() + fill.len(),
        );
        assert!(received == [opening, REPLY.as_bytes().to_vec(), fill].concat(), "opening, FoD, fill");
    }

    /// Probe: two fills mid-envelope, then an ask whole and a FoD message: the ask and the FoD first, then each fill
    /// whole in the order its last byte lands, never interleaved.
    #[test]
    fn probe_several_streams_keep_the_landing_order() {
        let (opening, fa, fb, ask) = (envelope(0, 1000), envelope(1, 150_000), envelope(2, 150_000), envelope(3, 50_000));
        let (o, a, b, k) = (opening.clone(), fa.clone(), fb.clone(), ask.clone());
        let received = through_the_relay_fod(
            |connection, mut control, first_seen| async move {
                whole(&connection, &o).await;
                first_seen.await.unwrap();
                let mut one = connection.open_uni().await.unwrap();
                one.write_all(&a[..FRAME_HEAD_LEN + 1000]).await.unwrap();
                let mut two = connection.open_uni().await.unwrap();
                two.write_all(&b[..FRAME_HEAD_LEN + 1000]).await.unwrap();
                tokio::time::sleep(Duration::from_millis(100)).await;
                whole(&connection, &k).await;
                tokio::time::sleep(Duration::from_millis(200)).await;
                control.write_all(&fod(REPLY)).await.unwrap();
                tokio::time::sleep(Duration::from_millis(200)).await;
                two.write_all(&b[FRAME_HEAD_LEN + 1000..]).await.unwrap();
                two.finish().unwrap();
                tokio::time::sleep(Duration::from_millis(300)).await;
                one.write_all(&a[FRAME_HEAD_LEN + 1000..]).await.unwrap();
                one.finish().unwrap();
            },
            opening.len() + fa.len() + fb.len() + ask.len() + REPLY.len(),
        );
        assert!(
            received == [opening, ask, REPLY.as_bytes().to_vec(), fb, fa].concat(),
            "opening, ask, FoD, the fill finished first, the other"
        );
    }

    /// Probe: an ask and a FoD message landing while the opening frame is mid-envelope wait for its last byte
    /// (the once-per-session cost the fix accepts), and neither cuts into it.
    #[test]
    fn probe_opening_mid_envelope_holds_asks_and_fod() {
        let (opening, ask) = (envelope(0, 200_000), envelope(1, 50_000));
        let (o, k) = (opening.clone(), ask.clone());
        let received = through_the_relay_fod(
            |connection, mut control, first_seen| async move {
                let mut zero = connection.open_uni().await.unwrap();
                zero.write_all(&o[..FRAME_HEAD_LEN + 1000]).await.unwrap();
                first_seen.await.unwrap();
                whole(&connection, &k).await;
                tokio::time::sleep(Duration::from_millis(200)).await;
                control.write_all(&fod(REPLY)).await.unwrap();
                tokio::time::sleep(Duration::from_millis(300)).await;
                zero.write_all(&o[FRAME_HEAD_LEN + 1000..]).await.unwrap();
                zero.finish().unwrap();
            },
            opening.len() + ask.len() + REPLY.len(),
        );
        assert!(received == [opening, ask, REPLY.as_bytes().to_vec()].concat(), "opening whole, then ask, FoD");
    }

    /// Probe: a second envelope on the opening's stream is read whole, so an ask on another stream passes it.
    #[test]
    fn probe_a_later_envelope_on_the_opening_stream_is_read_whole() {
        let (opening, later, ask) = (envelope(0, 1000), envelope(1, 200_000), envelope(2, 50_000));
        let (o, l, k) = (opening.clone(), later.clone(), ask.clone());
        let received = through_the_relay_fod(
            |connection, _control, first_seen| async move {
                let mut zero = connection.open_uni().await.unwrap();
                zero.write_all(&o).await.unwrap();
                first_seen.await.unwrap();
                zero.write_all(&l[..FRAME_HEAD_LEN + 1000]).await.unwrap();
                tokio::time::sleep(Duration::from_millis(100)).await;
                whole(&connection, &k).await;
                tokio::time::sleep(Duration::from_millis(400)).await;
                zero.write_all(&l[FRAME_HEAD_LEN + 1000..]).await.unwrap();
                zero.finish().unwrap();
            },
            opening.len() + later.len() + ask.len(),
        );
        assert!(received == [opening, ask, later].concat(), "opening, ask, the later envelope");
    }
    /// Probe: two later envelopes landing whole at once each reach the page whole, one then the other.
    #[test]
    fn probe_two_whole_fills_at_once_never_interleave() {
        let (opening, fa, fb) = (envelope(0, 1000), envelope(1, 400_000), envelope(2, 400_000));
        let (o, a, b) = (opening.clone(), fa.clone(), fb.clone());
        let received = through_the_relay_fod(
            |connection, _control, first_seen| async move {
                whole(&connection, &o).await;
                first_seen.await.unwrap();
                let mut one = connection.open_uni().await.unwrap();
                let mut two = connection.open_uni().await.unwrap();
                one.write_all(&a[..a.len() - 1]).await.unwrap();
                two.write_all(&b[..b.len() - 1]).await.unwrap();
                tokio::time::sleep(Duration::from_millis(200)).await;
                one.write_all(&a[a.len() - 1..]).await.unwrap();
                two.write_all(&b[b.len() - 1..]).await.unwrap();
                one.finish().unwrap();
                two.finish().unwrap();
            },
            opening.len() + fa.len() + fb.len(),
        );
        assert!(
            received == [opening.clone(), fa.clone(), fb.clone()].concat() || received == [opening, fb, fa].concat(),
            "each whole"
        );
    }
